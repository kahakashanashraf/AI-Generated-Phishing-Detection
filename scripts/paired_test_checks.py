"""Checks of the paired tests and of the pooled estimates (deviation 31). Existing scores and simulated data only.

  E  estimand     PE1 and PE2 with three weightings: every output equal (published), every generator equal, every parent equal
  T  other tests  every clustered McNemar decision of PE0, PE1, PE2 and PE3 (a) repeated with Obuchowski 1998, Durkalski et al. 2003 and a sign-flip test
  S  simulation   type I error of these tests, and of the equivalence rule, for the real cluster sizes

Usage: python scripts/paired_test_checks.py     (about one minute)
Output: results/07g_paired_test_checks/*.csv and run_manifest.json
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "scripts")]
from detector_comparison import GENS, R07  # noqa: E402
from phishbench import manifest, stats  # noqa: E402

OUT = REPO / "results/07g_paired_test_checks"
SEED, B, SIMS, BOOT = 2026, 10_000, 10_000, 1_000
MODELS = {(d, r, t): f"{d}|{r}|{'M0' if t == 'as written' else 'M0fm'}|{'s2026' if d == 'D2' else 'ens'}" for d in ("D2", "D5") for r in ("R1", "R2") for t in ("as written", "format-matched")}
MITS = {d: {m: f"{d}|{'R2|M0' if m == 'M3' else 'R1|' + m}|{e}" for m in ("M1", "M2", "M3", "M4", "M5")} for d, e in (("D2", "s2026"), ("D5", "ens"))}


def three_tests(diff, n):
    """diff: b_k - c_k per cluster, n: pairs per cluster; the last axis runs over clusters. Returns chi-square statistics."""
    diff, w = np.asarray(diff, float), np.asarray(diff, float) / n
    k = diff.shape[-1]
    with np.errstate(invalid="ignore", divide="ignore"):
        eq6 = np.nan_to_num(diff.sum(-1) ** 2 / (diff ** 2).sum(-1))
        dur = np.nan_to_num(w.sum(-1) ** 2 / (w ** 2).sum(-1))
    return {"Eq 6 (used)": eq6, "Obuchowski 1998": (k - 1) / k * eq6, "Durkalski 2003": dur}


def sign_flip(diff, iterations=B, seed=SEED):
    """Two-sided randomisation test: under the null, original and AI version of a parent may be swapped, all pairs of the parent together."""
    x = diff[diff != 0]
    rng, hit, obs = np.random.default_rng(seed), 0, abs(x.sum())
    for _ in range(10):
        s = rng.integers(0, 2, (iterations // 10, len(x)), dtype=np.int8) * 2 - 1
        hit += int((np.abs(s @ x) >= obs).sum())
    return (hit + 1) / (iterations + 1)


def pairs(d, key, level):
    m, pre = MODELS[key], "FM|" if key[2] == "format-matched" else ""
    g = d[d["model_id"] == m]
    l0 = g[g["cell"] == f"{pre}EXT-legit-L0"].set_index("parent_id")["dec5"]
    out = pd.concat([g[g["cell"] == f"{pre}EXT-legit-{level}-{x}"].assign(generator=x) for x in GENS])
    out["d0"] = out["parent_id"].map(l0)
    assert len(out) and out["d0"].notna().all()
    out["diff"] = out["dec5"] - out["d0"]
    return out[["parent_id", "generator", "d0", "dec5", "diff"]]


def estimands(d):
    rows = []
    for key in MODELS:
        for name, level in (("PE1", "L3"), ("PE2", "L4")):
            p = pairs(d, key, level)
            t = p.pivot(index="parent_id", columns="generator", values="diff")[list(GENS)].to_numpy()
            has, v = ~np.isnan(t), np.nan_to_num(t)
            W = np.random.default_rng(SEED).multinomial(len(t), np.full(len(t), 1 / len(t)), B).astype(np.float64)
            per_parent = v.sum(1) / has.sum(1)
            est = {"every output equal (published)": (v.sum() / has.sum(), (W @ v.sum(1)) / (W @ has.sum(1))),
                   "every generator equal": ((v.sum(0) / has.sum(0)).mean(), ((W @ v) / (W @ has)).mean(1)),
                   "every parent equal": (per_parent.mean(), (W @ per_parent) / len(t))}
            for w, (x, b) in est.items():
                q = np.percentile(b, [5, 95, 2.5, 97.5])
                rows.append({"endpoint": name, "detector": key[0], "regime": key[1], "text": key[2], "weighting": w, "n_pairs": int(has.sum()), "n_parents": len(t), "parents_with_one_output": int((has.sum(1) == 1).sum()),
                             "delta": x, "ci90_low": q[0], "ci90_high": q[1], "ci95_low": q[2], "ci95_high": q[3]})
    return pd.DataFrame(rows)


def one_test(name, det, comp, diff, parent):
    g = pd.DataFrame({"p": parent, "d": diff}).groupby("p")["d"].agg(["sum", "size"])
    s = three_tests(g["sum"].to_numpy(), g["size"].to_numpy())
    return {"endpoint": name, "detector": det, "comparison": comp, "n_pairs": len(diff), "n_parents": len(g), "delta": float(np.mean(diff)),
            **{f"p, {k}": float(chi2.sf(v, 1)) for k, v in s.items()}, "p, sign-flip": sign_flip(g["sum"].to_numpy().astype(int))}


def other_tests(d):
    rows = []
    for (det, reg, txt) in MODELS:
        for level in ("L1", "L2", "L3", "L4"):
            p = pairs(d, (det, reg, txt), level)
            rows.append(one_test({"L3": "PE1 and PE0", "L4": "PE2 and PE0"}.get(level, "PE0"), det, f"{level} against L0, {reg}, {txt}", p["diff"].to_numpy(), p["parent_id"].to_numpy()))
    ai = [f"EXT-legit-L3-{g}" for g in GENS] + [f"EXT-legit-L4-{g}" for g in GENS] + ["LLMGen-legit"]
    ph = ["EXT-phish-H"] + [f"EXT-phish-L3-{g}" for g in GENS] + ["LLMGen-phish"]
    pub = pd.read_csv(R07 / "pe3_mitigations.csv").query("analysis == 'primary'").set_index(["detector", "mitigation"])
    for det, mits in MITS.items():
        base = d[(d["model_id"] == MODELS[(det, "R1", "as written")])]
        a = base[base["cell"].isin(ai)].set_index(["cell", "sample_id"])
        phs = base[base["cell"].isin(ph)].set_index(["cell", "sample_id"])
        for m in (*mits, "M6"):
            if m == "M6":           # the label-free threshold of 07
                pool = phs.sample(n=min(int(round(0.05 / 0.95 * len(a))), len(phs)), random_state=SEED)
                alt = (a["score"] >= stats.alert_budget_threshold(np.r_[a["score"], pool["score"]], 0.10)).astype(int)
            else:
                alt = d[(d["model_id"] == mits[m]) & d["cell"].isin(ai)].set_index(["cell", "sample_id"])["dec5"]
            x = a.join(alt.rename("alt"), how="inner")
            r = one_test("PE3 (a)", det, f"{m} against M0", (x["alt"] - x["dec5"]).to_numpy(), x["parent_id"].to_numpy())
            assert abs(r["delta"] - pub.loc[(det, m), "ai_legit_delta"]) < 1e-9, (det, m, r["delta"])
            rows.append(r)
    t = pd.DataFrame(rows)
    ps = [c for c in t if c.startswith("p, ")]
    family = np.where(t["endpoint"] == "PE3 (a)", "PE3 (a)", t["detector"] + t["comparison"].str[10:])
    for c in ps:                    # Holm as in 07: PE3 (a) over 12 tests; the four level contrasts within each detector (regime and text separately)
        t["Holm " + c] = np.nan
        for _, i in t.groupby(family).groups.items():
            h = stats.holm(dict(zip(i, t.loc[i, c])))
            t.loc[list(h), "Holm " + c] = list(h.values())
    t["same_decision_at_5pct"] = t[["Holm " + c for c in ps]].lt(0.05).nunique(axis=1).eq(1)
    return t


def simulate(a):
    """Original and one or two AI versions of a parent share a normal factor. The marginal rates are equal, so every rejection is a false one."""
    name, size, p, rho, seed = a
    rng, cut = np.random.default_rng(seed), norm.ppf(p)
    size, rej, done = np.asarray(size), {}, 0
    two = size == 2
    while done < SIMS:
        k = 500
        u = np.sqrt(rho) * rng.standard_normal((k, len(size)), dtype=np.float32)
        y = [(u + np.sqrt(1 - rho) * rng.standard_normal((k, len(size)), dtype=np.float32)) < cut for _ in range(3)]
        y0, y1, y2 = (z.astype(np.int8) for z in y)
        diff = (y1 - y0) + np.where(two, y2 - y0, 0)
        s = three_tests(diff, size)
        b = (y1 > y0).sum(1) + ((y2 > y0) & two).sum(1)
        c = (y1 < y0).sum(1) + ((y2 < y0) & two).sum(1)
        s["pooled McNemar, pairs treated as independent"] = (b - c) ** 2 / np.maximum(b + c, 1)
        for t, v in s.items():
            rej[t] = rej.get(t, 0) + int((v > chi2.ppf(0.95, 1)).sum())
        done += k
    return [{"structure": name, "n_parents": len(size), "n_pairs": int(size.sum()), "false_positive_rate": p, "correlation": rho, "test": t, "simulations": done, "type_I_error": v / done} for t, v in rej.items()]


def simulate_tost(a):
    """True difference exactly +3 points: how often the rule 'bootstrap 90% interval inside (-3, 3)' wrongly concludes equivalence; coverage of the interval."""
    size, p, rho, seed = a
    rng, size = np.random.default_rng(seed), np.asarray(size)
    two, n, c0, c1 = size == 2, len(size), norm.ppf(p), norm.ppf(p + 0.03)
    W = rng.multinomial(n, np.full(n, 1 / n), BOOT).astype(np.float32)
    den, wrong, cover, sims = W @ size, 0, 0, 2_000
    for _ in range(4):
        u = np.sqrt(rho) * rng.standard_normal((sims // 4, n), dtype=np.float32)
        z = [u + np.sqrt(1 - rho) * rng.standard_normal((sims // 4, n), dtype=np.float32) for _ in range(3)]
        y0 = (z[0] < c0).astype(np.float32)
        diff = ((z[1] < c1) - y0) + np.where(two, (z[2] < c1) - y0, 0)
        lo, hi = np.percentile(W @ diff.T.astype(np.float32) / den[:, None], [5, 95], axis=0)
        wrong += int(((lo > -0.03) & (hi < 0.03)).sum())
        cover += int(((lo <= 0.03) & (hi >= 0.03)).sum())
    return {"structure": "PE1", "false_positive_rate": p, "correlation": rho, "true_difference": 0.03, "simulations": sims, "bootstrap": BOOT, "wrong_equivalence": wrong / sims, "coverage_of_90pct_interval": cover / sims}


def main():
    d = pd.read_csv(R07 / "per_row_predictions.csv.gz", usecols=["model_id", "cell", "sample_id", "parent_id", "score", "dec5"])
    d = d[d["model_id"].isin({*MODELS.values(), *(v for m in MITS.values() for v in m.values())})]
    OUT.mkdir(parents=True, exist_ok=True)
    size = {n: pairs(d, ("D2", "R1", "as written"), lv).groupby("parent_id").size().to_numpy() for n, lv in (("PE1", "L3"), ("PE2", "L4"))}
    jobs = [(n, size[n], p, r, 100 + i) for i, (n, p, r) in enumerate((n, p, r) for n in size for p in (0.10, 0.42, 0.54) for r in (0.3, 0.6, 0.9))]
    tost = [(size["PE1"], p, r, 300 + i) for i, (p, r) in enumerate((p, r) for p in (0.10, 0.42, 0.54) for r in (0.6, 0.9))]
    with ProcessPoolExecutor(4) as ex:
        f1, f2 = ex.map(simulate, jobs), ex.map(simulate_tost, tost)
        out = {"estimands": estimands(d), "other_tests": other_tests(d)}
        out["simulation_type_I"], out["simulation_equivalence"] = pd.DataFrame([r for x in f1 for r in x]), pd.DataFrame(list(f2))
    e = out["estimands"]
    pub = e[(e["weighting"].str.startswith("every output")) & (e["regime"] == "R1") & (e["text"] == "as written")].set_index(["endpoint", "detector"])["delta"]
    for k, v in {("PE1", "D2"): 0.0757575757575758, ("PE2", "D2"): 0.520624}.items():      # published values
        assert abs(pub[k] - v) < 5e-4, k
    for k, t in out.items():
        t.to_csv(OUT / f"{k}.csv", index=False, lineterminator="\n", float_format="%.6g")
        print(k, t.shape)
    manifest.write_json(OUT / "run_manifest.json", {"script": "scripts/paired_test_checks.py", "seed": SEED, "bootstrap": B, "simulations": SIMS, "per_row_sha256": manifest.sha256_file(R07 / "per_row_predictions.csv.gz")})


if __name__ == "__main__":
    main()
