"""Draw Fig 1 and the figures that need no detector score (phishbench/figures.py) into paper/figures/.

Usage: python scripts/make_data_figures.py
TIFF (LZW, 300 dpi, white background) for PLOS plus a PNG preview. Notebook 08 draws the same figures in the pinned image.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from phishbench import figures  # noqa: E402

out = REPO / "paper" / "figures"
print("font:", figures.set_style())
for name, fig in figures.draw_all(REPO / "results").items():
    if name.startswith("Fig1_") and "--fig1" not in sys.argv:   # Fig 1 is the Figma export (paper/figures/README.md)
        continue
    w, h = fig.get_size_inches()
    assert 2.63 <= w <= 7.5 + 1e-6 and h <= 8.75 + 1e-6, (name, w, h)
    fig.savefig(out / f"{name}.png", dpi=150, facecolor="white")
    figures.save_tiff(fig, out / f"{name}.tif")
    if name.startswith("Fig1_"):   # also an editable vector copy (text stays text)
        matplotlib.rcParams["svg.fonttype"], matplotlib.rcParams["svg.hashsalt"] = "none", "phishbench"
        fig.savefig(out / f"{name}.svg", facecolor="white", metadata={"Date": None})
    print(f"{name}: {w:.2f} x {h:.2f} in, {(out / f'{name}.tif').stat().st_size / 1e3:.0f} kB")
