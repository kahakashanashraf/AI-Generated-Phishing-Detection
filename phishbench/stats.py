"""Thresholds, intervals and paired tests used by every Study 2 endpoint (pre-registration §4, §6)."""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np


def threshold_at_fpr(y, scores, target: float = 0.05) -> float:
    """Smallest threshold whose validation FPR is <= target (higher score means phishing).

    This is identical to the N05 rule, so Study 1 and Study 2 thresholds are comparable.
    """
    y = np.asarray(y)
    s = np.asarray(scores, dtype=float)
    neg = s[y == 0]
    if len(neg) < 20:
        raise ValueError("Insufficient validation legitimate controls")
    candidates = np.unique(np.r_[np.nextafter(s.max(), np.inf), s])
    for t in candidates:
        if float(np.mean(neg >= t)) <= target:
            return float(t)
    return float(s.max() + 1.0)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar_exact(n01: int, n10: int) -> float:
    """Two-sided exact McNemar p-value: a binomial test on the discordant pairs."""
    n = n01 + n10
    if n == 0:
        return 1.0
    k = min(n01, n10)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def mcnemar_clustered(clusters, a, b) -> dict:
    """Parent-clustered McNemar test: the statistic of Obuchowski (1998, Stat Med 17:1495-1507) without (K - 1)/K.

    Deviation 19: when pairs pooled over generators share a parent, they are not independent, so the exact McNemar
    test is anti-conservative. With b_k (a=0, b=1) and c_k (a=1, b=0) counted per cluster k:
    X2 = (sum b_k - sum c_k)^2 / sum (b_k - c_k)^2 ~ chi2(1). With one pair per cluster it equals the uncorrected
    McNemar statistic.

    Correction (deviation 31): deviation 19 and earlier versions of this comment named the test of Durkalski et al. (2003,
    Stat Med 22:2417-2428), which divides b_k - c_k by the number of pairs of the cluster first. The computation was
    never changed. scripts/paired_test_checks.py compares the two and simulates the type I error.
    """
    from scipy.stats import chi2
    clusters = np.asarray(clusters)
    a = np.asarray(a, dtype=int)
    b = np.asarray(b, dtype=int)
    up, down = defaultdict(int), defaultdict(int)
    for c, x, y in zip(clusters, a, b):
        up[c] += int(x == 0 and y == 1)
        down[c] += int(x == 1 and y == 0)
    keys = set(up) | set(down)
    num = (sum(up.values()) - sum(down.values())) ** 2
    den = sum((up[k] - down[k]) ** 2 for k in keys)
    stat = num / den if den > 0 else 0.0
    return {"stat": float(stat), "p": float(chi2.sf(stat, 1)) if den > 0 else 1.0, "n01": int(sum(up.values())),
            "n10": int(sum(down.values())), "clusters": len(set(clusters.tolist()))}


def calibration_slope_intercept(y, p) -> dict:
    """Calibration slope (logistic regression of y on logit p) and calibration-in-the-large (intercept with logit p as
    an offset). Ideal values: slope 1, intercept 0. Deviation 19, secondary."""
    import statsmodels.api as sm
    y = np.asarray(y, dtype=float)
    lp = np.log(np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6) / (1 - np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)))
    out = {"n": int(len(y)), "events": int(y.sum())}
    if len(y) < 10 or y.min() == y.max():
        return {**out, "status": "not_estimable_one_class"}
    try:
        slope = sm.GLM(y, sm.add_constant(lp), family=sm.families.Binomial()).fit()
        citl = sm.GLM(y, np.ones((len(y), 1)), family=sm.families.Binomial(), offset=lp).fit()
        return {**out, "status": "ok", "slope": float(slope.params[1]), "slope_se": float(slope.bse[1]),
                "intercept_in_the_large": float(citl.params[0]), "intercept_se": float(citl.bse[0])}
    except Exception as e:  # report, never hide
        return {**out, "status": f"fit_failed: {type(e).__name__}"}


def paired_discordance(a, b) -> tuple[int, int]:
    """For paired binary decisions a (reference) and b (comparison): (n_a0_b1, n_a1_b0)."""
    a = np.asarray(a, dtype=int)
    b = np.asarray(b, dtype=int)
    return int(np.sum((a == 0) & (b == 1))), int(np.sum((a == 1) & (b == 0)))


def cluster_bootstrap_delta(clusters, ref, cmp, iterations: int = 10_000, seed: int = 2026,
                            levels=(0.90, 0.95), return_draws: bool = False) -> dict:
    """Cluster (parent) bootstrap of mean(cmp) - mean(ref).

    clusters: cluster id per paired row. ref/cmp: 0/1 outcomes per row (for example
    false-positive indicators). Rows that share a cluster are resampled together.
    """
    clusters = np.asarray(clusters)
    ref = np.asarray(ref, dtype=float)
    cmp = np.asarray(cmp, dtype=float)
    idx_by = defaultdict(list)
    for i, c in enumerate(clusters):
        idx_by[c].append(i)
    keys = sorted(idx_by, key=str)
    sums = np.array([[ref[idx_by[k]].sum(), cmp[idx_by[k]].sum(), len(idx_by[k])] for k in keys])
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(keys), size=(iterations, len(keys)))
    tot = sums[draws].sum(axis=1)
    deltas = tot[:, 1] / tot[:, 2] - tot[:, 0] / tot[:, 2]
    point = float(cmp.mean() - ref.mean())
    out = {"delta": point, "iterations": iterations, "clusters": len(keys)}
    for lv in levels:
        lo, hi = np.quantile(deltas, [(1 - lv) / 2, 1 - (1 - lv) / 2])
        out[f"ci{int(lv * 100)}"] = (float(lo), float(hi))
    out["one_sided_95_lower"] = float(np.quantile(deltas, 0.05))
    out["one_sided_95_upper"] = float(np.quantile(deltas, 0.95))
    if return_draws:
        out["draws"] = deltas
    return out


def tost_equivalent(boot: dict, margin: float = 0.03) -> bool:
    """TOST at alpha = 0.05: equivalence holds if the 90% CI lies inside (-margin, +margin)."""
    lo, hi = boot["ci90"]
    return (lo > -margin) and (hi < margin)


def holm(pvalues: dict) -> dict:
    """Holm-Bonferroni adjusted p-values (monotone), keyed like the input."""
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m = len(items)
    adj, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        adj[k] = running
    return adj


def bootstrap_tost_p(draws, margin: float) -> float:
    """Bootstrap TOST p-value: the larger of P(delta >= +margin) and P(delta <= -margin), floored at 1/(B+1)."""
    d = np.asarray(draws)
    p = max(float(np.mean(d >= margin)), float(np.mean(d <= -margin)))
    return max(p, 1.0 / (len(d) + 1))


def alert_budget_threshold(pool_scores, budget: float) -> float:
    """M6 (label-free): the threshold that flags the top `budget` fraction of an unlabeled pool."""
    return float(np.quantile(np.asarray(pool_scores, dtype=float), 1.0 - budget, method="higher"))


def gee_trend(decisions, level_score, generator, groups) -> dict:
    """PE0: GEE logistic decision ~ level + generator, exchangeable correlation clustered by parent.

    Returns the trend coefficient, its robust SE and a two-sided Wald p-value. 'status' explains any non-estimable fit.
    """
    import pandas as pd
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    df = pd.DataFrame({"y": np.asarray(decisions, dtype=float), "level": np.asarray(level_score, dtype=float),
                       "gen": np.asarray(generator).astype(str), "g": np.asarray(groups).astype(str)})
    out = {"n_rows": int(len(df)), "n_clusters": int(df["g"].nunique()), "events": int(df["y"].sum())}
    if df["y"].nunique() < 2:
        return {**out, "status": "not_estimable_constant_outcome", "coef": None, "se": None, "p": None}
    formula = "y ~ level + C(gen)" if df["gen"].nunique() > 1 else "y ~ level"
    try:
        res = smf.gee(formula, "g", df, family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
        return {**out, "status": "ok", "coef": float(res.params["level"]), "se": float(res.bse["level"]),
                "p": float(res.pvalues["level"]), "odds_ratio_per_level": float(np.exp(res.params["level"]))}
    except Exception as e:  # report, never hide
        return {**out, "status": f"fit_failed: {type(e).__name__}: {e}"[:200], "coef": None, "se": None, "p": None}


def gee_categorical(decisions, level, generator, groups, reference: str = "L0") -> dict:
    """Deviation 19 (secondary to PE0): GEE logistic decision ~ C(level, reference L0) + generator, exchangeable
    correlation clustered by parent. Returns the joint Wald test of all level terms and, per level, the odds ratio
    against L0 with a robust 95% CI. Makes no ordinal assumption about the levels."""
    import pandas as pd
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    df = pd.DataFrame({"y": np.asarray(decisions, dtype=float), "lv": np.asarray(level).astype(str),
                       "gen": np.asarray(generator).astype(str), "g": np.asarray(groups).astype(str)})
    out = {"n_rows": int(len(df)), "n_clusters": int(df["g"].nunique()), "events": int(df["y"].sum())}
    if df["y"].nunique() < 2 or df["lv"].nunique() < 2:
        return {**out, "status": "not_estimable_constant_outcome_or_level"}
    lvf = f"C(lv, Treatment('{reference}'))"
    formula = f"y ~ {lvf} + C(gen)" if df["gen"].nunique() > 1 else f"y ~ {lvf}"
    try:
        res = smf.gee(formula, "g", df, family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
        terms = [t for t in res.params.index if t.startswith(lvf)]
        R = np.zeros((len(terms), len(res.params)))
        for i, t in enumerate(terms):
            R[i, list(res.params.index).index(t)] = 1.0
        wald = res.wald_test(R, scalar=True)
        per = {}
        for t in terms:
            name = t.split("[T.")[1].rstrip("]")
            c, s = float(res.params[t]), float(res.bse[t])
            per[name] = {"odds_ratio": float(np.exp(c)), "ci95": (float(np.exp(c - 1.96 * s)), float(np.exp(c + 1.96 * s))),
                         "p": float(res.pvalues[t])}
        return {**out, "status": "ok", "joint_wald_p": float(wald.pvalue), "joint_df": len(terms), "per_level": per}
    except Exception as e:  # report, never hide
        return {**out, "status": f"fit_failed: {type(e).__name__}: {e}"[:200]}
