"""Design-stage precision for the paired endpoints, from the retained generation outputs only (no detector score).

Counts the EXT legitimate parents with kept outputs at every level L1-L4 (the complete-case set that PE0-PE2 use),
then gives, for a grid of discordance rates, the standard error of a paired delta-FPR, the minimum detectable effect
(two-sided alpha 0.05, power 0.80) and the power of TOST at +/-3 pp when the true delta is 0. Pooling the two
generators repeats each parent, so the SE is shown for design effects 1 (independent) and 2 (fully correlated).
Writes aggregates only.

Usage: python scripts/design_precision.py <generated_qwen.jsonl.gz> <generated_phi.jsonl.gz> <out.md>
"""
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

Z95, Z90, Z80 = 1.959964, 1.644854, 0.841621


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def complete_parents(path: str) -> tuple[set, dict, dict]:
    levels = defaultdict(set)
    for line in gzip.open(path, "rt", encoding="utf-8"):
        r = json.loads(line)
        if r["cell"].startswith("EXT-legit-L"):
            levels[r["parent_id"]].add(r["level"])
    full = {p for p, lv in levels.items() if lv >= {"L1", "L2", "L3", "L4"}}
    per_level = {L: sum(L in lv for lv in levels.values()) for L in ("L1", "L2", "L3", "L4")}
    kept = {L: {p for p, lv in levels.items() if L in lv} for L in ("L3", "L4")}   # deviation 20: available pairs
    return full, per_level, kept


def rows_for(label: str, n_pairs: int, n_clusters: int, margin: float = 0.03) -> list[str]:
    out = []
    for d in (0.01, 0.05, 0.10, 0.20):
        for de in ((1.0, 2.0) if n_pairs > n_clusters else (1.0,)):
            se = math.sqrt(d * de / n_pairs)
            mde = (Z95 + Z80) * se
            tost_power = max(0.0, 2 * phi(margin / se - Z90) - 1)
            out.append(f"| {label} | {n_pairs} | {n_clusters} | {d:.0%} | {de:.0f} | {100 * se:.2f} | {100 * Z90 * se:.2f} | "
                       f"{100 * mde:.2f} | {tost_power:.2f} |")
    return out


def main(q_path: str, p_path: str, out: str) -> None:
    q, q_lv, q_k = complete_parents(q_path)
    p, p_lv, p_k = complete_parents(p_path)
    pooled_clusters = len(q | p)
    av3 = (len(q_k["L3"]) + len(p_k["L3"]), len(q_k["L3"] | p_k["L3"]))
    av4 = (len(q_k["L4"]) + len(p_k["L4"]), len(q_k["L4"] | p_k["L4"]))
    lines = [
        "# Design-stage precision of the paired endpoints (deviation 19, reviewer Q2)",
        "",
        "Computed on 2026-11-29 from the retained generation outputs only. No detector score was used.",
        "Script: `scripts/design_precision.py`. Discordance is the share of parent pairs whose decision differs between the original and the AI version; Study 1 observed at most 1%.",
        "",
        f"- EXT legitimate parents with kept outputs at every level (the PE0–PE2 complete-case set): Qwen2.5-7B {len(q)}, Phi-3.5-mini {len(p)}, both {len(q & p)}, either {pooled_clusters}.",
        f"- Kept outputs per level, Qwen: {q_lv}; Phi: {p_lv}.",
        "- SE of a paired ΔFPR ≈ sqrt(discordance × design effect / pairs). The design effect is 1 for independent pairs and 2 when the two generators' versions of a parent always flip together (pooled analyses repeat each parent).",
        "- MDE: two-sided α = 0.05, power 0.80. TOST power: the probability that the 90% CI lies inside ±3 pp when the true Δ is 0.",
        "",
        "| Analysis | Pairs | Parents (clusters) | Discordance | Design effect | SE (pp) | 90% CI half-width (pp) | MDE (pp) | TOST power at ±3 pp |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        *rows_for("PE1 primary: L3 available pairs, both generators (deviation 20)", *av3),
        *rows_for("PE2 primary: L4 available pairs, both generators", *av4),
        *rows_for("PE1 L3, Qwen2.5-7B only", len(q_k["L3"]), len(q_k["L3"])),
        *rows_for("PE1 L3, Phi-3.5-mini only", len(p_k["L3"]), len(p_k["L3"])),
        *rows_for("Complete case, both generators (sensitivity)", len(q) + len(p), pooled_clusters),
        *rows_for("Complete case, Phi-3.5-mini only (sensitivity)", len(p), len(p)),
        "",
        "**Reading.** At the discordance Study 1 observed (≤ 1%), every analysis has a 90% CI half-width far below 3 pp, so equivalence at ±3 pp is well powered. If discordance were as high as 20%, the single-generator analyses would lose TOST power. That outcome would itself be informative: a fifth of decisions flipping is a large effect of AI rewriting.",
        "",
    ]
    Path(out).write_bytes("\n".join(lines).encode("utf-8"))
    print("\n".join(lines[5:7]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
