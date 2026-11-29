"""Convert a figure exported from Figma (PNG) into a PLOS-ready TIFF: RGB, LZW compression, 300 dpi, with the PLOS
size limits checked (width 2.63-7.5 in, height at most 8.75 in; the same limits notebook 08 uses for Figs 2-6).

Figma cannot export TIFF. Export the frame as PNG at 1x when the frame is 2250 px wide (7.5 in at 300 dpi),
then run:  python scripts/to_plos_tiff.py paper/figures/Fig1.png paper/figures/Fig1.tif
Finally check the TIFF with PLOS's PACE tool before submission.
"""
import sys

from PIL import Image

DPI, MIN_W, MAX_W, MAX_H = 300, 2.63, 7.5, 8.75


def main(src: str, dst: str) -> None:
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, (255, 255, 255))   # PLOS: no transparency; flatten on white
        bg.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    w_in, h_in = im.width / DPI, im.height / DPI
    if not (MIN_W - 1e-6 <= w_in <= MAX_W + 1e-6) or h_in > MAX_H + 1e-6:
        sys.exit(f"{src}: {im.width}x{im.height} px = {w_in:.2f}x{h_in:.2f} in at {DPI} dpi is outside PLOS limits "
                 f"(width {MIN_W}-{MAX_W} in, height <= {MAX_H} in). Resize the Figma frame (2250 px wide = 7.5 in).")
    im.save(dst, format="TIFF", compression="tiff_lzw", dpi=(DPI, DPI))
    print(f"wrote {dst}: {im.width}x{im.height} px, {w_in:.2f}x{h_in:.2f} in, RGB, LZW, {DPI} dpi")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
