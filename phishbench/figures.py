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
REASONS = (("placeholders_changed", "Protected token changed", "#0072B2", ""),
           ("length_ratio", "Length ratio", "#E69F00", "///"),
           ("low_similarity", "Low similarity", "#009E73", "..."),
           ("other", "Other", "#999999", "xxx"))
FULL, COLUMN = 7.5, 5.2          # PLOS: 2.63-7.5 in wide, at most 8.75 in high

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


def save_tiff(fig, path, dpi: int = 300) -> None:
    """PLOS-ready TIFF: RGB without an alpha channel, LZW compression, white background."""
    import io
    from PIL import Image
    buf = io.BytesIO()
    fig.savefig(buf, dpi=dpi, format="png", facecolor="white")
    buf.seek(0)
    im = Image.open(buf).convert("RGBA")
    flat = Image.new("RGB", im.size, (255, 255, 255))
    flat.paste(im, mask=im.split()[-1])
    flat.save(path, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))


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


# Parents behind the paired endpoints (deviation 20, docs/PRECISION_PLAN.md): they depend on the private parent lists.
PE_PARENTS = {"PE1": 932, "PE2": 1000}


def design_counts(results) -> dict:
    """Every number shown in Fig 1, read from the committed text-free results."""
    import json
    res = Path(results)
    cc = pd.read_csv(res / "01_data" / "cell_counts.csv").set_index("cell")["n"]
    summ, _ = load_generation(res)
    ss = pd.read_csv(res / "04_human_validation" / "kit" / "sample_summary.csv").groupby("task")["drawn"].sum()
    out = {c: int(cc[c]) for c in ("IN-legit-L0", "IN-phish-H", "EXT-legit-L0", "EXT2-legit-L0", "EXT-phish-H", "MODERN-phish",
                                   "LLMGen-legit", "LLMGen-phish", "Greco24-legit", "Greco24-phish")}
    out["EXT3"] = int(json.loads((res / "01b_ext3" / "cell_counts.json").read_text(encoding="utf-8"))["n"])
    out["PE1_pairs"] = sum(kept(summ, g, "EXT-legit-L3")[1] for g in GEN_LABEL)
    out["PE2_pairs"] = sum(kept(summ, g, "EXT-legit-L4")[1] for g in GEN_LABEL)
    out["RW"], out["DN"] = int(ss["RW"]), int(ss["DN"])
    return out


def fig_design(results):
    """Fig 1: study design in four stages."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch
    n = design_counts(results)
    k = {c: f"{v:,}" for c, v in n.items()}
    W, H = 750, 700                                   # drawing units: 100 per inch
    navy, edge = "#1F3A5F", "#6B7280"
    white, grey, blue, orange, green = "#FFFFFF", "#F3F4F6", "#E3EEF7", "#FBE9DC", "#E4F3EA"
    fig = plt.figure(figsize=(W / 100, H / 100))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")

    def box(x, y, w, h, title, lines=(), fill=white, dashed=False, lw=0.8):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=5", fc=fill, ec=edge, lw=lw,
                                    ls=(0, (4, 2.5)) if dashed else "-", zorder=2))
        rows = ([title] if title else []) + list(lines)
        for i, t in enumerate(rows):
            ax.text(x + w / 2, y + h / 2 + (i - (len(rows) - 1) / 2) * 14.5, t, ha="center", va="center", fontsize=8,
                    fontweight="bold" if title and i == 0 else "normal", zorder=4)

    def stage(i, y, h, title):
        ax.add_patch(FancyBboxPatch((8, y), W - 16, h, boxstyle="round,pad=0,rounding_size=7", fc="#FAFBFC", ec="#C9D1DA", lw=0.8, zorder=0))
        ax.add_patch(Circle((27, y + 17), 10, fc=navy, ec="none", zorder=3))
        ax.text(27, y + 17.5, str(i), color="white", fontsize=8.5, fontweight="bold", ha="center", va="center", zorder=4)
        ax.text(43, y + 17.5, title, color=navy, fontsize=9, fontweight="bold", va="center", zorder=4)

    def arrow(x1, y1, x2, y2, lw=1.0):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.4", color=edge, lw=lw, shrinkA=0, shrinkB=0), zorder=3)

    # 1 sources
    stage(1, 8, 104, "Email sources, with emails linked to training data removed")
    x, w, g = 20, 134, 10
    for title, lines, dashed in (("In-source", (f"legitimate {k['IN-legit-L0']}", f"phishing {k['IN-phish-H']}"), False),
                                 ("External legitimate", (f"Enron {k['EXT-legit-L0']} (primary)", f"Clinton {k['EXT2-legit-L0']}"), False),
                                 ("Human phishing", (f"Nazario 2022: {k['EXT-phish-H']}", f"2023–2025: {k['MODERN-phish']}"), False),
                                 ("AI-written corpora", (f"LLMGen {k['LLMGen-legit']} / {k['LLMGen-phish']}", f"Greco24 {k['Greco24-legit']} / {k['Greco24-phish']}"), False),
                                 ("Newer legitimate", (f"Apache lists {k['EXT3']}", "(2019–2022)"), True)):
        box(x, 42, w, 60, title, lines, white, dashed)
        x += w + g
    arrow(W / 2, 112, W / 2, 130)
    # 2 graded assistance
    stage(2, 130, 178, "Graded AI assistance: every version is made from, and paired with, the same original")
    box(20, 168, 108, 58, "L0", ("human original",), green)
    box(152, 162, 448, 70, "", (), white)
    for i, (lv, what, fill) in enumerate((("L1", "proofread", blue), ("L2", "polish", blue), ("L3", "rewrite", blue), ("L4", "compose", orange))):
        box(160 + i * 109.5, 168, 103, 58, lv, (what,), fill)
    arrow(128, 197, 152, 197)
    box(612, 162, 118, 70, "Two generators", ("Qwen2.5-7B", "Phi-3.5-mini"), grey)
    arrow(612, 197, 600, 197)
    box(20, 246, 350, 50, "Fixed quality filters", ("protected links, length, similarity, language",), white)
    box(380, 246, 350, 50, "Human validation by two blinded raters", (f"{k['RW']} rewrites and {k['DN']} composed emails",), white)
    arrow(W / 2, 308, W / 2, 326)
    # 3 detectors
    stage(3, 326, 122, "Detectors and mitigations, with thresholds from validation data only")
    for i, (t, ls) in enumerate((("Six detectors", ("TF-IDF: D1, D2*, D3", "transformers: D4, D5*", "LLM judge: D6")),
                                 ("Two training regimes", ("R1: in-source corpus", "R2: pooled sources", "(Enron never in training)")),
                                 ("Six mitigations (M1–M6)", ("augmentation, consistency, pooling,", "normalisation, balanced exposure,", "alert budget")))):
        box(20 + i * 240, 360, 230, 78, t, ls, white)
    arrow(W / 2, 448, W / 2, 466)
    # 4 evaluation
    stage(4, 466, 198, "One confirmatory evaluation of sealed scores")
    box(20, 500, 710, 28, "", ("Score files are hashed (SHA-256) when written and opened once, after the analysis code was fixed",), grey)
    for i, (t, ls, fill) in enumerate((("PE0: trend", ("average change from L0 to L4",), green),
                                       ("PE1: rewriting", ("L3 against L0, ±3 points", f"{k['PE1_pairs']} pairs, {PE_PARENTS['PE1']:,} parents"), blue),
                                       ("PE2: composition", ("L4 against L0", f"{k['PE2_pairs']} pairs, {PE_PARENTS['PE2']:,} parents"), orange),
                                       ("PE3: mitigations", ("fewer false alarms,", "recall kept within 2 points"), white))):
        cx = 20 + i * 180
        box(cx, 546, 170, 62, t, ls, fill)
        arrow(cx + 85, 528, cx + 85, 546)
    box(20, 618, 350, 38, "Format-matched analysis", ("PE0–PE2 repeated with equal casing and spacing",), white)
    box(380, 618, 350, 38, "Exploratory", ("newer email, larger generator, measured change",), white, True)
    ax.text(12, 682, "* Primary detectors. Dashed outlines: exploratory. Phishing is transformed at L3 only. L4 uses only the subject line of the original.",
            fontsize=8, color=MUTED, va="center")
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
    return {"Fig1_study_design": fig_design(results), "Fig2_exclusion_reasons": fig_attrition(results), "Fig3_measured_change": fig_measured_change(results),
            "S1_Fig_design_precision": fig_precision(), "S2_Fig_email_length": fig_lengths(results)}
