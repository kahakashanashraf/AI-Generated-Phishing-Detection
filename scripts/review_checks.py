"""Additional analyses asked for in a pre-submission review (deviation 30, descriptive). Existing scores, ratings and texts only.

  R1 threshold stability   tau5 recomputed on 2,000 bootstrap samples of the validation set, and other target rates; score shift without a threshold
  R2 rated composed emails false alarms on composed emails that the raters found plausible or not, and a worst-case bound
  R3 composed emails       length, form and cue words by generator; false alarms by length relative to the parent
  R4 exclusion of rewrites parents with a kept and an excluded rewrite compared; PE1 re-weighted to all 1,000 parents
  R5 AI-written corpora    LLMGen and Greco24 for every detector and mitigation
  R6 prevalence            share of true alerts and number of false alerts at 0.1%, 1% and 5% phishing

Usage: python scripts/review_checks.py --private DIR     (DIR: folder with the private Kaggle outputs; texts are read, only counts are written)
Output: results/07f_review_checks/*.csv and run_manifest.json
"""

import argparse
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "scripts" / "notebook_builders"), str(REPO / "scripts")]
from detector_comparison import GENS, R07  # noqa: E402
from phishbench import interventions, manifest, stats, textnorm  # noqa: E402

OUT = REPO / "results/07f_review_checks"
D = {("D2", "R1"): "D2|R1|M0|s2026", ("D5", "R1"): "D5|R1|M0|ens", ("D2", "R2"): "D2|R2|M0|s2026", ("D5", "R2"): "D5|R2|M0|ens"}
SEED, B_TAU, B = 2026, 2000, 10_000
PRIVATE = {"parents": "01_current_20261129/private_01/records.jsonl.gz", "qwen2.5-7b": "dataset_03_qwen2-5-7b/generated_qwen2.5-7b.jsonl.gz",
           "phi-3.5-mini": "03-phi-3.5-mini-cont_20261129T080508/private_03/generated_phi-3.5-mini.jsonl.gz"}
PROMPT_SLOT = r"\[(?!URL_|EMAIL_|PHONE_)[A-Za-z][^\[\]\n]{1,40}\]"      # an unfilled slot such as [Your Name]


def pct(v):
    lo, hi = np.percentile(v, [2.5, 97.5])
    return {"mean": float(np.mean(v)), "low": float(lo), "high": float(hi)}


def pairs(d, model, level):
    """Every kept output of one level with its own original: scores and decisions."""
    g = d[d["model_id"] == model]
    l0 = g[g["cell"] == "EXT-legit-L0"].set_index("parent_id")
    c = g[g["cell"].isin([f"EXT-legit-{level}-{x}" for x in GENS])].copy()
    c["generator"] = c["cell"].str.split(f"-{level}-").str[1]
    c["s0"], c["d0"] = c["parent_id"].map(l0["score"]).to_numpy(), c["parent_id"].map(l0["dec5"]).to_numpy()
    assert c["s0"].notna().all()
    return c


def r1(d):
    rows, shift = [], []
    for (det, reg), m in D.items():
        g = d[d["model_id"] == m]
        v = g[(g["cell"] == "VALIDATION")]
        y, s = v["label"].to_numpy(int), v["score"].to_numpy()
        neg = s[y == 0]
        ext, inn = (g[g["cell"] == c]["score"].to_numpy() for c in ("EXT-legit-L0", "IN-legit-L0"))
        ph = {k: g[g["cell"] == c]["score"].to_numpy() for k, c in (("recall_2022", "EXT-phish-H"), ("recall_modern", "MODERN-phish"))}
        P = {L: pairs(d, m, L) for L in ("L3", "L4")}

        def at(t):
            e, i = (ext >= t).mean(), (inn >= t).mean()
            o = {"fpr_in_source": i, "fpr_L0": e, "source_gap": e - i}
            for L, p in P.items():
                o[f"fpr_{L}"] = (p["score"] >= t).mean()
                o[f"delta_{L}"] = ((p["score"] >= t).astype(int) - (p["s0"] >= t).astype(int)).mean()
            return o | {k: (x >= t).mean() for k, x in ph.items()}

        for a in (0.01, 0.02, 0.05, 0.10, 0.20):
            t = stats.threshold_at_fpr(y, s, a)
            rows += [{"detector": det, "regime": reg, "analysis": f"target rate {a:.0%}", "n_validation_legitimate": len(neg), "measure": k, "mean": x} for k, x in ({"threshold": t} | at(t)).items()]
        rng, out = np.random.default_rng(SEED), {}
        for _ in range(B_TAU):
            b = rng.choice(neg, len(neg), replace=True)
            t = stats.threshold_at_fpr(np.zeros(len(b)), b, 0.05)
            for k, x in ({"threshold": t} | at(t)).items():
                out.setdefault(k, []).append(x)
        rows += [{"detector": det, "regime": reg, "analysis": "bootstrap of the validation emails, target rate 5%", "n_validation_legitimate": len(neg), "measure": k, **pct(x)} for k, x in out.items()]
        for L in ("L1", "L2", "L3", "L4"):
            p = pairs(d, m, L)
            up = (p["score"] > p["s0"]).to_numpy(float) + 0.5 * (p["score"] == p["s0"]).to_numpy(float)
            b = stats.cluster_bootstrap_delta(p["parent_id"], np.zeros(len(p)), up, iterations=B, seed=SEED)
            shift.append({"detector": det, "regime": reg, "level": L, "n_pairs": len(p), "share_scored_higher_than_original": up.mean(), "ci95_low": b["ci95"][0], "ci95_high": b["ci95"][1]})
    return pd.DataFrame(rows), pd.DataFrame(shift)


def r2(d):
    it = pd.read_csv(REPO / "results/04_human_validation/score/items.csv").query("task == 'DN'")
    rows, bound = [], []
    q = {("all", "all"): it}
    for x in GENS:
        q[(x, "all")] = it[it["generator"] == x]
    for (gen, _), t in q.items():
        a, b, f = (t[c] for c in ("A_plausible_legitimate", "B_plausible_legitimate", "final_plausible_legitimate"))
        rows.append({"generator": gen, "detector": "", "group": "ratings", "n": len(t), "not_plausible_rater_A": int((a != "yes").sum()), "not_plausible_rater_B": int((b != "yes").sum()),
                     "not_plausible_both": int(((a != "yes") & (b != "yes")).sum()), "raters_disagree": int((a != b).sum()), "not_plausible_final": int((f != "yes").sum()),
                     "disagreements_resolved_as_plausible": int(((a != b) & (f == "yes")).sum())})
        for det in ("D2", "D5"):
            g = d[(d["model_id"] == D[(det, "R1")]) & d["cell"].str.match(r"^(EXT|IN)-legit-")].set_index("sample_id")      # some IDs also occur in the INFULL cells
            dec, par = t["sample_id"].map(g["dec5"]), t["parent_id"].map(g[g["cell"].isin(["EXT-legit-L0", "IN-legit-L0"])]["dec5"])
            assert dec.notna().all() and par.notna().all()
            for name, m in (("plausible (final)", f == "yes"), ("not plausible (final)", f != "yes"), ("plausible for both raters", (a == "yes") & (b == "yes"))):
                for src, k in (("Enron and in-source", m), ("Enron", m & (t["source"] == "EXT")), ("in-source", m & (t["source"] == "IN"))):
                    n = int(k.sum())
                    lo, hi = stats.wilson_ci(int(dec[k].sum()), n) if n else (np.nan, np.nan)
                    rows.append({"generator": gen, "detector": det, "group": f"{name}, {src}", "n": n, "flagged": int(dec[k].sum()) if n else 0, "fpr": dec[k].mean() if n else np.nan, "ci95_low": lo, "ci95_high": hi,
                                 "fpr_original": par[k].mean() if n else np.nan})
        if gen != "all":      # worst case: the share of implausible emails (and its upper 95% limit) is removed and every one of them was flagged
            k, n = int((f != "yes").sum()), len(t)
            for det in ("D2", "D5"):
                p = pairs(d, D[(det, "R1")], "L4").query("generator == @gen")
                for nm, share in (("observed share", k / n), ("upper 95% limit of the share", stats.wilson_ci(k, n)[1])):
                    F = p["dec5"].mean()
                    low = (F - share) / (1 - share)
                    bound.append({"generator": gen, "detector": det, "removed": nm, "share_not_plausible": share, "fpr_L4": F, "lowest_possible_fpr_L4": low, "fpr_L0": p["d0"].mean(), "lowest_possible_delta": low - p["d0"].mean()})
    return pd.DataFrame(rows), pd.DataFrame(bound)


def r3(d, T, cues):
    import re
    rx = {k: re.compile(v) for k, v in cues.items()} | {"unfilled_slot": re.compile(PROMPT_SLOT)}
    feat = []
    for r in T.itertuples():
        x = textnorm.detector_input(r.subject, r.body)
        feat.append({"sample_id": r.sample_id, "parent_id": r.parent_id, "cell": r.cell, "words": textnorm.word_count(r.body), "greeting": bool(interventions._GREETING.search(r.body)),
                     "sign_off": bool(interventions._SIGNOFF.search(r.body)), **{k: bool(v.search(x)) for k, v in rx.items()}})
    F = pd.DataFrame(feat)
    w0 = F[F["cell"] == "EXT-legit-L0"].set_index("parent_id")["words"]
    F["ratio"] = F["words"] / F["parent_id"].map(w0)
    rows = []
    for cell, g in F.groupby("cell"):
        rows.append({"cell": cell, "n": len(g), **{f"words_{n}": g["words"].quantile(q) for n, q in (("p10", .1), ("median", .5), ("p90", .9))}, "ratio_median": g["ratio"].median(),
                     **{f"share_{c}": g[c].mean() for c in ("greeting", "sign_off", *rx)}})
    R, ff = F.set_index("sample_id")["ratio"], F.set_index("sample_id")
    by = []
    for det in ("D2", "D5"):
        p = pairs(d, D[(det, "R1")], "L4")
        p["ratio"], p["slot"] = p["sample_id"].map(R), p["sample_id"].map(ff["unfilled_slot"])
        for gen, g in [("all", p), *p.groupby("generator")]:
            for nm, m in (("all", g["ratio"] > 0), ("less than half", g["ratio"] < .5), ("0.5 to 0.8", g["ratio"].between(.5, .8, inclusive="left")), ("0.8 to 1.25 (similar length)", g["ratio"].between(.8, 1.25)),
                          ("1.25 to 2", (g["ratio"] > 1.25) & (g["ratio"] <= 2)), ("more than 2", g["ratio"] > 2), ("no unfilled slot", ~g["slot"].astype(bool)), ("with an unfilled slot", g["slot"].astype(bool))):
                k = g[m]
                if len(k) >= 20:
                    b = stats.cluster_bootstrap_delta(k["parent_id"], k["d0"], k["dec5"], iterations=B, seed=SEED)
                    by.append({"detector": det, "generator": gen, "length_of_composed_email_relative_to_original": nm, "n_pairs": len(k), "fpr_L0": k["d0"].mean(), "fpr_L4": k["dec5"].mean(), "delta": b["delta"], "ci95_low": b["ci95"][0], "ci95_high": b["ci95"][1]})
    return pd.DataFrame(rows), pd.DataFrame(by), w0


def r4(d, T, w0):
    P = T[T["cell"] == "EXT-legit-L0"].set_index("parent_id")
    tok = P.apply(lambda r: bool(textnorm.lock_placeholders(textnorm.detector_input(r["subject"], r["body"]))[1]), axis=1)
    rows, rw = [], []
    for det in ("D2", "D5"):
        p = pairs(d, D[(det, "R1")], "L3")
        l0 = d[(d["model_id"] == D[(det, "R1")]) & (d["cell"] == "EXT-legit-L0")].set_index("parent_id")["dec5"]
        base = pd.DataFrame({"d0": l0, "words": w0.reindex(l0.index), "token": tok.reindex(l0.index)})
        base["tertile"] = pd.qcut(base["words"], 3, labels=False)
        base["s"] = base["d0"].astype(str) + base["tertile"].astype(str) + base["token"].astype(int).astype(str)
        for gen in GENS:
            k = base.index.isin(p[p["generator"] == gen]["parent_id"])
            for nm, m in (("kept", k), ("excluded", ~k)):
                rows.append({"detector": det, "generator": gen, "rewrite": nm, "n_parents": int(m.sum()), "fpr_of_original": base["d0"][m].mean(), "median_words_of_original": base["words"][m].median(), "share_with_protected_token": base["token"][m].mean()})
        n_all = base["s"].value_counts()
        q = p[["parent_id", "generator", "d0", "dec5"]].assign(s=p["parent_id"].map(base["s"]).to_numpy())

        def est(x):      # every generator re-weighted to the strata of all 1,000 parents
            o = []
            for _, g in x.groupby("generator"):
                m = (g["dec5"] - g["d0"]).groupby(g["s"]).mean()
                w = n_all.reindex(m.index)
                o.append(float((m * w).sum() / w.sum()))
            return float(np.mean(o))
        groups = {k: g for k, g in q.groupby("parent_id")}
        keys, rng = list(groups), np.random.default_rng(SEED)
        ix = [q.index.get_indexer(groups[k].index) for k in keys]
        dr = [est(q.iloc[np.concatenate([ix[i] for i in rng.integers(0, len(keys), len(keys))])]) for _ in range(1000)]
        plain = (q["dec5"] - q["d0"]).groupby(q["generator"]).mean().mean()
        rw.append({"detector": det, "strata": int(q["s"].nunique()), "strata_all_parents": len(n_all), "delta_kept_pairs_equal_generators": plain, "delta_reweighted_to_all_parents": est(q), "ci90_low": np.percentile(dr, 5), "ci90_high": np.percentile(dr, 95)})
    ex = []
    for gen in GENS:
        s = pd.read_csv(REPO / f"results/03_generation/{gen}/generation_summary.csv")
        s = s[s["cell"].str.startswith("EXT-legit-") & s["reason"].notna()]
        ex.append(s[["cell", "level", "reason", "count"]].assign(generator=gen))
    return pd.DataFrame(rows), pd.DataFrame(rw), pd.concat(ex)


def r5(d):
    from sklearn.metrics import roc_auc_score
    rows = []
    for m, g in d[d["model_id"].str.match(r"^(D[123]\|R[12]\|M[0-5]\|s2026|D[45]\|R[12]\|M[0-5]\|ens|D6\|.*)$")].groupby("model_id"):
        for c in ("LLMGen", "Greco24"):
            a, b = g[g["cell"] == f"{c}-legit"], g[g["cell"] == f"{c}-phish"]
            if len(a) and len(b):
                rows.append({"model_id": m, "corpus": c, "n_legitimate": len(a), "n_phishing": len(b), "fpr": a["dec5"].mean(), "recall": b["dec5"].mean(), "auroc": roc_auc_score(np.r_[np.zeros(len(a)), np.ones(len(b))], np.r_[a["score"], b["score"]])})
    return pd.DataFrame(rows)


def r6(d):
    rows = []
    for det in ("D2", "D5"):
        g = d[d["model_id"] == D[(det, "R1")]]
        rec = g[g["cell"] == "MODERN-phish"]["dec5"].mean()
        F = {"in-source human": g[g["cell"] == "IN-legit-L0"]["dec5"].mean(), "Enron, human": g[g["cell"] == "EXT-legit-L0"]["dec5"].mean(), "Enron, rewritten": pairs(d, D[(det, "R1")], "L3")["dec5"].mean(), "Enron, composed": pairs(d, D[(det, "R1")], "L4")["dec5"].mean()}
        for k, f in F.items():
            for pi in (0.001, 0.01, 0.05):
                rows.append({"detector": det, "legitimate_email": k, "fpr": f, "recall_modern": rec, "prevalence": pi, "precision": pi * rec / (pi * rec + (1 - pi) * f), "false_alerts_per_true_alert": (1 - pi) * f / (pi * rec), "false_alerts_per_10000_emails": 1e4 * (1 - pi) * f})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--private", type=Path, required=True)
    a = ap.parse_args()
    src = (REPO / "scripts/notebook_builders/build_07.py").read_text(encoding="utf-8")      # the cue words of X4, read from the builder of 07
    i = src.index('"X4_CUES": ') + len('"X4_CUES": ')
    cues = eval(src[i:src.index("},", i) + 1], {"__builtins__": {}})
    d = pd.read_csv(R07 / "per_row_predictions.csv.gz")
    recs = []
    for k, f in PRIVATE.items():
        with gzip.open(a.private / f, "rt", encoding="utf-8") as fh:
            recs += [r for r in map(json.loads, fh) if r["cell"] in ("EXT-legit-L0", "LLMGen-legit", "Greco24-legit") or (k != "parents" and r["cell"].startswith("EXT-legit-L"))]
    T = pd.DataFrame(recs)[["sample_id", "parent_id", "cell", "subject", "body"]].fillna({"subject": "", "body": ""})
    OUT.mkdir(parents=True, exist_ok=True)
    out = {}
    out["r1_threshold_stability"], out["r1_score_shift"] = r1(d)
    out["r2_rated_composed_emails"], out["r2_worst_case"] = r2(d)
    out["r3_composed_characteristics"], out["r3_effect_by_length"], w0 = r3(d, T, cues)
    out["r4_kept_and_excluded"], out["r4_reweighted_effect"], out["r4_exclusion_reasons"] = r4(d, T, w0)
    out["r5_ai_written_corpora"], out["r6_prevalence"] = r5(d), r6(d)
    for k, t in out.items():
        t.to_csv(OUT / f"{k}.csv", index=False, lineterminator="\n", float_format="%.6f")
        print(k, t.shape)
    b = d[d["model_id"] == D[("D5", "R1")]]      # check against published values
    assert abs(b[b["cell"] == "EXT-legit-L0"]["dec5"].mean() - 0.538) < 1e-9 and len(pairs(d, D[("D5", "R1")], "L3")) == 1452
    manifest.write_json(OUT / "run_manifest.json", {"script": "scripts/review_checks.py", "seed": SEED, "bootstrap_threshold": B_TAU, "bootstrap": B, "per_row_sha256": manifest.sha256_file(R07 / "per_row_predictions.csv.gz"),
                                                    "private_sha256": {k: manifest.sha256_file(a.private / f) for k, f in PRIVATE.items()}})


if __name__ == "__main__":
    main()
