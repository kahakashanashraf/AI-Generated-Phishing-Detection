# Figures

Only figures that a reader needs are in the main text (D044).

| Figure | What | How it is made |
|---|---|---|
| **Fig 1** | Study design | Drawn by the team in a browser (draw.io) from `Fig1_study_design.drawio`, then converted with `scripts/to_plos_tiff.py` |
| **Figs 2–3** | Reasons for exclusion; measured change | `python scripts/make_data_figures.py` (code in `phishbench/figures.py`); notebook 08 draws them again in the pinned image |
| **Figs 4–7** | Dose–response, PE1/PE2 (with the format-matched rows), mitigations, cue interventions | Notebook 08, from the committed results |
| **S1–S2 Fig** | Design-stage power; email length by source | `python scripts/make_data_figures.py` |

Plots come from code only and are never redrawn by hand, so every number stays reproducible.

## Fig 1 in the browser (draw.io, no account needed)

1. Open the diagram: <https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkahakashanashraf%2FAI-Generated-Phishing-Detection%2Fmain%2Fpaper%2Ffigures%2FFig1_study_design.drawio>
   If the link does not load it: open <https://app.diagrams.net>, choose *Open Existing Diagram*, and select the file from this folder.
2. Rearrange, reword and restyle it as you like. Keep the numbers (they come from `results/01_data/cell_counts.csv` and the pre-registration) and keep the page 750 px wide.
3. Text: Arial, at least 12 px in draw.io (8.6 pt in print). PLOS allows Arial, Times or Symbol, 8–12 pt.
4. *File → Export as → PNG*: zoom **300%**, border 0, white background (not transparent). This gives 2250 px = 7.5 in at 300 dpi.
5. Save it as `paper/figures/Fig1.png` and run `python scripts/to_plos_tiff.py paper/figures/Fig1.png paper/figures/Fig1.tif`.
6. Check `Fig1.tif` with PLOS's PACE tool before submission.

## AI use in figures (PLOS policy, checked 2026-11-30)

PLOS permits AI assistance in figure preparation if it is disclosed in the figure legend and the authors check the content
(<https://journals.plos.org/plosone/s/ethical-publishing-practice>). The draft of Fig 1 and the plotting code were written
with an AI assistant; the legend of Fig 1 and the Methods section *Use of AI tools* say so. No image was made with a
generative image model.
