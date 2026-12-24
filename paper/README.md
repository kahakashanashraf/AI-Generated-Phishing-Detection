# Paper

The PLOS ONE submission **"AI-assisted writing and false phishing alarms: A pre-registered paired evaluation"**.

| File | What it is |
|---|---|
| `plos/main.tex` | The manuscript, in the PLOS LaTeX template v3.8 (April 2026) with `plos/plos2025.bst` |
| `references.bib` | The bibliography (`main.tex` reads it as `../references`; on Overleaf it sits next to `main.tex`) |
| `plos/cover_letter.tex` | Cover letter |
| `plos/supporting/` | Supporting information S1 to S9 (see the captions at the end of `main.tex`) |
| `figures/` | Fig 1 and S3 Fig as submitted, and local copies of Figs 2 and 3 and S1 and S2 Fig; the submitted Figs 2 to 6 and S1 and S2 Fig are the notebook 08 files in `results/08_paper/figures/` (see `figures/README.md`) |
| `DATA_AVAILABILITY_STATEMENT.md` | The data availability statement and the reasons behind it |
| `ETHICS_AND_DECLARATIONS.md`, `CORRESPONDING_AUTHOR_CHECKLIST.md` | Declarations and the items the authors must still complete |
| `DATASET_LICENSES.md` | Source corpora and their terms (also S5 File) |
| `REFORMS_CHECKLIST.md` | REFORMS reporting checklist (the submitted version is S2 File) |

**Build.** In `paper/plos/`: `pdflatex main`, `bibtex main`, `pdflatex main`, `pdflatex main`. S4 and S9 Files compile in
`paper/plos/supporting/` with `pdflatex` (twice). The Overleaf project holds the same files; the Overleaf copy is the working version, and
every change is committed here as well.

**Older files.** `related_work.tex`, `validation_main.tex`, `STUDY_MATRIX_30.md`, `LITERATURE_EVIDENCE_AUDIT.md`,
`LITERATURE_2024_2026.md`, `PRACTICAL_GUIDANCE_PLAN.md` and `DATA_AVAILABILITY_TEMPLATE.md` come from earlier drafts and plans. They are kept
for the record; the manuscript does not depend on them.
