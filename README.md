# AI-assisted writing and false phishing alarms

Code, pre-registered protocol and text-free results for the article **"AI-assisted writing and false phishing alarms: A pre-registered
paired evaluation"** by Dipra Das, Johora Bibi Juhi, Kahakashan Ashraf, Amit Dasgupta and Md Kishor Morol (submitted to PLOS ONE).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24627572.svg)](https://doi.org/10.5281/zenodo.24627572)

The study asks whether phishing detectors raise more false alarms on legitimate email when the sender used an AI to proofread, polish,
rewrite or compose it. Each AI version is compared with its own human original. The study also tests six ways to reduce these false alarms,
judged on false alarms and on phishing recall together.

**The repository contains no email text**, neither original nor generated. It holds code, identifiers, hashes, scores, decisions and
aggregated results only (decision D009).

## Status (24 December 2026)

- All runs are finished. The manuscript is `paper/plos/main.tex`; the supporting information is in `paper/plos/supporting/`.
- The protocol is `docs/PREREGISTRATION_V2.md`. Section 9 lists all 33 dated deviations; deviations 25 to 33 came after the results.
- Every decision, with its reason, is in `docs/DECISION_LOG.md`.
- The results are archived on Zenodo as v1.0 (doi:10.5281/zenodo.25603494). The concept DOI below always points to the newest version.
- Study 1 (`results/02_study1/`) is an earlier exploratory study. Study 2, the pre-registered experiment, is the subject of the article.

## Repository map

| Folder | What it holds |
|---|---|
| `phishbench/` | The study code: data handling, generation, detectors, statistics, figures |
| `scripts/notebook_builders/` | One builder per Kaggle notebook; each notebook is built from a pinned code commit |
| `kaggle_kernels/<step>/` | The exact notebook and Kaggle metadata of every run |
| `results/<step>/` | The text-free outputs of every run, each with a `run_manifest.json` (parameters and SHA-256 hashes; for the Kaggle runs also the environment) |
| `scripts/` | Pipeline runner, analyses added after the results (07b to 07h), builders of the supporting files and figures |
| `paper/plos/` | Manuscript, cover letter and supporting information (S1 to S9) |
| `paper/figures/` | Fig 1 (Figma) and the code-drawn figures; see its README |
| `docs/` | Pre-registration, decision log, rating guide, test kit and older planning documents |
| `pipeline_state/` | Step names and states of the pipeline (no text) |
| `phishing_n05_safe/` to `phishing_n14_safe/` | Original Study 1 outputs from GitHub Actions; the Kaggle re-execution in `results/02_study1/` is the reference (see its `REPRODUCTION_NOTE.md`) |

## Reproduce the paper

### 1. Check every number, without email text (CPU, minutes)

- **Tables and figures.** Notebook 08 wrote `results/08_paper/` (tables, figures, `RESULTS_SUMMARY.md`). Its audit files show that every
  result file matches its manifest hash, every notebook rebuilds byte for byte from its pinned commit, and all runs used one pinned image.
- **Per-email data.** `results/07_confirmatory/per_row_predictions.csv.gz` holds the score and decision of D1 to D6, with and without
  mitigations, for every test email by identifier. The scores of D7 to D9 are in `results/05_training/modern/scores/` and
  `results/05_training/llm/scores/`; their hashes equal the seal manifests written before any of them was opened. The answers of all raters
  are in `results/04_human_validation/` (the two outside raters in `outside/`, under the same item IDs as `score/items.csv`).
- **Analyses added after the results** (deviations 25 to 32), each written to its own folder:

| Command | Output | Needs |
|---|---|---|
| `python scripts/secondary_metrics.py` | `results/07b_secondary_metrics/` | Repository only |
| `python scripts/detector_comparison.py --scores results/05_training/modern/scores results/05_training/llm/scores` | `results/07c_detector_comparison/` | Repository only (the D7 to D9 score files are checked against their seal hashes) |
| `python scripts/local_threshold.py --scores results/05_training/modern/scores results/05_training/llm/scores` | `results/07d_local_threshold/` | Repository only |
| `python scripts/combined_detector.py` | `results/07e_combined_detector/` | Repository only |
| `python scripts/review_checks.py --private DIR` | `results/07f_review_checks/` | The private outputs of 01 and 03 (texts are read; only counts are written) |
| `python scripts/paired_test_checks.py` | `results/07g_paired_test_checks/` | Repository only |
| `python scripts/threshold_uncertainty.py` | `results/07h_threshold_uncertainty/` | Repository only |

- **Supporting files and figures.** `python scripts/make_supporting.py` writes S1 Table and S2, S3, S5, S6 and S7 Files;
  `python scripts/make_s8_file.py` writes S8 File (needs openpyxl); `python scripts/make_data_figures.py` draws Figs 2 and 3 and S1 and S2 Fig
  (needs matplotlib). S4 and S9 Files are LaTeX (`paper/plos/supporting/`). Figs 4 to 6 and S3 Fig come from notebook 08.
- **Tests.** `python -m unittest discover -s tests`.

**Check of 24 December 2026 (decision D098).** The seven scripts above were run again on a fresh copy of the repository (Python 3.13.3,
pandas 3.1.1, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0). Every output was identical byte for byte, except in two
files where a few average-precision values differ in the sixth decimal place (`07b_secondary_metrics/pair_metrics.csv` and
`07f_review_checks/r5_ai_written_corpora.csv`); no printed value changes. The three builders above reproduced S1 Table, S2 to S7 Files,
Figs 2 and 3, S1 and S2 Fig and every value of S8 File. All 24 committed notebooks rebuilt byte for byte from their pinned commits.

### 2. Repeat the runs (Kaggle, GPU)

Each folder in `kaggle_kernels/` can be run again with `kaggle kernels push -p kaggle_kernels/<step>`. The notebooks need the source corpora
as private Kaggle inputs (S5 File lists every source, its address and its terms) and check every downloaded file against its published hash.
All runs used the image `gcr.io/kaggle-gpu-images/python@sha256:fc720c15545eb096a510e1f085b17fc118387a007599424d953a4f327b71cacf`
(Python 3.13.16, PyTorch 2.11.0, Transformers 5.20.2, scikit-learn 1.6.1, statsmodels 0.15.0). The model revisions are pinned in the builders
and recorded in each manifest. Order of steps:

| Step | What it does |
|---|---|
| `01`, `01b-ext3` | Download, filter and decontaminate the sources; lock the test cells (`01b`: Apache email for X1) |
| `02` | Study 1, executed again in the pinned image |
| `03-*` | AI versions: Qwen2.5-7B and Phi-3.5-mini (primary), OLMo-2-7B (training rewrites for M1 and M5), Qwen2.5-14B (X2), Mistral-7B (X5), Apache email (X1) |
| `04-kit`, `04-score` | Rating kit for the human validation; scoring of the ratings |
| `05-*` | Training and sealed scoring: D1 to D3 (`classical`), D4 and D5 (`transformers-a/-b`), format-matched training (`format`), scoring of the Mistral-7B versions for X5 (`gen3`), D7 and D8 (`modern`), D9 (`llm`) |
| `06` | D6, the zero-shot Granite judge (`06-gptoss`, a second judge, was stopped and has no results) |
| `07` | The single confirmatory analysis |
| `08` | Tables, figures and the reproducibility audit |

Generation is sampled, so a repeat reproduces the results closely but not byte for byte; RoBERTa trained twice agreed on 97.2% of its decisions.

### 3. What needs our help

The generated texts are not public. AI versions of legitimate email derive from third-party emails with personal details, and rewrites of
phishing emails are withheld so that no ready-to-use phishing text is released. Their hashes are published, so a copy can be verified.
`scripts/review_checks.py` also reads these texts, for the lengths and counts in `results/07f_review_checks/`.

## Archived versions (Zenodo)

Concept DOI (all versions): [10.5281/zenodo.24627572](https://doi.org/10.5281/zenodo.24627572). Each snapshot timestamps the protocol
before the step named.

| Version | DOI | Archived | Before |
|---|---|---|---|
| v0.1-protocol | [24627573](https://doi.org/10.5281/zenodo.24627573) | 28 Nov 2026 | any detector was trained or scored |
| v0.2-extensions (deviation 15) | [24629702](https://doi.org/10.5281/zenodo.24629702) | 28 Nov 2026 | any extension data were collected |
| v0.3-prescoring (deviations 16 to 18) | [24653349](https://doi.org/10.5281/zenodo.24653349) | 29 Nov 2026 | any detector was trained |
| v0.4-prescoring (deviation 19) | [24654756](https://doi.org/10.5281/zenodo.24654756) | 29 Nov 2026 | any sealed score was opened |
| v0.5-prescoring (deviation 20) | [24654993](https://doi.org/10.5281/zenodo.24654993) | 29 Nov 2026 | any sealed score was opened |
| v0.6-prescoring (deviations 21 to 23) | [24783153](https://doi.org/10.5281/zenodo.24783153) | 3 Dec 2026 | any sealed score was opened |
| v0.7-prescoring (deviation 24) | [24995763](https://doi.org/10.5281/zenodo.24995763) | 9 Dec 2026 | any result was viewed |
| v1.0 | [25603494](https://doi.org/10.5281/zenodo.25603494) | 24 Dec 2026 | (not a protocol snapshot) Code, all results and the paper package, with deviations 25 to 33; made before later wording fixes to the manuscript (D101 to D104) |

## Data, licences and citation

- Sources and their terms: S5 File (`paper/plos/supporting/S5_File_licences.md`) and `paper/DATASET_LICENSES.md`.
- Code: MIT (`LICENSE`). Results and documents: CC BY 4.0 (`LICENSE-CC-BY-4.0.md`). Third-party data keep their own terms.
- Citation: `CITATION.cff`.

## Automation

`.github/workflows/kaggle-pipeline.yml` ran the pipeline (`scripts/pipeline.py`) on GitHub Actions and is now idle; `tests.yml` runs the
unit tests and `paper-latex.yml` compiles an early LaTeX test file (`paper/validation_main.tex`), not the manuscript. `.github/workflows_disabled/` holds the Study 1 workflows.

## Older planning documents

`ROADMAP.md`, `docs/RESEARCH_OVERVIEW.md` (with the earlier working title), `docs/RESEARCH_BLUEPRINT.md`, `docs/BEGINNERS_GUIDE.md`, `docs/DATASET_PLAYBOOK.md`, `docs/GAP_ANALYSIS_AND_PLAN_2026-11-26.md`
and the dated files in `docs/` and `reports/` record earlier plans. They are kept for the record and do not describe the final study;
the article, the pre-registration and the decision log do.
