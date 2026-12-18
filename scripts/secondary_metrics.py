"""Pre-registered secondary metrics that notebook 07 did not compute (deviation 25): AUROC, AUPRC, Brier score, ECE and risk-coverage.

Usage: python scripts/secondary_metrics.py
Reads only the committed, text-free per-email scores of notebook 07. Descriptive; no claim uses these values.
Definitions: AUROC, AUPRC, Brier and ECE need both classes, so each legitimate cell is paired with the phishing cell of
its source. Brier and ECE treat the score as a probability and depend on the class mix of the pair. For risk-coverage, emails are
ranked by the distance of their score from tau5 on the logit scale; risk is the share of wrong tau5 decisions among the emails kept.
"""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

REPO = Path(__file__).resolve().parents[1]
SRC, OUT = REPO / "results/07_confirmatory", REPO / "results/07b_secondary_metrics"
GENS = ["qwen2.5-7b", "phi-3.5-mini"]
PAIRS = ([("IN-legit-L0", "IN-phish-H"), ("EXT-legit-L0", "EXT-phish-H"), ("EXT-legit-L0", "MODERN-phish"), ("EXT2-legit-L0", "EXT-phish-H"),
          ("EXT3-legit-L0", "MODERN-phish"), ("LLMGen-legit", "LLMGen-phish"), ("Greco24-legit", "Greco24-phish")]
         + [(f"EXT-legit-L{l}-{g}", "EXT-phish-H") for l in (1, 2, 3, 4) for g in GENS]
         + [(f"EXT-legit-L3-{g}", f"EXT-phish-L3-{g}") for g in GENS]
         + [(f"IN-legit-L{l}-{g}", "IN-phish-H") for l in (1, 2, 3, 4) for g in GENS])
COVERAGE = (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1)


def ece(y, p, bins, equal_mass=False):
    """Weighted mean of |observed share - mean score| over bins of equal width or of equal size."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    groups = np.array_split(np.argsort(p, kind="stable"), bins) if equal_mass else \
        [np.flatnonzero(np.minimum((p * bins).astype(int), bins - 1) == b) for b in range(bins)]
    return float(sum(len(g) / len(p) * abs(y[g].mean() - p[g].mean()) for g in groups if len(g)))


def risk_at(y, dec, conf):
    wrong = (np.asarray(y) != np.asarray(dec))[np.argsort(-np.asarray(conf), kind="stable")]
    cum = np.cumsum(wrong) / np.arange(1, len(wrong) + 1)
    return float(cum.mean()), {c: float(cum[max(1, int(round(c * len(wrong)))) - 1]) for c in COVERAGE}


def main():
    f = SRC / "per_row_predictions.csv.gz"
    d = pd.read_csv(f)
    tau = {m: v["tau5"] for m, v in json.loads((SRC / "thresholds.json").read_text(encoding="utf-8")).items()}
    by = {k: g for k, g in d.groupby(["model_id", "cell"])}
    rows, curve = [], []
    for m in d["model_id"].unique():
        for lc, pc in PAIRS:
            if (m, lc) not in by or (m, pc) not in by:
                continue
            x = pd.concat([by[m, lc], by[m, pc]])
            y, p, dec = x["label"].to_numpy(), x["score"].to_numpy(float), x["dec5"].to_numpy()
            z = lambda v: np.log(np.clip(v, 1e-9, 1 - 1e-9) / (1 - np.clip(v, 1e-9, 1 - 1e-9)))
            aurc, r = risk_at(y, dec, np.abs(z(p) - z(tau[m])))
            rows.append({"model": m, "legit_cell": lc, "phish_cell": pc, "n_legit": int((y == 0).sum()), "n_phish": int((y == 1).sum()),
                         "auroc": roc_auc_score(y, p), "auprc": average_precision_score(y, p), "brier": brier_score_loss(y, p),
                         "ece_10_equal_width": ece(y, p, 10), "ece_15_equal_mass": ece(y, p, 15, True), "aurc": aurc,
                         **{f"risk_at_coverage_{int(c * 100)}": r[c] for c in COVERAGE}})
    OUT.mkdir(parents=True, exist_ok=True)
    out = pd.DataFrame(rows); out.to_csv(OUT / "pair_metrics.csv", index=False, lineterminator="\n", float_format="%.6f")
    h4b = pd.read_csv(SRC / "h4b_failure_decomposition.csv").merge(out, on=["model", "legit_cell", "phish_cell"], suffixes=("_07", ""))
    gap = float((h4b["auroc_07"] - h4b["auroc"]).abs().max())
    assert len(h4b) and gap < 1e-9, f"AUROC differs from notebook 07 by {gap}"
    (OUT / "run_manifest.json").write_text(json.dumps({"script": "scripts/secondary_metrics.py", "input": f.relative_to(REPO).as_posix(),
        "input_sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "rows": len(out), "models": int(out["model"].nunique()),
        "auroc_rows_checked_against_07": len(h4b), "max_auroc_difference": gap}, indent=2) + "\n", encoding="utf-8")
    print(len(out), "rows;", len(h4b), "AUROC values match notebook 07")


if __name__ == "__main__":
    main()
