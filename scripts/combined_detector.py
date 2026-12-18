"""One proposed remedy: paired-consistency RoBERTa and the zero-shot judge, averaged, with a local threshold (deviation 29, exploratory)

For each draw of n local human emails, the logit of each detector is standardised by its mean and standard deviation on these emails,
the two values are averaged with equal weights, and the threshold is set on the same emails (the rule of local_threshold.py). Nothing
is tuned. The same is done for each part alone and for the pair without the mitigation, to show what each part contributes.

Usage: python scripts/combined_detector.py [--selftest]
Output: results/07e_combined_detector/{combined_detector.csv, decision.json, run_manifest.json}
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]
from detector_comparison import GENS, PHISH, R07  # noqa: E402
from local_threshold import DRAWS, SEED, SIZES, local_threshold  # noqa: E402
from phishbench import manifest  # noqa: E402

OUT = REPO / "results/07e_combined_detector"
M0, M2, JUDGE = "D5|R1|M0|ens", "D5|R1|M2|ens", "D6|zero-shot|M0|s0"
SYSTEMS = {"D5": (M0,), "D5 with M2": (M2,), "D6": (JUDGE,), "D5 + D6": (M0, JUDGE), "D5 with M2 + D6": (M2, JUDGE)}
PROPOSED, BASELINE = "D5 with M2 + D6", "D5, fixed threshold"
SOURCES = {"Enron": ("EXT", ("L1", "L2", "L3", "L4")), "Clinton": ("EXT2", ()), "Apache": ("EXT3", ("L3", "L4"))}
EPS, MAX_FPR, MAX_LOSS, N_MAIN = 1e-6, 0.10, 0.02, 200


def logit(s: np.ndarray) -> np.ndarray:
    s = np.clip(s, EPS, 1 - EPS)
    return np.log(s / (1 - s))


def combine(x: np.ndarray, cal: np.ndarray) -> np.ndarray:
    """x: emails by detectors (logits); cal: logits of the calibration emails. Mean of the standardised logits."""
    sd = cal.std(axis=0, ddof=1)
    return ((x - cal.mean(axis=0)) / np.where(sd > 0, sd, 1.0)).mean(axis=1)


def selftest() -> None:
    rng = np.random.default_rng(1)
    a = rng.normal(size=(500, 2))
    c = a[:200]
    z = combine(a, c)
    want = [np.mean([(a[i, j] - np.mean(c[:, j])) / np.std(c[:, j], ddof=1) for j in (0, 1)]) for i in range(500)]
    assert np.allclose(z, want)
    for j in (0, 1):      # one detector alone: the decisions are those of its own score
        assert ((combine(a[:, [j]], c[:, [j]]) >= local_threshold(combine(c[:, [j]], c[:, [j]]))) == (a[:, j] >= local_threshold(c[:, j]))).all()
    print("self-test OK")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    selftest()
    if a.selftest:
        return
    d = pd.read_csv(R07 / "per_row_predictions.csv.gz", usecols=["model_id", "cell", "sample_id", "parent_id", "score", "dec5"])
    d = d[d["model_id"].isin([M0, M2, JUDGE])]
    parent = d.drop_duplicates(["cell", "sample_id"]).set_index(["cell", "sample_id"])["parent_id"]
    w = d.pivot(index=["cell", "sample_id"], columns="model_id", values="score")
    fixed = d[d["model_id"] == M0].set_index(["cell", "sample_id"])["dec5"]
    cells = lambda names: w.loc[w.index.get_level_values("cell").isin(names)]
    rows = []
    for source, (src, levels) in SOURCES.items():
        l0 = cells([f"{src}-legit-L0"])
        l0 = l0.assign(p=parent.reindex(l0.index)).sort_values("p")      # the order of local_threshold.py, so the draws are the same
        pos = pd.Series(np.arange(len(l0)), index=l0["p"])
        sets = {("fpr", "L0"): (l0, np.arange(len(l0)))}
        for L in levels:
            c = cells([f"{src}-legit-{L}-{g}" for g in GENS])
            p = parent.reindex(c.index)
            c, p = c[p.isin(pos.index).to_numpy()], p[p.isin(pos.index)]
            sets[("fpr", L)] = (c, pos[p].to_numpy())
        for k, names in PHISH.items():
            sets[("recall", k)] = (cells(names), None)
        assert all(x[[M0, M2, JUDGE]].notna().all().all() for x, _ in sets.values())
        for n in SIZES:
            rng, out = np.random.default_rng(SEED), {}
            X = {(s, k): logit(x[list(m)].to_numpy()) for s, m in SYSTEMS.items() for k, (x, _) in sets.items()}
            F = {k: fixed.reindex(x.index).to_numpy() for k, (x, _) in sets.items()}
            for _ in range(DRAWS):
                cal = rng.choice(len(l0), n, replace=False)
                test = np.ones(len(l0), bool)
                test[cal] = False
                use = {k: slice(None) if p is None else test[p] for k, (_, p) in sets.items()}
                for k in sets:
                    out.setdefault((BASELINE, *k), []).append(F[k][use[k]].mean())
                for s in SYSTEMS:
                    c = X[s, ("fpr", "L0")][cal]
                    t = local_threshold(combine(c, c))
                    for k in sets:
                        out.setdefault((s, *k), []).append((combine(X[s, k][use[k]], c) >= t).mean())
            for (s, what, cell), v in out.items():
                lo, hi = np.percentile(v, [2.5, 97.5])
                rows.append({"system": s, "source": source, "n_calibration": n, "measure": what, "cell": cell, "mean": np.mean(v), "p2.5": lo, "p97.5": hi})
    t = pd.DataFrame(rows)
    # D5 and D6 alone must repeat the values of deviation 28
    old = pd.read_csv(REPO / "results/07d_local_threshold/local_threshold.csv").query("threshold == 'local'")
    checked = 0
    for s, m in (("D5", M0), ("D6", JUDGE)):
        j = t[t["system"] == s].merge(old[old["model_id"] == m], on=["source", "n_calibration", "measure", "cell"])
        assert np.abs(j["mean_x"] - j["mean_y"]).max() < 1e-3, (s, np.abs(j["mean_x"] - j["mean_y"]).max())
        checked += len(j)
    print("values of deviation 28 repeated:", checked)
    dec = {}
    for source in SOURCES:
        r = t[(t["source"] == source) & (t["n_calibration"] == N_MAIN)]
        base = r[(r["system"] == BASELINE) & (r["measure"] == "recall")].set_index("cell")["mean"]
        for s in SYSTEMS:
            x = r[r["system"] == s]
            fpr, rec = x[x["measure"] == "fpr"].set_index("cell")["mean"], x[x["measure"] == "recall"].set_index("cell")["mean"]
            loss = base - rec
            dec[f"{source} | {s}"] = {"highest_fpr": round(float(fpr.max()), 4), "highest_fpr_level": fpr.idxmax(), "highest_recall_loss": round(float(loss.max()), 4),
                                      "highest_loss_cell": loss.idxmax(), "target_met": bool(fpr.max() <= MAX_FPR and loss.max() <= MAX_LOSS)}
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "combined_detector.csv", index=False, lineterminator="\n", float_format="%.6f")
    manifest.write_json(OUT / "decision.json", {"proposed": PROPOSED, "decided_on": "Enron", "success": dec[f"Enron | {PROPOSED}"]["target_met"], "all": dec})
    manifest.write_json(OUT / "run_manifest.json", {"script": "scripts/combined_detector.py", "seed": SEED, "draws": DRAWS, "sizes": list(SIZES), "systems": {k: list(v) for k, v in SYSTEMS.items()},
                                                    "max_fpr": MAX_FPR, "max_recall_loss": MAX_LOSS, "per_row_sha256": manifest.sha256_file(R07 / "per_row_predictions.csv.gz")})
    print("rows", len(t))


if __name__ == "__main__":
    main()
