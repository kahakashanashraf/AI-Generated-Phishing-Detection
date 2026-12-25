# Figures

Only figures that a reader needs are in the main text (D044). Figs 2–6 and S1–S3 are drawn by code (D045), so every number can be
traced to a committed result file. Fig 1 is a diagram drawn in Figma (D091); its numbers also come from committed result files.

| Figure | What | How it is made |
|---|---|---|
| **Fig 1** | Study design, shown with one invented email | Drawn in Figma (D091, D092): `Fig1_study_design.svg` is laid out at print size (540 pt = 7.5 in, all text 8–9 pt Arial, converted to outlines because Figma has no Arial), with the flag rates of Table 10 of the manuscript; it was pasted into Figma, exported at 5x and resized to 2250 px at 300 dpi; the TIFF is LZW. The email text is invented and marked as such in the figure. The Figma file is in the owner's Figma drafts. `make_data_figures.py` skips Fig 1 unless run with `--fig1`, which writes the older code layout (`fig_design`) instead. |
| **Figs 2–3** | Reasons for exclusion; measured change | Submitted: the notebook 08 files in `results/08_paper/figures/` (on Overleaf as `Fig2.tif`, `Fig3.tif`). The copies here come from `python scripts/make_data_figures.py` |
| **Figs 4–6** | False alarms by level, PE1/PE2 (with the format-matched rows), mitigations | Notebook 08, from the committed results |
| **S1–S2 Fig** | Design-stage power; email length by source | Submitted: the notebook 08 files in `results/08_paper/figures/` (on Overleaf as `S1_Fig.tif`, `S2_Fig.tif`). The copies here come from `python scripts/make_data_figures.py` |
| **S3 Fig** | Cue interventions (Fig 7 until D094) | Notebook 08 writes it as `Fig7_cue_interventions`; `S3_Fig_cue_interventions.{png,tif}` here is that file, renamed |

Notebook 08 draws Figs 2–3 and S1–S2 again in the pinned image with the same code (its Fig 1 is the older code layout, not the
Figma figure). The submitted files of Figs 2–3 and S1–S2 Fig are these notebook 08 renderings, made in the audited image. The local
copies here show the same values, bars and lines; only the rendering of the letters differs, so the pixels are not identical (checked
2026-12-24, D106). TIFF: LZW, 300 dpi, at most 7.5 x 8.75 in, Arial 8–9 pt.
`Fig1_study_design.svg` is the source pasted into Figma; if Fig 1 is changed, change it in Figma, export again, run
`python scripts/to_plos_tiff.py in.png Fig1.tif`, and say so in the legend. Check every TIFF with PLOS's PACE tool before submission.

## AI use in figures (PLOS policy, checked 2026-11-30)

PLOS permits AI assistance in figure preparation if it is disclosed in the figure legend and the authors check the content
(<https://journals.plos.org/plosone/s/ethical-publishing-practice>). The plotting code was written with an AI assistant, and Fig 1 was drafted with one; the authors chose its design. Each legend says so. No image was made with a generative image model.
