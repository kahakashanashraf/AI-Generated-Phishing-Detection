# Figures

| Figure | What | How it is made | Who |
|---|---|---|---|
| **Fig 1** | Study design | Drawn by hand. Start from `Fig1_study_design_draft.svg` in Figma, polish, export, convert with `scripts/to_plos_tiff.py` | Team (Figma) |
| **Figs 2–5** | Flow of emails, email length, reasons for exclusion, measured change | `python scripts/make_data_figures.py` (code in `phishbench/figures.py`); notebook 08 draws them again in the pinned image | Code only |
| **Figs 6–9** | Dose–response, PE1/PE2 forest plot, mitigations, cue interventions | **Notebook 08**, from the committed results, as TIFF (LZW, 300 dpi) within the PLOS limits | Code only; never redrawn by hand, so every number stays reproducible |
| **S1 Fig** | Design-stage power | `python scripts/make_data_figures.py` | Code only |

## Fig 1 in Figma

1. In Figma, choose File → Import and select `Fig1_study_design_draft.svg`. The boxes, text and arrows arrive as editable layers.
2. Keep the frame **2250 px wide** (7.5 in at 300 dpi). Height may grow up to 2625 px (8.75 in).
3. **Text:** Arial, at least 34 px (8 pt at the printed size) and at most about 50 px (12 pt). PLOS allows Arial, Times or Symbol only.
4. **Content:** every number in the draft comes from `results/01_data/cell_counts.csv` and the pre-registration. Change wording and layout freely, but keep the facts.
5. Export the frame as **PNG at 1x**, then run:
   `python scripts/to_plos_tiff.py paper/figures/Fig1.png paper/figures/Fig1.tif`
6. Before submission, check `Fig1.tif` with PLOS's PACE tool.

**Caption draft** (goes in `main.tex` after the paragraph that first cites Fig 1):
> **Study design.** Legitimate emails from in-source and external corpora are transformed at graded levels of AI assistance (L1–L4) by two test-only generators and scored by six pre-specified detectors under two training regimes. Scores are sealed until a single evaluation computes the pre-registered endpoints PE0–PE3. Dashed boxes are exploratory.
