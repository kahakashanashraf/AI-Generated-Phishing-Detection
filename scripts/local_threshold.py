"""Does a threshold set on local human email repair the false alarms? (deviation 28, exploratory)

For each detector and each external source of human legitimate email, a random sample of n original emails sets the threshold at a
5% false-alarm rate (the rule of stats.threshold_at_fpr, legitimate email only). The threshold is then tested on the emails whose
originals were not in the sample, on their AI versions, and on the phishing cells. No detector is trained or scored again.

Usage: python scripts/local_threshold.py [--selftest] [--scores DIR ...]     (--scores: as in detector_comparison.py)
Output: results/07d_local_threshold/{local_threshold.csv, run_manifest.json}
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]
from detector_comparison import GENS, PHISH, R07, load_07, load_new  # noqa: E402
from phishbench import manifest, stats  # noqa: E402

OUT = REPO / "results/07d_local_threshold"
SEED, DRAWS, SIZES, TARGET = 2026, 1000, (50, 100, 200), 0.05
SOURCES = {"Enron": ("EXT", ("L1", "L2", "L3", "L4")), "Clinton": ("EXT2", ()), "Apache": ("EXT3", ("L3", "L4")),
           "Enron, format-matched": ("FM|EXT", ("L3", "L4"))}


def local_threshold(s: np.ndarray, target: float = TARGET) -> float:
    """Smallest calibration score t with mean(s >= t) <= target, or just above the largest score if there is none."""
    o = np.sort(s)[::-1]
    k = int(np.floor(target * len(o) + 1e-9))
    top = o[:k][o[:k] > o[k]]
    return float(top.min()) if len(top) else float(np.nextafter(o[0], np.inf))


def selftest() -> None:
    rng = np.random.default_rng(1)
    for n in (50, 100, 200):
        for dec in (1, 2, 8):      # few decimals give many ties
            for _ in range(200):
                s = rng.random(n).round(dec)
                assert local_threshold(s) == stats.threshold_at_fpr(np.zeros(n), s, TARGET), (n, dec)
    print("threshold rule equals stats.threshold_at_fpr on 1,800 random samples")


def evaluate(g: pd.DataFrame, src: str, levels: tuple, phish: dict) -> list[dict]:
    """All draws for one detector and one source. g: scores and tau5 decisions of this detector."""
    l0 = g[g["cell"] == f"{src}-legit-L0"].sort_values("parent_id")
    if l0.empty:
        return []
    assert l0["parent_id"].is_unique
    pos = pd.Series(np.arange(len(l0)), index=l0["parent_id"])
    s0, d0 = l0["score"].to_numpy(), l0["dec5"].to_numpy()
    legit = {"L0": (np.arange(len(l0)), s0, d0)}
    for L in levels:
        c = g[g["cell"].isin([f"{src}-legit-{L}-{x}" for x in GENS])]
        c = c[c["parent_id"].isin(pos.index)]
        if len(c):
            legit[L] = (pos[c["parent_id"]].to_numpy(), c["score"].to_numpy(), c["dec5"].to_numpy())
    rows = []
    for n in SIZES:
        rng = np.random.default_rng(SEED)      # the same draws for every detector
        out = {}
        add = lambda k, v: out.setdefault(k, []).append(v)
        for _ in range(DRAWS):
            cal = rng.choice(len(l0), n, replace=False)
            t = local_threshold(s0[cal])
            test = np.ones(len(l0), bool)
            test[cal] = False
            for L, (p, s, d) in legit.items():
                m = test[p]
                new, old = s[m] >= t, d[m]
                add(("fpr", L, "local"), new.mean())
                add(("fpr", L, "fixed"), old.mean())
                if L != "L0":
                    add(("paired_change", L, "local"), (new.astype(float) - (s0[p[m]] >= t)).mean())
                    add(("paired_change", L, "fixed"), (old.astype(float) - d0[p[m]]).mean())
            for k, (s, d) in phish.items():
                add(("recall", k, "local"), (s >= t).mean())
                add(("recall", k, "fixed"), d.mean())
        for (what, cell, thr), v in out.items():
            lo, hi = np.percentile(v, [2.5, 97.5])
            rows.append({"n_calibration": n, "measure": what, "cell": cell, "threshold": thr, "mean": float(np.mean(v)), "p2.5": lo, "p97.5": hi})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--scores", nargs="*", type=Path, default=[])
    a = ap.parse_args()
    selftest()
    if a.selftest:
        return
    d = load_07()
    if a.scores:
        d = pd.concat([d, load_new(a.scores, dict(zip(d["sample_id"], d["parent_id"])))[0]], ignore_index=True)
    rows = []
    for m, g in d.groupby("model_id"):
        det, regime = m.split("|")[:2]
        phish = {k: (c["score"].to_numpy(), c["dec5"].to_numpy()) for k, cells in PHISH.items() if len(c := g[g["cell"].isin(cells)])}
        for name, (src, levels) in SOURCES.items():
            # format-matched scores are in the M0fm models (D1-D5) or in the same model (D6-D10)
            if name != "Enron, format-matched" and "M0fm" in m:
                continue
            use = {} if name == "Enron, format-matched" else phish
            rows += [{"model_id": m, "detector": det, "regime": regime, "source": name, **r} for r in evaluate(g, src, levels, use)]
    OUT.mkdir(parents=True, exist_ok=True)
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "local_threshold.csv", index=False, lineterminator="\n", float_format="%.6f")
    manifest.write_json(OUT / "run_manifest.json", {"script": "scripts/local_threshold.py", "seed": SEED, "draws": DRAWS, "sizes": list(SIZES), "target_fpr": TARGET,
                                                    "detectors": sorted(t["detector"].unique()), "per_row_sha256": manifest.sha256_file(R07 / "per_row_predictions.csv.gz")})
    print("rows", len(t))


if __name__ == "__main__":
    main()
