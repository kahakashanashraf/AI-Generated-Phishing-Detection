"""Intervals that include the uncertainty of the threshold, and two further checks (deviation 32, descriptive). Existing scores and ratings only.

  J  joint interval  in each of 10,000 draws, the legitimate validation emails are resampled and tau5 is recomputed, and the test parents
                     (with all their versions) are resampled independently. The trained detectors stay fixed.
  E  external human  change of the false-positive rate on human email from three external sources under the trained mitigations
  P  plausible       PE2 on the composed Enron emails that were rated plausible

Usage: python scripts/threshold_uncertainty.py     (about five minutes)
Output: results/07h_threshold_uncertainty/*.csv and run_manifest.json
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]
from detector_comparison import GENS, R07  # noqa: E402
from paired_test_checks import MITS, MODELS  # noqa: E402
from phishbench import manifest, stats  # noqa: E402

OUT = REPO / "results/07h_threshold_uncertainty"
SEED, B = 2026, 10_000


def q(x):
    v = np.percentile(x, [5, 95, 2.5, 97.5])
    return dict(zip(("ci90_low", "ci90_high", "ci95_low", "ci95_high"), map(float, v)))


def joint(d):
    rows = []
    for (det, reg, txt), m in MODELS.items():
        g = d[d["model_id"] == m]
        pre = "FM|" if txt == "format-matched" else ""
        val = g[g["cell"] == "VALIDATION"]
        neg = val.loc[val["label"] == 0, "score"].to_numpy()
        tau = stats.threshold_at_fpr(val["label"].to_numpy(int), val["score"].to_numpy(), 0.05)
        l0 = g[g["cell"] == f"{pre}EXT-legit-L0"].set_index("parent_id")
        assert len(l0) == 1000 and ((l0["score"] >= tau).astype(int) == l0["dec5"]).all(), (m, txt)      # the published decisions are reproduced
        rng = np.random.default_rng(SEED)
        zero = np.zeros(len(neg))
        drawn = np.array([stats.threshold_at_fpr(zero, rng.choice(neg, len(neg)), 0.05) for _ in range(B)])
        ts, at = np.unique(np.r_[tau, drawn], return_inverse=True)
        i0, at = at[0], at[1:]
        W = rng.multinomial(len(l0), np.full(len(l0), 1 / len(l0)), B).astype(float)
        row = {"detector": det, "regime": reg, "text": txt, "n_validation_legitimate": len(neg)}

        def add(name, num, den, n):
            """num: parents x thresholds, den: pairs per parent."""
            size = W @ den
            fixed = (W @ num[:, i0]) / size
            both = np.empty(B)
            for k in range(len(ts)):
                r = at == k
                both[r] = (W[r] @ num[:, k]) / size[r]
            for nm, x in (("threshold fixed", fixed), ("threshold resampled too", both)):
                rows.append({**row, "measure": name, "n": n, "interval": nm, "estimate": num[:, i0].sum() / den.sum(), **q(x), "share_of_draws_above_zero": float((x > 0).mean())})

        s0 = l0["score"].to_numpy()[:, None] >= ts
        add("false-positive rate, human Enron email", s0.astype(float), np.ones(len(l0)), len(l0))
        for name, level in (("PE1, L3 - L0", "L3"), ("PE2, L4 - L0", "L4")):
            num, den = np.zeros((len(l0), len(ts))), np.zeros(len(l0))
            for x in GENS:
                c = g[g["cell"] == f"{pre}EXT-legit-{level}-{x}"]
                pos = l0.index.get_indexer(c["parent_id"])
                assert (pos >= 0).all() and len(set(pos)) == len(pos)
                num[pos] += (c["score"].to_numpy()[:, None] >= ts).astype(float) - s0[pos]
                den[pos] += 1
            add(name, num, den, int(den.sum()))
    r = pd.DataFrame(rows)
    for (det, name), v in {("D2", "PE1, L3 - L0"): 0.0757575757575758, ("D5", "PE1, L3 - L0"): 0.15426997245179064}.items():      # published values
        x = r.query("detector == @det and measure == @name and regime == 'R1' and text == 'as written'")["estimate"]
        assert np.allclose(x, v), (det, name, x.tolist())
    return r


def external(d):
    rows = []
    for det, mits in MITS.items():
        base = d[d["model_id"] == MODELS[(det, "R1", "as written")]]
        for src, cell in (("in-source", "IN-legit-L0"), ("Enron", "EXT-legit-L0"), ("Clinton", "EXT2-legit-L0"), ("Apache", "EXT3-legit-L0")):
            a = base[base["cell"] == cell].set_index("sample_id")
            for m, model in mits.items():
                b = d[(d["model_id"] == model) & (d["cell"] == cell)].set_index("sample_id")["dec5"].reindex(a.index)
                assert b.notna().all()
                r = stats.cluster_bootstrap_delta(a["parent_id"].to_numpy(), a["dec5"].to_numpy(), b.to_numpy(int), iterations=B, seed=SEED)
                rows.append({"detector": det, "mitigation": m, "source": src, "n": len(a), "fpr_M0": a["dec5"].mean(), "fpr_mitigated": b.mean(), "delta": r["delta"], "ci95_low": r["ci95"][0], "ci95_high": r["ci95"][1],
                             "one_sided_95_upper": r["one_sided_95_upper"], "rises_by_at_most_2_points": bool(r["one_sided_95_upper"] <= 0.02)})
    return pd.DataFrame(rows)


def plausible(d):
    it = pd.read_csv(REPO / "results/04_human_validation/score/items.csv").query("task == 'DN' and source == 'EXT'")
    groups = {"all rated": it["final_plausible_legitimate"].notna(), "plausible (final)": it["final_plausible_legitimate"] == "yes",
              "plausible for both raters": (it["A_plausible_legitimate"] == "yes") & (it["B_plausible_legitimate"] == "yes")}
    rows = []
    for det in ("D2", "D5"):
        g = d[(d["model_id"] == MODELS[(det, "R1", "as written")]) & d["cell"].str.match(r"^EXT-legit-")].set_index("sample_id")["dec5"]
        for name, k in groups.items():
            t = it[k]
            new, old = t["sample_id"].map(g), t["parent_id"].map(g)
            assert new.notna().all() and old.notna().all()
            r = stats.cluster_bootstrap_delta(t["parent_id"].to_numpy(), old.to_numpy(int), new.to_numpy(int), iterations=B, seed=SEED)
            rows.append({"detector": det, "group": name, "n_pairs": len(t), "n_parents": t["parent_id"].nunique(), "flagged_original": int(old.sum()), "flagged_composed": int(new.sum()), "delta": r["delta"], "ci95_low": r["ci95"][0], "ci95_high": r["ci95"][1]})
    return pd.DataFrame(rows)


def main():
    src = R07 / "per_row_predictions.csv.gz"
    use = set(MODELS.values()) | {m for v in MITS.values() for m in v.values()}
    d = pd.read_csv(src, usecols=["model_id", "cell", "sample_id", "parent_id", "label", "score", "dec5"])
    d = d[d["model_id"].isin(use)]
    OUT.mkdir(parents=True, exist_ok=True)
    for name, f in (("joint_intervals", joint), ("external_human_email", external), ("plausible_composed", plausible)):
        t = f(d)
        t.to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
        print(name, t.shape)
    (OUT / "run_manifest.json").write_text(json.dumps({"script": "scripts/threshold_uncertainty.py", "seed": SEED, "bootstrap": B, "per_row_sha256": manifest.sha256_file(src)}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
