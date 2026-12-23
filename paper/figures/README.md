# Figures

Only figures that a reader needs are in the main text (D044). All of them are drawn by code (D045), so every number can be traced
to a committed result file.

| Figure | What | How it is made |
|---|---|---|
| **Fig 1** | Study design, shown with one invented email | Drawn in Figma (2026-12-23): an SVG (`Fig1_study_design.svg`; counts read from `results/` with `phishbench.figures.design_counts`, flag rates from Table 14) was pasted into Figma as editable layers and exported at 4x (3000 px, 400 dpi); the TIFF is LZW. The email text is invented and marked as such in the figure. The Figma file is in the owner's Figma drafts. `make_data_figures.py` skips Fig 1 unless run with `--fig1`, which writes the older code layout (`fig_design`) instead. |
| **Figs 2–3** | Reasons for exclusion; measured change | `python scripts/make_data_figures.py` |
| **Figs 4–7** | False alarms by level, PE1/PE2 (with the format-matched rows), mitigations, cue interventions | Notebook 08, from the committed results |
| **S1–S2 Fig** | Design-stage power; email length by source | `python scripts/make_data_figures.py` |

Notebook 08 draws Figs 1–3 and S1–S2 again in the pinned image with the same code. TIFF: LZW, 300 dpi, at most 7.5 x 8.75 in, Arial 8–9 pt.
`Fig1_study_design.svg` is an editable vector copy for Figma, Inkscape or draw.io; if it is edited by hand, export a PNG that is 2250 px
wide, run `python scripts/to_plos_tiff.py in.png Fig1.tif`, and say so in the legend. Check every TIFF with PLOS's PACE tool before submission.

## AI use in figures (PLOS policy, checked 2026-11-30)

PLOS permits AI assistance in figure preparation if it is disclosed in the figure legend and the authors check the content
(<https://journals.plos.org/plosone/s/ethical-publishing-practice>). The plotting code was written with an AI assistant; each legend and
the Methods section *Use of AI tools* say so. No image was made with a generative image model.
