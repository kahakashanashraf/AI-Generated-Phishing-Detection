"""Figures that need only committed, text-free aggregates (results/01_data and results/03_generation).

`scripts/make_data_figures.py` draws them for the manuscript draft and notebook 08 draws them again in the pinned image,
so both use this one code path. Colours follow the entity (generator or label) and are colour-blind safe; every figure
also carries markers, labels or hatching, so identity never depends on colour alone.
"""

from __future__ import annotations

from math import erf, sqrt
from pathlib import Path

import pandas as pd

GEN_LABEL = {"qwen2.5-7b": "Qwen2.5-7B", "phi-3.5-mini": "Phi-3.5-mini"}
GEN_COLOR = {"qwen2.5-7b": "#0072B2", "phi-3.5-mini": "#D55E00"}
GEN_MARKER = {"qwen2.5-7b": "o", "phi-3.5-mini": "s"}
LABEL_COLOR = {"legitimate": "#0072B2", "phishing": "#D55E00"}
INK, MUTED, GRID = "#222222", "#555555", "#D9D9D9"
LEVELS = ("L1", "L2", "L3", "L4")
LEVEL_NAME = {"L1": "L1 proofread", "L2": "L2 polish", "L3": "L3 rewrite", "L4": "L4 compose"}
REASONS = (("placeholders_changed", "Protected token changed", "#0072B2", ""),
           ("length_ratio", "Length ratio", "#E69F00", "///"),
           ("low_similarity", "Low similarity", "#009E73", "..."),
           ("other", "Other", "#999999", "xxx"))
FULL, COLUMN = 7.5, 5.2          # PLOS: 2.63-7.5 in wide, at most 8.75 in high

# Sizes fixed by deviation 20 (docs/PRECISION_PLAN.md): they depend on the private parent lists, so they are recorded here.
PRIMARY_PARENTS = {"pe1_parents": 932, "pe2_parents": 1000, "complete_pairs": 1216, "complete_parents": 871}


def set_style() -> str:
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    names = {f.name for f in font_manager.fontManager.ttflist}
    font = next((f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in names), "DejaVu Sans")
    plt.rcParams.update({"font.family": font, "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK,
                         "ytick.color": INK, "hatch.linewidth": 0.5})
    return font


def load_generation(results, generators=("qwen2.5-7b", "phi-3.5-mini")) -> tuple[dict, dict]:
    base = Path(results) / "03_generation"
    summ = {g: pd.read_csv(base / g / "generation_summary.csv") for g in generators}
    manip = {g: pd.read_csv(base / g / "manipulation_check.csv") for g in generators}
    return summ, manip


def kept(summ: dict, g: str, cell: str) -> tuple[int, int]:
    d = summ[g]
    r = d[(d["cell"] == f"{cell}-{g}") & d["requested"].notna()].iloc[0]
    return int(r["requested"]), int(r["kept"])


def reason_shares(summ: dict, g: str, cell: str) -> dict:
    """Percent of requested outputs excluded, by reason group."""
    d = summ[g][summ[g]["cell"] == f"{cell}-{g}"]
    requested = float(d["requested"].dropna().iloc[0])
    counts = d.dropna(subset=["reason"]).set_index("reason")["count"].to_dict()
    out = {k: 100 * float(counts.pop(k, 0)) / requested for k, *_ in REASONS if k != "other"}
    out["other"] = 100 * float(sum(counts.values())) / requested
    return out


def fig_flow(results, primary_parents: dict = PRIMARY_PARENTS):
    """Flow of external legitimate emails from the source pool to the paired analyses."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    summ, _ = load_generation(results)
    ex = pd.read_csv(Path(results) / "01_data" / "exclusions.csv")
    ext = ex[ex["stage"] == "EXT-legit-L0"].set_index("reason")["count"].to_dict()
    pool = pd.read_json(Path(results) / "01_data" / "loaded_counts.json", typ="series")["enron_ham"]
    screened = sum(ext.values())
    n_l = {(g, lv): kept(summ, g, f"EXT-legit-{lv}")[1] for g in GEN_LABEL for lv in LEVELS}
    pe1 = sum(n_l[(g, "L3")] for g in GEN_LABEL)
    pe2 = sum(n_l[(g, "L4")] for g in GEN_LABEL)

    fig, ax = plt.subplots(figsize=(FULL, 5.5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def box(x, y, w, h, title, lines, fc="white", ec=MUTED):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.2", fc=fc, ec=ec, lw=0.9))
        step = 3.2
        top = y + h / 2 + step * len(lines) / 2
        ax.text(x + w / 2, top, title, ha="center", va="center", fontsize=8, fontweight="bold")
        for i, t in enumerate(lines):
            ax.text(x + w / 2, top - step * (i + 1), t, ha="center", va="center", fontsize=8)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", lw=0.9, color=MUTED, shrinkA=0, shrinkB=0))

    box(20, 89.5, 50, 9.5, "Enron legitimate email", [f"{pool:,} messages in the compilation"])
    box(20, 72, 50, 11.5, "Screening in seeded random order", [f"{screened:,} messages examined until", "the target of 1,000 was reached"])
    box(77, 68.5, 22, 18.5, f"{screened - ext['kept']:,} excluded",
        [f"{ext.get('too_short', 0)} too short", f"{ext.get('too_long', 0)} too long", f"{ext.get('not_english', 0)} not English",
         f"{ext.get('near_duplicate_within_cell', 0)} near-duplicates"], fc="#F5F5F5")
    box(20, 57, 50, 9, "Parents", ["1,000 human originals (EXT-legit-L0)"])
    arrow(45, 89.2, 45, 84.0)
    arrow(45, 71.7, 45, 66.5)
    arrow(70.4, 77.8, 76.6, 77.8)
    for j, (g, name) in enumerate(GEN_LABEL.items()):
        x = 2 + 50 * j
        box(x, 29, 46, 21, f"{name}: outputs that passed every filter",
            [f"{LEVEL_NAME[lv]}: {n_l[(g, lv)]:,} of 1,000" for lv in LEVELS],
            fc="#EAF3F9" if j == 0 else "#FBEDE4", ec=GEN_COLOR[g])
        arrow(45, 56.7, x + 23, 50.6)
    for x in (25, 75):                # each analysis pools the outputs of both generators
        for x0 in (25, 75):
            arrow(x0, 28.7, x, 21.9)
    box(2, 7.5, 46, 14, "PE1: rewriting (L3 against L0)",
        [f"{pe1:,} pairs from {primary_parents['pe1_parents']:,} parents",
         f"(complete case: {primary_parents['complete_pairs']:,} pairs, {primary_parents['complete_parents']:,} parents)"])
    box(52, 7.5, 46, 14, "PE2: composition (L4 against L0)", [f"{pe2:,} pairs from {primary_parents['pe2_parents']:,} parents"])
    ax.text(50, 3.0, "PE0 (dose-response) uses L0 and every kept output of every parent.", ha="center", va="center", fontsize=8, color=MUTED)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.995, bottom=0.005)
    return fig


CELL_GROUPS = (
    ("Training and validation", (("train_r1", "R1 training"), ("val_r1", "R1 validation"), ("train_r2_extra", "R2 added training"))),
    ("In-source test", (("IN-legit-L0", "IN legitimate"), ("IN-phish-H", "IN phishing"))),
    ("External human test", (("EXT-legit-L0", "EXT legitimate (Enron)"), ("EXT2-legit-L0", "EXT2 legitimate (Clinton)"),
                             ("EXT-phish-H", "EXT phishing (Nazario 2022)"), ("MODERN-phish", "Modern phishing (2023–2025)"))),
    ("AI-written test corpora", (("LLMGen-legit", "LLMGen legitimate"), ("LLMGen-phish", "LLMGen phishing"),
                                 ("Greco24-legit", "Greco24 legitimate"), ("Greco24-phish", "Greco24 phishing"))),
)


def fig_lengths(results):
    """Email length (words, median and 10th-90th percentile) of the training and test cells, log scale."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    cc = pd.read_csv(Path(results) / "01_data" / "cell_counts.csv").set_index("cell")
    rows, y, ticks, names, heads = [], 0.0, [], [], []
    for title, cells in CELL_GROUPS:
        heads.append((y, title))
        y += 0.95
        for cell, name in cells:
            rows.append((y, cell))
            ticks.append(y)
            names.append(name)
            y += 1.0
        y += 0.3
    fig, ax = plt.subplots(figsize=(FULL, 4.7))
    for yy, cell in rows:
        r = cc.loc[cell]
        kind = "mixed" if r["n_legit"] and r["n_phish"] else ("legitimate" if r["n_legit"] else "phishing")
        c = {"mixed": MUTED, **LABEL_COLOR}[kind]
        m = {"mixed": "D", "legitimate": "o", "phishing": "^"}[kind]
        ax.plot([r["p10_words"], r["p90_words"]], [yy, yy], color=c, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(r["median_words"], yy, m, color=c, ms=7, mec="white", mew=1.0, zorder=3)
        ax.text(1.06, yy, f"{int(r['median_words'])}", va="center", ha="right", fontsize=8, transform=ax.get_yaxis_transform())
        ax.text(1.15, yy, f"{int(r['n']):,}", va="center", ha="right", fontsize=8, transform=ax.get_yaxis_transform())
    for yy, t in heads:
        ax.text(0.004, yy, t, fontsize=8, fontweight="bold", va="center", ha="left", transform=ax.get_yaxis_transform())
    ax.text(1.06, -1.0, "Median", fontsize=8, color=MUTED, ha="right", transform=ax.get_yaxis_transform())
    ax.text(1.15, -1.0, "n", fontsize=8, color=MUTED, ha="right", transform=ax.get_yaxis_transform())
    ax.set_xscale("log")
    ax.set_xlim(18, 1000)
    ax.set_xticks([20, 50, 100, 200, 500])
    ax.set_xticklabels(["20", "50", "100", "200", "500"])
    ax.minorticks_off()
    ax.set_ylim(y - 0.2, -1.4)
    ax.set_yticks(ticks)
    ax.set_yticklabels(names)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Words in the email body (log scale)")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=LABEL_COLOR["legitimate"], label="legitimate"),
                        Line2D([], [], marker="^", ls="", color=LABEL_COLOR["phishing"], label="phishing"),
                        Line2D([], [], marker="D", ls="", color=MUTED, label="both classes")],
               loc="lower center", ncol=3, frameon=False, handletextpad=0.2)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    return fig


def fig_attrition(results):
    """Share of outputs excluded, by first failing filter, for each test cell and generator."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    summ, _ = load_generation(results)
    cells = [f"EXT-legit-{lv}" for lv in LEVELS] + ["EXT-phish-L3"] + [f"IN-legit-{lv}" for lv in LEVELS] + ["IN-phish-L3"]
    names = [c.replace("-legit-", " legitimate ").replace("-phish-", " phishing ") for c in cells]
    fig, axes = plt.subplots(1, 2, figsize=(FULL, 3.8), sharey=True, sharex=True)
    for ax, (g, name) in zip(axes, GEN_LABEL.items()):
        for i, cell in enumerate(cells):
            left = 0.0
            sh = reason_shares(summ, g, cell)
            for key, _, color, hatch in REASONS:
                if sh[key] > 0:
                    ax.barh(i, sh[key], left=left, height=0.62, color=color, hatch=hatch, edgecolor="white", lw=0.8)
                    left += sh[key]
            ax.text(left + 1.2, i, f"{left:.1f}", va="center", fontsize=8)
        ax.axhline(4.5, color=GRID, lw=0.8)
        ax.set_title(name)
        ax.set_xlabel("Outputs excluded (% of requested)")
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(cells)))
    axes[0].set_yticklabels(names)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0, 80)
    fig.legend(handles=[Patch(fc=c, ec="white", hatch=h, label=t) for _, t, c, h in REASONS], loc="lower center", ncol=4, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig


def fig_measured_change(results):
    """Similarity of each kept external legitimate output to its parent: median and 10th-90th percentile."""
    import matplotlib.pyplot as plt
    _, manip = load_generation(results)
    panels = (("cosine", "Cosine similarity"), ("jaccard", "Jaccard (5-word shingles)"), ("word_ratio", "Word-count ratio (log scale)"))
    fig, axes = plt.subplots(1, 3, figsize=(FULL, 2.9))
    for ax, (m, title) in zip(axes, panels):
        for k, (g, name) in enumerate(GEN_LABEL.items()):
            d = manip[g].set_index("cell")
            for i, lv in enumerate(LEVELS):
                r = d.loc[f"EXT-legit-{lv}-{g}"]
                x = i + (k - 0.5) * 0.28
                ax.plot([x, x], [r[f"{m}_p10"], r[f"{m}_p90"]], color=GEN_COLOR[g], lw=2, solid_capstyle="round", zorder=2)
                ax.plot(x, r[f"{m}_median"], GEN_MARKER[g], color=GEN_COLOR[g], ms=6, mec="white", mew=0.9, zorder=3,
                        label=name if i == 0 else None)
        ax.set_xticks(range(4))
        ax.set_xticklabels(LEVELS)
        ax.set_title(title)
        ax.grid(axis="y", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylim(0, 1.04)
    axes[1].set_ylim(-0.01, 0.4)
    axes[2].set_yscale("log")
    axes[2].set_yticks([0.2, 0.5, 1, 2, 5])
    axes[2].set_yticklabels(["0.2", "0.5", "1", "2", "5"])
    axes[2].minorticks_off()
    axes[2].axhline(1, color=MUTED, lw=0.8, ls="--", zorder=1)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, handletextpad=0.2)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    return fig


def tost_power(pairs: int, discordance: float, design_effect: float, margin: float = 0.03) -> float:
    """P(90% CI inside +/-margin | true difference 0), normal approximation, as in scripts/design_precision.py."""
    z = margin / sqrt(discordance * design_effect / pairs) - 1.6448536269514722
    return max(0.0, erf(z / sqrt(2)))


POWER_SERIES = (("PE2, both generators", 1988, 2, "#009E73", "s", "-"), ("PE1, both generators", 1452, 2, "#0072B2", "o", "-"),
                ("PE1, Phi-3.5-mini only", 586, 1, "#D55E00", "^", "--"))


def fig_precision():
    """Design-stage probability that equivalence within +/-3 points is shown when the true difference is zero (S1 Fig)."""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(COLUMN, 3.1))
    grid = (1, 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20)
    for name, n, de, c, m, ls in POWER_SERIES:
        ax.plot(grid, [tost_power(n, d / 100, de) for d in grid], marker=m, ms=6, mec="white", mew=0.8, color=c, lw=2, ls=ls, label=name)
    ax.set_xlabel("Discordant pairs (%)")
    ax.set_ylabel("Probability of showing equivalence")
    ax.set_ylim(-0.02, 1.04)
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower left", fontsize=8)
    fig.tight_layout()
    return fig


def draw_all(results) -> dict:
    """Return {file name: figure} for every data figure that needs no detector score."""
    return {"Fig2_email_flow": fig_flow(results), "Fig3_email_length": fig_lengths(results),
            "Fig4_exclusion_reasons": fig_attrition(results), "Fig5_measured_change": fig_measured_change(results),
            "S1_Fig_design_precision": fig_precision()}
