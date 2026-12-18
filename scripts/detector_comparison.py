"""All detectors side by side: false alarms by level of AI assistance, paired effects, format matching, recall (deviation 26).

Descriptive for D1, D3, D4 and D6; confirmatory values of D2 and D5 are only repeated here; D7 to D10 are exploratory and
were added after the results of 07 were known. The same functions and the same seed as in 07 are used. With --check, the script
recomputes PE1, PE2 and the format-matched PE1 and PE2 of D2 and D5 and stops if any value differs from the files of 07.

Usage: python scripts/detector_comparison.py [--check] [--scores DIR ...]
  --scores: folders with sealed score files of 05-modern, 05-llm and 06-gptoss (downloaded from Kaggle; IDs and scores only, no text)
Output: results/07c_detector_comparison/{detector_comparison.csv, paired_effects.csv, seed_spread.csv, run_manifest.json}
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from phishbench import manifest, stats  # noqa: E402

R07, OUT = REPO / "results/07_confirmatory", REPO / "results/07c_detector_comparison"
GENS, LEVELS, SEED, B = ("qwen2.5-7b", "phi-3.5-mini"), ("L1", "L2", "L3", "L4"), 2026, 10_000
NEW = ("D7", "D8", "D9", "D10")
HUMAN = {"IN": "IN-legit-L0", "Enron": "EXT-legit-L0", "Clinton": "EXT2-legit-L0", "Apache": "EXT3-legit-L0"}
PHISH = {"IN human": ["IN-phish-H"], "EXT human": ["EXT-phish-H"], "EXT AI-rewritten": [f"EXT-phish-L3-{g}" for g in GENS], "modern": ["MODERN-phish"]}


def load_07() -> pd.DataFrame:
    d = pd.read_csv(R07 / "per_row_predictions.csv.gz", usecols=["model_id", "cell", "sample_id", "parent_id", "score", "dec5"])
    keep = d["model_id"].str.match(r"^(D[123]\|R[12]\|M0(fm)?\|s2026|D[45]\|R[12]\|M0(fm)?\|ens|D6\|zero-shot\|M0\|s0)$")
    return d[keep]


def load_new(dirs: list[Path], parents: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Check the seals, average the seeds, and set each threshold on the validation scores exactly as 07 does for D4 and D5."""
    frames, parts = [], []
    for d in dirs:
        part = "05_training/modern" if list(d.glob("D7__*")) else "05_training/llm" if list(d.glob("D9__*")) else "06_judge_gptoss"
        parts.append(part)
        seal = json.loads((REPO / f"results/{part}/seal_manifest.json").read_text(encoding="utf-8"))["files"]
        for name, sha in seal.items():
            assert manifest.sha256_file(d / name) == sha, f"seal mismatch: {name}"
            frames.append(pd.read_csv(d / name))
    s = pd.concat(frames, ignore_index=True)
    s["family"] = s["model_id"].str.rsplit("|", n=1).str[0]
    single = s["model_id"].str.startswith("D10|")   # one deterministic scoring pass: no seeds to average
    ens = s[~single].groupby(["family", "cell", "sample_id"], as_index=False)["score"].mean()
    ens["model_id"] = ens["family"] + "|ens"
    allm = pd.concat([s, ens], ignore_index=True)[["model_id", "cell", "sample_id", "score"]]
    lab = pd.concat([pd.read_csv(p) for p in sorted((REPO / "results/05_training").glob("*/validation_labels.csv"))])
    reg = pd.concat([pd.read_csv(REPO / f"results/{p}/model_registry.csv") for p in parts])
    tau = dict(zip(reg["model_id"], reg["tau5"]))
    y = dict(zip(lab["sample_id"], lab["label"]))
    for m, g in allm[(allm["cell"] == "VALIDATION") & allm["model_id"].str.endswith("|ens")].groupby("model_id"):
        tau[m] = stats.threshold_at_fpr(g["sample_id"].map(y).to_numpy(), g["score"].to_numpy(), 0.05)
    allm = allm[allm["cell"] != "VALIDATION"].copy()
    allm["dec5"] = (allm["score"] >= allm["model_id"].map(tau)).astype(int)
    allm["parent_id"] = allm["sample_id"].map(parents)
    assert allm["parent_id"].notna().all(), "unknown sample IDs"
    main_ = allm["model_id"].str.endswith("|ens") | allm["model_id"].str.startswith("D10|")
    return allm[main_], allm[~main_]


def effect(d: pd.DataFrame, level: str, src: str) -> dict | None:
    """Level minus original in the false-alarm rate, both generators pooled, every available pair (deviation 20)."""
    l0 = d[d["cell"] == f"{src}-legit-L0"].set_index("sample_id")["dec5"]
    rows = []
    for g in GENS:
        x = d[d["cell"] == f"{src}-legit-{level}-{g}"].set_index("parent_id")["dec5"]
        rows += [(p, int(l0[p]), int(x[p])) for p in sorted(set(x.index) & set(l0.index))]
    if not rows:
        return None
    par, a, b = map(np.asarray, zip(*rows))
    bt = stats.cluster_bootstrap_delta(par, a, b, iterations=B, seed=SEED)
    return {"level": level, "n_pairs": len(rows), "n_parents": len(set(par)), "fpr_L0": a.mean(), "fpr_level": b.mean(), "delta": bt["delta"],
            "ci90_low": bt["ci90"][0], "ci90_high": bt["ci90"][1], "ci95_low": bt["ci95"][0], "ci95_high": bt["ci95"][1]}


def summary(m: str, d: pd.DataFrame) -> dict:
    rate = lambda cells: (float(d.loc[d["cell"].isin(cells), "dec5"].mean()) if d["cell"].isin(cells).any() else np.nan)
    row = {"model_id": m, "detector": m.split("|")[0], "regime": m.split("|")[1],
           "status": "exploratory" if m.split("|")[0] in NEW else "primary" if m[:2] in ("D2", "D5") and "|R1|" in m else "secondary"}
    row |= {f"fpr_{k}": rate([c]) for k, c in HUMAN.items()}
    row |= {f"fpr_Enron_{L}": rate([f"EXT-legit-{L}-{g}" for g in GENS]) for L in LEVELS}
    row |= {f"recall_{k}": rate(c) for k, c in PHISH.items()}
    neg, pos = d[d["cell"] == "EXT-legit-L0"]["score"], d[d["cell"] == "EXT-phish-H"]["score"]
    row["auroc_Enron_vs_EXT_phishing"] = roc_auc_score(np.r_[np.zeros(len(neg)), np.ones(len(pos))], np.r_[neg, pos])
    return row


def check(effects: pd.DataFrame) -> int:
    """D2 and D5 must reproduce the committed values of 07 (primary basis) exactly."""
    n = 0
    fm = pd.read_csv(R07 / "format_matched.csv")
    for f, L in (("pe1_rewrite_equivalence", "L3"), ("pe2_compose_effect", "L4")):
        t = pd.read_csv(R07 / f"{f}.csv")
        for r in t[(t["analysis"] == "primary") & (t["basis"] == "available_pairs")].itertuples():
            e = effects[(effects["model_id"] == r.model) & (effects["level"] == L) & (effects["text_format"] == "original")].iloc[0]
            assert np.allclose([e.delta, e.ci90_low, e.ci90_high, e.n_pairs], [r.delta, *ast.literal_eval(r.ci90), r.n_pairs], atol=1e-12), (r.model, L)
            n += 1
        for r in fm[(fm["endpoint"] == ("FM_PE1" if L == "L3" else "FM_PE2")) & (fm["text_format"] == "format_matched") & (fm["analysis"] == "primary")].itertuples():
            e = effects[(effects["model_id"] == r.model) & (effects["level"] == L) & (effects["text_format"] == "format_matched")].iloc[0]
            assert np.allclose([e.delta, e.ci90_low, e.ci90_high], [r.delta, *ast.literal_eval(r.ci90)], atol=1e-12), (r.model, L, "fm")
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--scores", nargs="*", type=Path, default=[])
    a = ap.parse_args()
    d = load_07()
    parents = dict(zip(d["sample_id"], d["parent_id"]))
    seeds = None
    if a.scores:
        ens, seeds = load_new(a.scores, parents)
        d = pd.concat([d, ens], ignore_index=True)
    eff, rows = [], []
    for m, g in d.groupby("model_id"):
        if "M0fm" not in m:
            rows.append(summary(m, g))
            todo = [("original", "EXT", L) for L in LEVELS]
        else:
            todo = []
        if "M0fm" in m or m.split("|")[0] in NEW + ("D6",):
            todo += [("format_matched", "FM|EXT", L) for L in ("L3", "L4")]
        for fmt, src, L in todo:
            e = effect(g, L, src)
            if e:
                eff.append({"model_id": m, "detector": m.split("|")[0], "regime": m.split("|")[1], "text_format": fmt, **e})
    eff = pd.DataFrame(eff)
    n = check(eff)
    print(f"{n} published values of D2 and D5 reproduced")
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).sort_values(["regime", "detector"]).to_csv(OUT / "detector_comparison.csv", index=False, lineterminator="\n")
    eff.to_csv(OUT / "paired_effects.csv", index=False, lineterminator="\n")
    if seeds is not None:
        sp = pd.DataFrame([summary(m, g) for m, g in seeds.groupby("model_id")])
        sp.to_csv(OUT / "seed_spread.csv", index=False, lineterminator="\n")
    manifest.write_json(OUT / "run_manifest.json", {"script": "scripts/detector_comparison.py", "seed": SEED, "bootstrap": B, "published_values_reproduced": n,
                                                    "detectors": sorted({r["detector"] for r in rows}), "new_scores": [p.name for p in a.scores],
                                                    "per_row_sha256": manifest.sha256_file(R07 / "per_row_predictions.csv.gz")})


if __name__ == "__main__":
    main()
