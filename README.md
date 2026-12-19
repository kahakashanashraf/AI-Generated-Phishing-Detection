# AI-Generated Phishing Detection — PLOS ONE Research Project

**Primary target: [PLOS ONE](docs/PLOS_ONE_TARGET.md) (journal switch recorded 2026-10-24).**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24627572.svg)](https://doi.org/10.5281/zenodo.24627572)

**Status (2026-11-28):**
- **Study 1** (N05–N14) is exploratory. It was re-executed in the unified Kaggle image (`results/02_study1/`).
- **Study 2** is confirmatory. Its protocol is frozen in `docs/PREREGISTRATION_V2.md` (v2.1, with every deviation logged in §9).
- **Protocol snapshot** archived **before any detector was trained or scored**: Zenodo [10.5281/zenodo.24627573](https://doi.org/10.5281/zenodo.24627573) (`v0.1-protocol`, 2026-11-28).
- **Exploratory extensions pre-specified** (deviation 15) **before any extension data were collected**: Zenodo [10.5281/zenodo.24629702](https://doi.org/10.5281/zenodo.24629702) (`v0.2-extensions`, 2026-11-28).
- **Pipeline runner:** the scheduled GitHub Actions workflow `kaggle-pipeline` runs one tick of `scripts/pipeline.py --once` every 15 minutes and commits the text-free results and `pipeline_state/` (D027).
- **Pre-scoring deviations 16–18 and the practical-guidance mapping**, archived **before any detector was trained**: Zenodo [10.5281/zenodo.24653349](https://doi.org/10.5281/zenodo.24653349) (`v0.3-prescoring`, 2026-11-29).
- **Deviation 19** (answers to an external pre-results review), archived **before any sealed score was opened**: Zenodo [10.5281/zenodo.24654756](https://doi.org/10.5281/zenodo.24654756) (`v0.4-prescoring`, 2026-11-29).
- **Deviation 20** (available pairs as the primary basis), archived **before any sealed score was opened**: Zenodo [10.5281/zenodo.24654993](https://doi.org/10.5281/zenodo.24654993) (`v0.5-prescoring`, 2026-11-29).
- **Deviations 21–23** (Nazario 2022 dates, the format-matched analysis, the rating-workbook fix and further practice rounds), archived **before any sealed score was opened**: Zenodo [10.5281/zenodo.24783153](https://doi.org/10.5281/zenodo.24783153) (`v0.6-prescoring`, 2026-12-03).
- **Deviation 24** (a third model family, Mistral-7B; an analysis of what drives false alarms; the test kit), archived **after 07 run 1 was cancelled unseen and before any result was viewed**: Zenodo [10.5281/zenodo.24995763](https://doi.org/10.5281/zenodo.24995763) (`v0.7-prescoring`, 2026-12-09).
- **Deviation 25** (registered secondary metrics that 07 had omitted; a descriptive table of the mitigations by kind of email), made **after the results were seen** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 26** (three newer detectors, D7 to D9; exploratory), made **after the results were seen and before any of them was trained** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 27** (a second zero-shot judge, D10 gpt-oss-20b; exploratory; **not completed, no results**, see its outcome note), made **after the results were seen and before this model scored any email** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 28** (a threshold set on local human email; exploratory, existing scores only), made **after the results were seen and before any value of this analysis was computed** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 29** (one combined detector; exploratory, existing scores only), made **after the results were seen and before any value of this analysis was computed** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 30** (checks asked for in a pre-submission review; descriptive, existing data only), made **after the results were seen and before any value of these analyses was computed** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 31** (checks of the clustered paired test and of the pooled estimates, asked for in a second pre-submission review; it also corrects the name of the test; descriptive, existing data only), made **after the results were seen and before any value of these analyses was computed** (2026-12-18); it enters Zenodo with `v1.0`.
- **Deviation 32** (intervals that include the uncertainty of the threshold, mitigations on external human email, PE2 on plausible composed emails, asked for in a third pre-submission review; descriptive, existing data only), made **after the results were seen and before any value of these analyses was computed** (2026-12-18); it enters Zenodo with `v1.0`.
- **All versions:** concept DOI [10.5281/zenodo.24627572](https://doi.org/10.5281/zenodo.24627572).

## START HERE (v2 plan, 2026-11-26)
- **[Research overview: what, why, gap, contributions, novelty](docs/RESEARCH_OVERVIEW.md)**: read this first.
- **[Gap analysis and execution plan](docs/GAP_ANALYSIS_AND_PLAN_2026-11-26.md)**: the reframed paper, Study 1 evidence, gaps G1–G5, roadmap N15–N23, reviewer-risk register and the Kaggle workflow.
- **[Study 2 pre-registration (DRAFT)](docs/PREREGISTRATION_V2.md)**: fixed design, hypotheses, endpoints, statistics and the claim made for each outcome.
- **[Verified 2024–2026 literature matrix](paper/LITERATURE_2024_2026.md)**: every DOI checked against Crossref and every arXiv ID against the arXiv API.
- Decisions D007–D009 in the [decision log](docs/DECISION_LOG.md).

The sections below record the earlier (v1) plan and are kept for history.

## M0 manuscript literature outputs (2026-10-24)
- **[Related Work — 30-paper draft (adapt to PLOS template)](paper/related_work.tex)** — 6 thematic subsections, 30 in-text citations, double-column comparison table.
- **[BibTeX references](paper/references.bib)** — 30 entries with journal/conference DOI or authoritative URL.
- **[Evidence/access audit](paper/LITERATURE_EVIDENCE_AUDIT.md)** — which papers were read as full text vs abstract only, exact novelty overlaps and pending papers.
- **[30-study detailed analysis matrix](paper/STUDY_MATRIX_30.md)** — each study's actual task, method, relevance, source link and full-text access status.
- **[PLOS ONE target and compliance](docs/PLOS_ONE_TARGET.md)** — rigor, reproducibility, data rights, fees and exact submission steps.
- **[Manuscript integration instructions](paper/README.md)** — required packages, `\\input`, BibTeX and publication QA.

Research gate M0 remains **IN PROGRESS**, even though the first draft is committed. Source limitations and still-unverified novelty are documented, and no results are invented.

## Kaggle one-cell resume / prevent repeated setup
- [Session persistence and reusable one-cell setup](docs/KAGGLE_PERSISTENCE.md) — restores GitHub workspace, mounts approved private Kaggle inputs, skips unchanged metadata audits; no dataset re-download by default. Save notebook and use Persistence > Files only when available.

## Single data workspace (new)
- **[data/ — datasets, audits, splits and annotations](data/README.md)** is now the canonical home for **all five** research datasets. Raw/processed files stay private and are ignored; dataset receipts are centralized under [data/audit/receipts](data/audit/receipts).
- Create/verify local folders with `python scripts/init_data_workspace.py` (safe and idempotent). No data are downloaded by this command.

## START HERE — one checkbox at a time
- **[MASTER ROADMAP](ROADMAP.md)** — 10 milestones, each with a linked GitHub Issue and evidence-only checkbox.
- **[BEGINNER'S GUIDE](docs/BEGINNERS_GUIDE.md)** — step-by-step lessons, plain-language concepts and what output to show after each task.
- **[DATASET PLAYBOOK](docs/DATASET_PLAYBOOK.md)** — D1–D5 sources: exactly which data, when, why and constraints.
- **[RESEARCH BLUEPRINT](docs/RESEARCH_BLUEPRINT.md)** — title, gap, hypotheses, method, experiments, metrics, GO/NO-GO.
- [RELATED WORK MATRIX](docs/RELATED_WORK_MATRIX.md) — 2025–2026 closest competitor papers and novelty checks.
- [PAIR ANNOTATION RUBRIC](docs/ANNOTATION_RUBRIC.md) — tell harmless rewrites from security-changing edits.
- [DECISION LOG](docs/DECISION_LOG.md) — append-only history of scientific decisions and uncertainties.
- [DATASET AUDIT RECEIPT](data/audit/receipts/_TEMPLATE.md) — template to copy to D1.md, D2.md, etc.

### Project question
Can a detector classify **phishing vs legitimate** accurately under unseen LLM rewriting **while remaining stable for verified same-intent edits and sensitive to verified security-changing edits**, without excessive false alarms on legitimate AI-written email?

**Caution:** Existing `src/baseline.py` is an **auxiliary authorship classifier** (AI vs human *among phishing-only* samples). It is NOT the main phishing detector. Do not use its metrics to claim maliciousness detection. Our proposed security-sensitive objective is a **hypothesis, not proven novelty**.

## Datasets (candidates only; must pass rights+provenance checks)
- D1: https://zenodo.org/records/8339691 — human originals / baseline and corpus shift.
- D2: https://github.com/HarmJ0y/PhishingSpamDataSet — human/AI original and rewritten email, conditional generator holdout.
- D3: https://github.com/DataPhish/PhishFuzzer — 3,300 seeds + 19,800 variants, paired testing; mutations may alter security cues.
- D4: https://huggingface.co/datasets/Dizzzy0x00/LLMGen-Phishing-Email-Dataset — auxiliary synthetic/language-stratified evaluation, not clean LO-generator.
- D5: https://zenodo.org/records/20250116 — phishing-only AI-origin replication, not primary classification.

See **Dataset Playbook** for file-level intake order, licenses, potential source leakage and expected columns. No raw email data should be committed to this public repository.

## Kaggle (free GPU / CPU) quick start
You already successfully cloned the repository and saw 2x Tesla T4 in your environment check. If **already inside repo**, use `!git pull --ff-only` in Kaggle to update to these new planning docs. For a new notebook:

```python
!git clone https://github.com/kahakashanashraf/AI-Generated-Phishing-Detection.git
%cd AI-Generated-Phishing-Detection
!pip install -r requirements.txt
!python -m unittest discover -s tests -v
!python scripts/check_kaggle.py
```

GPU is not required for the initial literature review, data audit or TF-IDF classifier. Do not waste free GPU quota until **M4**.

## Evidence-only progress marking
**[Issue #1 — start literature/problem gate](https://github.com/kahakashanashraf/AI-Generated-Phishing-Detection/issues/1)**. For each checkbox: show dated artifact + dataset/code versions/hashes + executed test/log + GO/NO-GO. Once a milestone is complete, close its issue and tick the corresponding ROADMAP item. Never tick for unrun code, a paper citation alone, or an unaudited dataset.

Security: do not publish private messages, credentials, live-looking phishing links or copyrighted/raw restricted corpora.

## Licence and citation
- **Code:** MIT (`LICENSE`).
- **Results and documents:** CC BY 4.0 (`LICENSE-CC-BY-4.0.md`).
- **Third-party datasets** keep their own terms. The repository contains no email text.
- **Citation:** see `CITATION.cff`. Each release is archived on Zenodo with a DOI. Version 1 is the protocol snapshot, archived before the confirmatory analysis.
