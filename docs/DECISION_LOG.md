# Research Decision Log (append-only)

Every entry must include date, evidence, alternatives, decision and reason. If an earlier choice changes, ADD a new decision rather than silently rewriting history.

## D001 — 2026-10-24 — Freeze primary task
**Decision:** Main task is phishing vs legitimate email. `src/baseline.py` currently predicts AI-vs-human origin among phishing-only samples, an **auxiliary separate task**. Do NOT report its outputs as phishing-detection results. Spam must remain distinct until a policy is written.
**Evidence:** https://doi.org/10.3389/fdata.2026.1883452 (phishing-only authorship data).
**Status:** ACTIVE, labels require data audit.

## D002 — 2026-10-24 — Conditional novelty
**Decision:** Hypothesize that *verified style-preserving invariance + verified security-changing sensitivity*, along with generator/corpus joint-shift and risk-constrained deployment evaluation, improves on strong baseline controls.
**Reason:** Simple unseen LLM detection, stylistic cues, rephrasing and calibration have already been studied.
**Counterevidence checks:** https://doi.org/10.1109/CARS67163.2025.11337548 ; https://github.com/DataPhish/PhishFuzzer
**Status:** CONDITIONAL, NOT DEMONSTRATED. A consistency loss alone is not claimed as novel.

## D003 — 2026-10-24 — Dataset roles
**Decision:** D1 Zenodo 8339691 baseline/held-out corpus; D2 HarmJ0y human/AI original+rewrite and conditional generator test; D3 PhishFuzzer parent-linked robustness; D4 LLMGen synthetic auxiliary only; D5 Zenodo 20250116 authorship replication only.
**Status:** ALL CANDIDATES awaiting per-source rights, records, hashes and labels.
**Details:** [Dataset Playbook](DATASET_PLAYBOOK.md).

## D004 — 2026-10-24 — Scientific fail-closed policy
**Decision:** If a security-changing pair is not genuinely adjudicated or a held-out generator ID is unknown, report missing evidence, omit affected claim, and stop the corresponding experiment. Never use target-test labels to tune a zero-shot model.
**Status:** ACTIVE.

## D005 — 2026-10-24 — First-time researcher workflow
**Decision:** Work one linked GitHub issue at a time. For a task to be `[x]`, supply artifact, actual validation result, run/checksum/commit link and GO decision. `ROADMAP.md` milestone tick is set only after its issue is fully complete and closed.
**Status:** ACTIVE.

## Example evidence append
```
## D006 — YYYY-MM-DD — Short decision
Task/issue:
Options:
Evidence URLs, dataset revision/sha256, experiment split hash:
What was observed (include failure):
Decision and scope:
Consequence and next item:
```

## D006 — 2026-10-24 — Journal target changed to PLOS ONE
**Decision:** Primary submission target changed from IEEE Access to PLOS ONE at the user's explicit direction. All data/provenance, research questions, related-paper evidence, and statistical standards remain unchanged. PLOS uses scientific rigor over subjective perceived novelty but still requires original research.
**Policy sources:** https://journals.plos.org/plosone/s/criteria-for-publication ; https://journals.plos.org/plosone/s/submission-guidelines ; https://journals.plos.org/plosone/s/data-availability ; https://journals.plos.org/plosone/s/latex .
**New blocking requirement:** Share/recreate the minimal necessary data under third-party license/privacy rules and accessible code; use the current PLOS Vancouver bibliographic template instead of IEEEtran. See [PLOS ONE plan](PLOS_ONE_TARGET.md).
**Status:** TARGET SELECTED; feasibility contingent on data reuse rights and ethical compliance. No claim of submission or acceptance.

## D007 — 2026-11-26 — Reframe the paper: benign-side false alarms, AI style vs source shift
**Evidence:** Study 1 aggregates. D2 paraphrase changed at most 1 of 142 legitimate decisions (`phishing_n10_safe/table02_paired_exact_tests.csv`). Legitimate FPR on E-PhishLLM-EN is 77–97% at τ5 (`phishing_n08_safe`, `phishing_n12_safe`). The 2024–2026 literature was re-searched and verified ([paper/LITERATURE_2024_2026.md](../paper/LITERATURE_2024_2026.md)).
**Options:**
- (a) Keep "security-sensitive invariance learning". Blocked by G2 (no adjudicated security-changing pairs) and by heavy prior art.
- (b) Reframe as a pre-registered factorial study of false alarms on AI-written legitimate email, separating paraphrase style, AI-authored content and source shift, with two-sided mitigation accounting.
**Decision:** (b). Plan: [GAP_ANALYSIS_AND_PLAN_2026-11-26.md](GAP_ANALYSIS_AND_PLAN_2026-11-26.md). Protocol: [PREREGISTRATION_V2.md](PREREGISTRATION_V2.md).
**Status:** ACTIVE once the owner approves the pre-registration.

## D008 — 2026-11-26 — E-PhishLLM demoted to development; new locked tests
**Reason:** E-PhishLLM outcomes were inspected before N11–N14 were designed, so they cannot provide confirmatory evidence.
**Decision:** E-PhishLLM-EN becomes DEV only. Confirmatory cells are:
- LLMGen-EN (rev `d717e54`, schema audited, never scored);
- newly generated paired rewrites and subject-matched from-scratch emails of decontaminated Enron ham and late Nazario;
- the frozen N05 D2 test.
None of these may be scored before N20.
**Status:** ACTIVE.

## D009 — 2026-11-26 — PROPOSED: release per-row predictions without text
**Reason:** PLOS ONE expects the minimal data behind every reported number. Paired model comparisons need per-row decisions. Study 1 could not run them because only aggregates were kept.
**Proposal:** Publicly release per-row predictions keyed by pseudonymous sample IDs that are derivable from the public source datasets. Fields: cell, generator, label, score, decision. No subject, body, URL, sender or other text. Raw and generated text stays private.
**Status:** PENDING owner approval. Until approved, keep per-row predictions private.

## D010 — 2026-11-26 — Pre-registration v2.1 frozen; Study 2 execution started
**Trigger:** the owner instructed us to run the actual experiments for the journal.
**Frozen:** `docs/PREREGISTRATION_V2.md` v2.1 at commit `a17a7206fc86883023607438265ae897dd600bba`. v2.1 adds:
- graded AI-assistance L0–L4 with a primary trend endpoint PE0;
- Nazario 2022 (EXT-phish-H) and 2023–2025 (MODERN-phish), CC BY 4.0;
- Greco24 LLM-legitimate as a locked set;
- Clinton FOIA as EXT2;
- IN-cell decontamination (N13 found 12 near-copies) and within-cell de-duplication.

**Started:** N15 (`notebooks/15_Data_Freeze_v2_Sources_Decontamination_Locked_Cells.ipynb`, commit `03c7439`), using the phishbench library (21 unit tests). From now on, every change to the protocol is a dated deviation in §9 of the pre-registration.
**Still pending:** D009 (public per-row predictions without text) and the choice of submission route (Registered Report or Research Article).

## D011 — 2026-11-26 — N15 run 1 superseded (Greco24 parsing bug); N15 re-run
**Run 1:** Kaggle kernel `ddipra/15-data-freeze-v2` version 1, phishbench@a17a720, runtime 436 s. All 7 gates PASSED.
- Cells: IN 139 legitimate and 147 phishing (18 test groups removed as linked to training); EXT 1,000; EXT2 500; EXT-phish-H 142; MODERN 970; LLMGen 1,269 / 2,477; DEV 5,506 / 5,996; R2 extra 6,529 train and 726 validation.
- **Defect:** Greco24-phish had only 102 usable records with a median of 3 words, because the source CSV is unquoted (deviation 4).

**Also observed:** many D2-provided rewrites are near-copies of their parents (cross-cell near-duplicates: randomapi 74 and DeepSeek 60 of 139 legitimate, against GPT-4o 14). This is a plausible contributor to Study 1's paraphrase null. Deviation 5 adds a manipulation check.
**Action:** fixed the loader and added a unit test, then re-ran N15 (version 2). Only run 2 outputs are committed.

## D012 — 2026-11-26 — Owner decisions: Research Article route; D009 approved
- **Submission route:** a PLOS ONE **Research Article** (Route B). Study 2 runs to completion before submission. The frozen pre-registration (commit `a17a720`) is cited, and an OSF registration of the frozen file is recommended before N20.
- **D009 approved.** Per-row predictions will be released publicly. Each row carries the pseudonymous sample ID (derivable from the public sources), cell, generator, level, label, score and decision, with **no** subject, body, URL, sender or other text. Raw and generated text stays private. The legitimate-only generated benchmark text (C1) is released separately, after a PII check, because its parents are already-public Enron or D2 emails. Generated *phishing* text is never released.
- **Kaggle visibility of Study 1.** N05–N14 ran on GitHub Actions, and N01–N04 ran in the owner's own Kaggle session. They will be re-executed on Kaggle during the N23 reproducibility audit, and their aggregates compared byte for byte with the committed CSVs.

## D013 — 2026-11-26 — One organised Kaggle suite in one pinned environment
**Owner request:** run everything, Study 1 included, on Kaggle in the same environment, merging notebooks where possible.
**Decision:**
- All experiments run as Kaggle kernels on one pinned GPU image (`kaggle-private-byod/python@sha256:fc720c15…`, T4×2, pinning "original"). That includes the CPU-only steps, so the environment is identical everywhere.
- The v1 notebooks are archived in `notebooks/archive_v1/`, and the GitHub Actions experiment workflows are disabled. Only unit tests and the LaTeX CI remain.
- New suite: 01 (data audit plus locked cells; merges v1 01–04 and N15), 02 (Study 1 re-execution), 03 (generation), 04 (validation), 05 (training), 06 (judge), 07 (confirmatory evaluation), 08 (paper package).
- The pre-registration's N17–N23 map to 04–08. This is renumbering only, with no protocol change.
- Study 1 results re-executed in the unified image become the canonical Study 1 numbers. Differences from the GitHub Actions originals are reported in `results/02_study1/reproduction_report.csv`.

## D014 — 2026-11-26 — Notebook 04 (human validation) as two kernels; deviation 9
- **`04-human-validation-kit`** runs as soon as the Qwen and Phi generations complete. It draws the §3.5 sample and writes one private workbook per rater, plus a private key whose SHA-256 is committed.
- **`04-human-validation-score`** runs only after both raters' answers (`rater_A.csv`, `rater_B.csv`, without text) and the adjudication file are committed. It reports κ, Gwet's AC1, the preservation rates and the §3.5 decision per generator.
- **What the pipeline does:** it starts 04-score automatically once those three files are tracked in git.
- **What 08 does:** it reads `decisions.json` to mark any generator below 90% label preservation as sensitivity-only in the paper tables.
- **Owner actions before rating:**
  - Confirm the institution's policy on author annotation (§8).
  - Name the second rater.
  - Follow `docs/HUMAN_VALIDATION_PROTOCOL.md`.

## D015 — 2026-11-26 — Team of three authors, no institution: ethics route and rater roles (deviation 10)
- **Team.** The study is run by three authors as team research, with no institutional affiliation or IRB.
- **Ethics.** There are no human participants: the raters are authors rating text. The manuscript's Ethics Statement explains why no approval was needed and gives the privacy assessment for the third-party email datasets. A draft is in `paper/ETHICS_AND_DECLARATIONS.md`.
- **To do before submission:** email PLOS ONE staff to confirm (a) the ethics route and (b) the affiliation line for authors without an institution. Record the reply here.
- **Human validation roles.** Two authors rate (A and B) and the third coordinates and adjudicates last. Names go only into the manuscript's CRediT statement. Owner to confirm who takes which role.

**D015 update (2026-11-26): roles confirmed by the owner.**
- **Rater A:** Dipra Das. **Rater B:** Amit Dasgupta. **Coordinator:** the repository owner. The coordinator runs the pipeline, holds the private folder, hands out the workbooks, runs the extraction and is adjudicator of last resort.
- **Blinding caveat.** The draw is deterministic from public code, a public seed and Kaggle inputs. Blinding therefore rests on procedure, not secrecy. The Kaggle account that runs the kernels is accessible to a rater. Each rater therefore must not:
  - open the outputs of the `04-human-validation-*` kernels on Kaggle;
  - open `key.csv`;
  - run or inspect the sampling code on the real inputs.
- **Attestation.** When the ratings are committed, each rater adds a dated one-line confirmation of this, and of independent rating, below this entry.

## D016 — 2026-11-26 — 02 (Study 1 re-execution) finished with one gate failure: explained, results committed
- **Gate.** `no_shape_or_column_changes` failed. The cause is environmental, not a defect:
  - LightGBM is installed in the unified Kaggle image but was skipped on GitHub Actions ("not-installed: SKIPPED"), so N07, N08 and N10 gained `word_lgb` rows.
  - All original rows reproduce to ≤ 6e-16.
- **Other differences.**
  - N11: ≤ 0.71 pp, from platform floating-point in logistic regression on augmented sets.
  - N12: DistilBERT ≤ 3.5 pp FPR, GPU versus CPU, single seed.
- **Handling.**
  - The gate was not changed after the fact, and the kernel was not re-run. The failure and its explanation are documented in `results/02_study1/REPRODUCTION_NOTE.md`.
  - The safe outputs were committed by hand, because the pipeline commits only COMPLETED runs.
  - Per D013, these are the canonical Study 1 numbers.

## D017 — 2026-11-27 — Qwen generation accepted; Phi re-run in float16 (deviation 12)

**Qwen2.5-7B** (kernel `03-generation-qwen2-5-7b`, 24,563 s):
- 4,364 of 4,845 tasks kept.
- A builder-level gate (kept ≥ 0.80 per cell), which is not in §3.4, failed in four cells. The worst is IN-phish-L3 at 0.327: 51 length-ratio and 46 placeholder exclusions.
- The outputs are accepted as produced and frozen as a private dataset with content hashes.

**Manipulation check (deviation 5), Qwen, EXT median cosine:**

| Level | Median cosine |
|---|---|
| L1 | 0.991 |
| L2 | 0.952 |
| L3 | 0.976 |
| L4 | 0.545 |

- L2 changed the text more than L3 (Jaccard medians 0.086 and 0.141).
- The nominal dose order is therefore not monotone between L2 and L3 for this generator. This is reported descriptively, as deviation 5 anticipated.
- PE0 stays as pre-registered, ordinal L0–L4. A measured-distance analysis may be added only as clearly labelled exploratory.

**Phi-3.5-mini:** the float32 run hit Kaggle's 12-hour limit at 3,725 of 4,845 tasks and saved no outputs. It is re-run in float16 with a larger KV budget and a time guard.

**Pipeline:**
- Qwen is marked done.
- Downstream steps read Qwen from the dataset `ddipra/phishbench-03-qwen2-5-7b-outputs`.
- The runner gained a heartbeat lock, so two runners never act at once, and it logs any crash to `pipeline.log`. It still runs inside the coordinator's editor session. If that session closes, restarting the runner resumes from the saved state, and Kaggle kernels keep running in the meantime.

## D018 — 2026-11-27 — GPU quota: CPU-only steps move to CPU sessions with the same image; GPU steps sequenced
- **Situation.** The owner reported 8 GPU hours left in this week's Kaggle quota.
- **Probe.** A private probe kernel (`zz-cpu-image-probe`) ran in a CPU session with the same pinned image. It reported the identical image digest (`fc720c15…`), Python 3.13.16, scikit-learn 1.6.1, transformers 5.20.2 and torch 2.11.0+cu130, with CUDA unavailable.
- **Decision.** 04 (kit and score), 05-classical and 07 never use a GPU, so they now run in CPU sessions:
  - `enable_gpu: false`, with the same `docker_image` pin;
  - this uses no GPU quota and does not count against the 2 GPU slots.
  - The single-environment principle (D013) holds, because only the hardware differs, and none of these steps uses a GPU.
- **Sequencing.**
  - Phi (test generator, on the critical path to human validation) keeps the GPU.
  - OLMo was cancelled by the owner and is held, together with 06 and 05-transformers, until the weekly quota resets.
  - 04-kit runs on CPU as soon as Phi completes.

## D019 — 2026-11-27 — 05-transformers runs as two kernels (same pre-registered plan)
- **Estimate.** The transformer plan is 40 models: D4 2 configurations × 5 seeds, and D5 6 configurations × 5 seeds. Each model scores every cell. The estimate is about 8–9 hours, too close to Kaggle's 12-hour session limit, which already cost one Phi run.
- **Decision.** Two shards, each kept well inside the limit:
  - `transformers-a`: D4 R1 and R2, and D5 R1 and R2.
  - `transformers-b`: D5 M1, M2, M4 and M5.
- **Safeguards.**
  - Each configuration keeps all five seeds inside one shard, so the five-seed ensembles are unchanged.
  - The notebook asserts that the shards cover the pre-registered plan exactly once.
  - 07 already reads every seal manifest and registry it finds.
- **What does not change:** no model, hyperparameter, seed or endpoint.

## D020 — 2026-11-27 — 07 waits for human validation (deviation 13)
- **Order.** The pipeline makes 07 depend on 04-score. The confirmatory run therefore happens once, after both raters' adjudicated answers and the §3.5 decisions are committed.
- **Dry runs.**
  - When both generators pass, the output has primary rows only.
  - When Phi fails, the primary analysis pools only Qwen's RW cells, and a full-generator sensitivity set is written alongside.

**D015 update (2026-11-27): affiliation.**
- **Owner decision:** the paper is submitted from **EliteLab**.
- **The three authors:**
  - are each students at a university;
  - did not do the study under any university supervisor;
  - did not use any university resources; all computing was on Kaggle.
- **Affiliation line:** "EliteLab, City, Country" for every author.
- **University affiliations:** listed only where that university's policy allows it.
- **Pending:** PLOS ONE staff are to confirm both the ethics route and the affiliation before submission. The draft email is held by the coordinator.

**D015 update (2026-11-27): author list.**
- **Order given by the owner:**
  1. Dipra Das
  2. [name to come]
  3. Kahakashan Ashraf
  4. [name to come]
  5. Md Kishor Morol
  6. Tze Hui Liew
- **Human-validation roles are unchanged:** rater A Dipra Das, rater B Amit Dasgupta, coordinator Kahakashan Ashraf.
- **If any author is a university supervisor,** the affiliation and ethics route of deviation 10 should be re-checked before the human rating starts.
- **Release metadata:** `CITATION.cff` and `.zenodo.json` hold the list. `scripts/check_release_metadata.py` blocks a release while any name is a placeholder.
- **Licences:** code is MIT (`LICENSE`). Results and documents are CC BY 4.0 (`LICENSE-CC-BY-4.0.md`). The authors can still change either before the first Zenodo release.

## D021 — 2026-11-28 — Phi continued, OLMo re-run (deviation 14)
- **Phi run 1:** `PARTIAL_TIME_LIMIT` at 10.5 h.
  - Kept 2,915 of 4,845. The rest were 766 not run, 374 `oom` caused by a recovery bug, and §3.4 exclusions.
  - **Early quality signal (descriptive):** Phi's L2 polish often changes length beyond the 0.5–2.0 ratio (223 cases), and its L3 rewrite often drops or alters placeholders (360 cases). Attrition will be reported in full (deviation 12).
- **Continuation:** `03-generation-phi-3-5-mini-cont` generates only the 1,140 technically failed tasks and merges the result with run 1. The fixed OLMo run starts once the owner has cancelled the buggy version 2.
- **Runner:** a pending step whose kernel still runs from an older push now waits (`adopt: false`) instead of adopting it.
- **Lesson:** the editor session ended twice while kernels were running, and nothing was collected in the meantime. The coordinator keeps the session open; on return, the runner resumes from its saved state.

**D015 update (2026-11-28): author order confirmed.**
1. Dipra Das
2. Johora Bibi Juhi
3. Kahakashan Ashraf
4. Amit Dasgupta
5. Md Kishor Morol
6. Tze Hui Liew

`CITATION.cff` and `.zenodo.json` are complete, and `scripts/check_release_metadata.py` passes.

**D015 update (2026-11-28): roles reassigned before any rating.**
- **Human validation:**
  - Rater A: Dipra Das.
  - Rater B: **Johora Bibi Juhi**.
  - Coordinator: Kahakashan Ashraf.
- **Amit Dasgupta** reviews the writing and helps with the literature search. He no longer rates.
- **Why this is safe:** no workbook has been issued yet, so the change cannot affect any rating.
- **Attestation:** the blinding rules and the attestation (D015) now apply to Dipra Das and Johora Bibi Juhi.

## D022 — 2026-11-28 — Clean-up of superseded Kaggle runs
- **Owner request:** remove superseded or buggy runs on Kaggle and in git.
- **Kaggle:**
  - Deleted the one-off probe kernel `zz-cpu-image-probe`, after committing its output to `results/00_environment/`.
  - Kaggle refused to delete individual notebook versions ("Deleting individual kernel versions is not supported"). Deleting a whole kernel would also delete the versions the study uses, so the superseded versions stay inside their notebooks:
    - 01 v1;
    - 02 v1 and v2;
    - Phi v1, the float32 run;
    - OLMo v1 and v2.
  - These kernels are private, and their history agrees with the deviation log.
- **Git:** history is not rewritten. Every pushed notebook pins its code commit, and 08 audits rebuilds against those commits, so rewriting history would break reproducibility. Superseded result folders, such as `results/03_generation/phi-3.5-mini-run1-partial/`, are kept on purpose because they document deviation 14.
## D023 — 2026-11-28 — Protocol snapshot archived on Zenodo (replaces OSF)
- **Record.** GitHub release `v0.1-protocol` was archived by Zenodo as **10.5281/zenodo.24627573** (concept DOI 10.5281/zenodo.24627572). It was created on 2026-11-28 at 12:39:13 UTC.
- **What the record holds:** six creators in the confirmed order, the MIT licence, and a single 1.8 MB repository archive.
- **Timing.** The snapshot predates every detector training and scoring run (05, 06) and the confirmatory evaluation (07). It is therefore the independent timestamp of the frozen protocol (v2.1) and deviations 1–14.
- **OSF.** The owners chose Zenodo instead of OSF, which PLOS ONE does not require for this study type.
- **Final package.** It will be a new version under the same concept DOI.

## D024 — 2026-11-28 — Owner chose two free exploratory extensions (deviation 15)
- **Choice.** Asked about free ways to pre-empt reviewer criticism, the owner chose:
  - **E1:** newer human email from Apache mailing lists, 2019–2022.
  - **E2:** Qwen2.5-14B in 4-bit, to test scale.
- **Rejected:** the Gemini free API. On the unpaid tier, submitted content may be used for product improvement and read by human reviewers, which conflicts with the privacy assessment. It is also not reproducible.
- **Timing.**
  - 05 and 06 are held, so that all cells are scored in one sealed run.
  - Phi continuation, OLMo and 04 continue.
  - A delay of a few weeks is acceptable to the owner.
- **Recommended:** a Zenodo release `v0.2-extensions` before the E1 data are collected, so that this pre-specification is timestamped independently.
## D025 — 2026-11-28 — Deviation 15: implementation notes, fixed before any extension data are collected
- **Automated-sender filter.** It matches whole words: jira, git or github, bot, commits; and substrings: notification, noreply / no-reply, jenkins, buildbot. Real names such as "Brigitte" are therefore not excluded.
  - Lists append their own footer ("To unsubscribe…"). The sender did not write it, so it is stripped before any filter runs.
- **Draw in two stages.**
  1. Per list: filters, decontamination and within-list near-duplicate removal, capped at 60.
  2. Across lists: near duplicates (for example, cross-posted announcements) are removed and the seeded n = 500 is drawn.
- **E2 package.** The pinned image lacks bitsandbytes (checked with a CPU probe kernel), so the E2 kernel alone installs `bitsandbytes==0.50.2` (released 2026-08-27) and records its version. No other kernel changes.
- **Verified on synthetic inputs before release:**
  - 01b, run on two real months.
  - 03 in ext3 and e2 modes, with a tiny model.
  - 05 scores all seven extension cells.
  - 07 computes the 14 exploratory rows (X1a–X1c and X2a–X2c for D2 and D5).
- **Order.** 01b and the E2 generation are held until the owner's Zenodo release `v0.2-extensions` timestamps deviation 15. 05 and 06 wait for every extension cell, so all cells are scored in one sealed run.
## D026 — 2026-11-28 — Deviation 15 timestamped on Zenodo; extension hold released
- **Record.** GitHub release `v0.2-extensions` (tag at commit 4e84b32, which contains deviation 15, D024 and D025) was archived by Zenodo as **10.5281/zenodo.24629702** (same concept DOI 10.5281/zenodo.24627572). It was created on 2026-11-28 at 14:24:19 UTC.
- **What the record holds:** the same six creators, the MIT licence, and a single 1.8 MB repository archive (md5 a28af14f0e1f54d3c21dadd6f5030510).
- **Timing.** The snapshot predates the E1 data collection (01b), every extension generation run (03 ext3, 03 e2), every detector training and scoring run (05, 06) and the evaluation (07). The only earlier contact with Apache data is the API checks already disclosed in deviation 15 and D025; no message content from them enters any result.
- **Action.** The pipeline holds on `01b-ext3` and `03-e2-qwen2.5-14b` were released after this record existed.
## D027 — 2026-11-28 — Pipeline runner moved to GitHub Actions; owner cancellations recorded
- **Why.** The local runner stops whenever the owner's laptop is off. The scheduled workflow `.github/workflows/kaggle-pipeline.yml` runs one tick of `scripts/pipeline.py --once` every 15 minutes in the cloud. Each tick collects the kernels that finished, pushes the next steps whose dependencies are done, and commits.
- **State.** The state and the log moved from the private folder to `pipeline_state/` (committed). They hold step names, states, timestamps and Kaggle messages only. Machine paths are scrubbed from the log.
- **Privacy.** The cloud runner downloads **only the safe folder** of each kernel output (`--file-pattern ^<safe>/`). Email text, generated text and rater keys stay on Kaggle as kernel outputs. Kaggle's own run log also lands on the runner's temporary disk; it is never committed.
- **Security.** The Kaggle token is a repository secret (`KAGGLE_API_TOKEN`). The workflow runs only on schedule or manual dispatch, so pull requests from forks never see the secret. Every tick checks first that Kaggle answers for a known finished kernel, and changes nothing otherwise.
- **One runner.** The local loop is no longer run while the workflow is enabled.
- **Owner actions on Kaggle, 2026-11-28 (no data affected).**
  - The owner cancelled Phi-cont v1 and OLMo v3 after about 3 h in the queue; neither had started.
  - An interactive editor session the owner opened on the OLMo notebook was stopped. It produced no output that is used anywhere.
  - Phi-cont v2, which was still queued, was cancelled at the same time.
  - The pipeline then pushed OLMo v4 (15:12:15Z). Phi-cont is re-pushed unchanged when a GPU slot frees.
  - Every result comes from a version pushed by the pipeline on the pinned image.
## D028 — 2026-11-29 — 04-kit: control characters removed from the workbook display copy
- **What happened.** 04-kit run 1 drew the sample (395 RW items, 100 DN items), then stopped while writing the first workbook. Some email texts contain control characters (for example vertical tab or form feed), and an .xlsx cell cannot hold these, so openpyxl raised `IllegalCharacterError`. No workbook, key or practice file was written, and no rater saw anything.
- **Fix.** `human_validation.excel_safe` removes exactly the characters openpyxl forbids (U+0000–U+0008, U+000B–U+000C, U+000E–U+001F) from each cell as it is written. Tab and line breaks are kept. These characters are invisible, so the text raters read is unchanged.
- **Scope.** The fix touches only the display copy. Sampling, item IDs, the key, and every analysis input stay as they were. A unit test writes a workbook containing these characters.
- **Status.** 04-kit is re-run unchanged otherwise.
## D029 — 2026-11-29 — 04-kit: practice draw lost every IN record to its INFULL twin
- **What happened.** 04-kit run 2 wrote the workbooks but stopped at its gates:
  - `practice_at_target`: the practice round had 0 RW items.
  - `every_stratum_at_target`: the IN-phish-L3 strata are short (deviation 16).
  - No workbook was handed out.
- **Cause.** 01 lists each IN email twice, once in an IN-* test cell and once in an INFULL-* audit cell, with the same `sample_id` (1,144 records, all from the 4 IN cell pairs). The kit built a dictionary keyed by `sample_id` and then drew the practice items from its values. Each IN record was therefore replaced by its INFULL twin, and the IN-*-gpt4o practice pool was empty. The dry run used synthetic data without such twins.
- **Fix.**
  - 04 and 08 drop the INFULL cells, which are never used from 03 on, and assert that `sample_id` is unique.
  - `draw_practice` raises an error on duplicated IDs instead of silently dropping records.
  - A unit test covers this.
- **Checked on the real inputs.** 395 RW and 100 DN items; practice 12 RW (from 43 and 67 available) and 8 DN; both gates pass; no practice item or parent is in the real sample.
- **Other code checked.** 03 (continuation parent lookup), 05 (M1/M2 positions over training rows only) and 07 (per-cell indexes) use `sample_id` only for lookups within one cell or where the twins hold identical text, so they are not affected. In 08, the attrition analysis would have assigned IN tasks to INFULL-* cells; it is fixed before 08 has ever run.
## D030 — 2026-11-29 — Cloud runner keeps itself alive; 04-kit done; E2 waits for the quota reset
- **Runner.** GitHub's cron started only 2 runs in 16 h, so the workflow no longer depends on it.
  - Each run now ticks every 5 min for up to 330 min, then starts its successor (`gh workflow run` with the job token).
  - It stops quietly when nothing is running and nothing can start.
  - A push that changes `pipeline_state/state.json` or the committed ratings also starts a run.
  - Every tick, local or cloud, first pulls, so all runners share one committed state.
- **04-kit run 3:** COMPLETED, all gates PASS.
  - Items: 395 RW and 100 DN (deviation 16); practice: 12 RW and 8 DN.
  - Key SHA-256 `288655606e6e…`, practice key `2e5355c1d34a…`, rating guide `d8a51d3d8dca…`.
  - The practice workbooks go to the raters first (docs/HUMAN_VALIDATION_PROTOCOL.md).
- **Quota.** About 6.5 GPU hours remain this week. EXT3 Qwen (re-run, deviation 17) and EXT3 Phi run now. E2 (Qwen2.5-14B) waits for the weekly reset (not before 2026-12-05 00:10 UTC), so it cannot be cut off mid-run.
- **Cloud runner fixed (2026-11-29 08:32Z).** Runs 1–4 failed because kaggle 2.2.5 imports `six` without declaring it, so the CLI could not start in a clean environment. The token was correct (the run-4 annotation showed length 37 and the `KGAT_` prefix). The workflow now installs `six==1.17.0`, and run 5 passed the Kaggle check and is ticking. A failed check now writes a public annotation that gives the token's shape, never the token itself, and the CLI's redacted message, because job logs need a sign-in. The laptop runner is stopped, so the cloud is the only runner.
- **Quota correction (2026-11-29 12:10Z).** The owner's Kaggle quota page shows 12 GPU hours left this week, not the estimated 6.5. E2 is therefore released now; its 10.5-h time guard and the deviation-17 safety net bound it. 05-classical runs on CPU once E2 is done. 06 and the two 05-transformer shards (about 8–9 h together, plus the judge) wait until after the reset (not before 2026-12-05 00:10 UTC), so no run is cut off by the quota.
## D031 — 2026-11-29 — Owner approved the measured-change analysis (deviation 18); 05 waits for a Zenodo timestamp
- **Request.** The owner approved adding X3 after the manipulation check showed L2 changing the text more than L3.
- **Code.** It is implemented in 07 (section 5, `exploratory_change_dose.csv`, gate `exploratory_change_dose_computed`), with a supplementary table in 08. It was dry-run in both §3.5 scenarios.
- **Hold.** As with deviation 15, an independent timestamp comes first: 05-classical, the first detector run, is held until the owner's Zenodo release `v0.3-prescoring`. That release covers deviations 16–18. The other detector runs already wait for the quota reset, and 07 waits for the ratings, so the hold costs no time.
## D032 — 2026-11-29 — Practical guidance mapping fixed before any detector is scored
- **Why.** The owner raised that AI-assisted writing is legitimate and should not be flagged, and asked that the paper give a solution.
- **What.** `paper/PRACTICAL_GUIDANCE_PLAN.md` maps each pre-registered outcome pattern (§7 rows, PE0, H2, PE3, exploratory X3) to the recommendations in the manuscript's Implications section, for filter operators, detector developers and senders. It also fixes three evaluation-practice recommendations that do not depend on the results, and wording rules: no claim beyond the tested scope, exploratory results labelled, and AI-assisted writing never described as suspicious.
- **Effect on analysis.** None. It is fixed before results so that the recommendations follow the data; it will be included in the `v0.3-prescoring` Zenodo snapshot.
## D033 — 2026-11-29 — Deviations 16–18 and D032 timestamped on Zenodo; first detector run released
- **Record.** GitHub release `v0.3-prescoring` (tag at commit 4acfe29, which contains deviations 16–18, D031 and D032) was archived by Zenodo as **10.5281/zenodo.24653349** (same concept DOI 10.5281/zenodo.24627572). It was created on 2026-11-29 at 14:00:45 UTC.
- **Timing.** No detector had been trained or scored. 05-classical was on hold (D031), and 06 and 05-transformers wait for the quota reset.
- **Generation status at this point.** Every 03 run is complete:
  - main: Qwen, Phi via its continuation, OLMo;
  - E1: EXT3 Qwen and Phi;
  - E2: Qwen2.5-14B, COMPLETED with all gates passing, 1.7 h.
- **Action.** 05-classical (CPU session) is released.
## D034 — 2026-11-29 — External pre-results review answered (deviation 19)
- **Input.** A methodological review of the study plan, done without access to scores (overall 77/100, "major revision before final evaluation").
- **Owner decision.** Implement all adoptable recommendations. For the optional extra human work, the owner left the choice to us: an external rater only if someone outside the author team is found; the rejected-output audit is impossible because the rejected texts were never stored.
- **Already in place.** The reviewer could not see these in the plan document:
  - §3.3 decontamination across R1 and R2, with cross-cell link reports;
  - complete-case parents for PE0 and PE1;
  - cluster bootstrap by parent;
  - the exact criterion (a);
  - per-row ID-only predictions;
  - human-validation rates by generator, source and label, with pre-adjudication κ;
  - the attrition model in 08.
- **Adopted.** Deviation 19 (a)–(i): the clustered McNemar correction (a real flaw found by the review), more conservative claim wording, the categorical GEE, the margin rationale and ±1/±2 pp sensitivity, the mitigation floor rule, generator-specific results, sensitivity analyses S1–S6, DN rates by source, and the licence table (Greco24 licence corrected).
- **Not adopted.** A closed model, a new generator family and a new contemporary corpus: these are limitations.
- **Next.** The owner makes the Zenodo release `v0.4-prescoring` before 07 runs. 06 and the 05 transformer shards run after the 5 Dec quota reset, with no change to their code.
## D035 — 2026-11-29 — Deviation 19 timestamped on Zenodo
- **Record.** GitHub release `v0.4-prescoring` (tag at commit 8378765, which contains deviation 19, D034 and their code) was archived by Zenodo as **10.5281/zenodo.24654756** (same concept DOI 10.5281/zenodo.24627572). It was created on 2026-11-29 at 15:04:21 UTC.
- **Timing.** Only 05-classical had run, and its scores are sealed and unseen. No seal has been opened, because 07 has not run.
- **Next.** 06 and the 05 transformer shards start after the quota reset (not before 2026-12-05 00:10 UTC), with no change to their code. 04-score follows the ratings, then 07 and 08.
## D036 — 2026-11-29 — 05-transformers shard a released early
- **Quota.** The owner's quota page shows 10 GPU hours left this week, after E2.
- **Released.** Shard a (D4 and D5 under R1 and R2, 20 models) runs now. It is the lighter shard, well inside the remaining quota.
- **Held.** Shard b (D5 M1/M2/M4/M5) and 06 still wait for the 5 Dec reset. 05 and 06 have no time guard, so a run that met the quota limit would be lost.
- **Nothing changes in the plan.** The models, seeds and sealing are the same; shard a writes its own sealed file, as designed in D019.
## D037 — 2026-11-29 — Available pairs become the primary basis (deviation 20)
- **How it surfaced.** Recomputing precision with the retained sample sizes (the review's request, `docs/PRECISION_PLAN.md`) showed that the complete-case basis keeps only 397 Phi parents, against 1,000 planned.
- **Change.** The primary basis is now every kept output paired with its parent. The complete case is a labelled sensitivity analysis. 08 shows both in the PE0 and PE1/PE2 tables, and only the primary rows in the forest figure.
- **Why it is legitimate now.** No score has been seen, and the change uses more data and less selection without changing any question, margin or decision rule.
- **Next.** The owner makes the Zenodo release `v0.5-prescoring` before 07 runs.
## D038 — 2026-11-29 — Deviation 20 timestamped on Zenodo
- **Record.** GitHub release `v0.5-prescoring` (tag at commit b79242b, which contains deviation 20, D037 and the restored pipeline record) was archived by Zenodo as **10.5281/zenodo.24654993**. It was created on 2026-11-29 at 15:18:51 UTC.
- **Timing.** No seal has been opened. 05-classical is sealed, and 05-transformers-a is queued on Kaggle.
- **The five pre-scoring snapshots:**
  - v0.1-protocol: 10.5281/zenodo.24627573
  - v0.2-extensions: 10.5281/zenodo.24629702
  - v0.3-prescoring: 10.5281/zenodo.24653349
  - v0.4-prescoring: 10.5281/zenodo.24654756
  - v0.5-prescoring: 10.5281/zenodo.24654993
## D039 — 2026-11-29 — Author affiliations and corresponding author
- **Given by the owner:**
  - Md Kishor Morol: 4ELITE Research Lab, LLC, Queens, NY, United States.
  - Tze Hui Liew: Faculty of Information Science and Technology, Multimedia University, Bukit Beruang, Melaka, Malaysia.
  - The corresponding author is **Tze Hui Liew** (thliew@mmu.edu.my).
- **Recorded in:** the manuscript, `CITATION.cff` and `.zenodo.json`; the next Zenodo version carries them.
- **To confirm:** whether the "EliteLab" affiliation of the other four authors (D015) is 4ELITE Research Lab, LLC.
- **Consequence for ethics:**
  - The ethics draft's sentence that no university was involved is withdrawn pending the actual roles.
  - Because the corresponding author is at Multimedia University, its research ethics committee is the natural route for a written exemption or determination. That replaces the D015 plan of asking PLOS about a team without an institution.
## D040 — 2026-11-29 — Kahakashan Ashraf's affiliation and the supervision role
- **Given by the owner:** Kahakashan Ashraf is affiliated with the Department of Computer Science and Engineering, Chittagong University of Engineering and Technology (CUET), Chattogram 4349, Bangladesh, and holds the CRediT role **Supervision**.
- **Manuscript affiliations:** 1 = 4ELITE (to be confirmed for three authors), 2 = CUET, 3 = MMU (the corresponding author).
- **Privacy.** The author's personal contact email is not stored in the repository. Only the corresponding author's email appears in the manuscript.
## D041 — 2026-11-30 — 05-transformers shard b released early
- **Shard a** completed in 5,697 s (1.6 h), all gates PASS, well under the estimate. The scores are sealed.
- **Shard b** (D5 under M1, M2, M4 and M5, 20 models) is released now. At shard a's speed it needs about 2–3 h, against about 8.4 GPU hours left this week.
- **06 still waits** for the reset or a quota check: it has no time guard and no reliable runtime estimate.
## D042 — 2026-11-30 — Nazario 2022 date check (deviation 21)
- **What was checked.** The sentence "collected before ChatGPT" was checked against the raw archive: only the Date headers, with the hash equal to the committed receipt. It is not accurate for 9 of the 142 messages (11 counting the release day, with 1 undated).
- **Action.** The wording is corrected in the manuscript, and the sensitivity analysis S7 is added to 07. Nothing in the locked cells changes, and no score has been seen.
- **How it was found.** Writing the Methods text showed a claim not yet verified against the data. That is why factual statements in the paper are checked against the data before they are kept.

## D043 — 2026-11-30 — Manuscript expansion; surface-format audit of the human cells
- **Manuscript.** The owner judged the draft too short for a journal. Methods now state the estimands as equations and describe screening, training sets, mitigations, cue interventions, sensitivity analyses and sealing; Results report what is already known without test scores (sources, attrition, measured change, validation performance). Figs 2–5 and S1 Fig are drawn by `phishbench/figures.py`; notebook 08 uses the same code and its result figures are renumbered 6–9. Supporting files come from `scripts/make_supporting.py`.
- **Audit finding** (`scripts/check_surface_format.py`, `docs/surface_format.json`; texts only, no score read). All 1,000 EXT-legit-L0 emails are lower-case and tokenised, as distributed in the compilation. No other human test cell is. The kept AI versions (L1–L4) have ordinary casing and spacing.
    - *Consequence:* for case-sensitive detectors (D5 RoBERTa, D6 judge) the L0 versus L1–L4 contrast on EXT combines AI assistance with restored formatting. D1–D3 lower-case their input and ignore punctuation, so they are unaffected.
    - *A fix exists:* lower-casing and spacing every punctuation mark reproduces 95.4% of the parent bodies exactly, and 100% when white space is ignored. The AI versions can therefore be put into the parents' format.
    - *Also affected:* links and addresses in the tokenised text do not match the placeholder patterns, so only telephone numbers were protected in EXT legitimate email; cue intervention I2 changes few EXT originals.
- **Decision (owners, 2026-11-30):** the format-matched analysis is added as deviation 22 (D044).

## D044 — 2026-11-30 — Deviation 22 approved; 05-format released
- **Approved by the owner** ("ok koro"), before 06 has run and before any seal is opened.
- **Run:** `05-format` (21 models). At the speed of shard a, training takes about 1.1 h and scoring is short; about 1.5 GPU hours are expected.
- **Other instruction from the owner:** no unnecessary tables or figures in the manuscript. Tables that only document the procedure move to S4 File; the main text keeps what a reader needs to follow the argument.
- **Figures.** Plots come from code. The study-design diagram is drawn by the team in a browser tool (draw.io) from an editable file. PLOS permits AI assistance in figure preparation when it is disclosed in the figure legend, and requires disclosure of AI use in writing, code and figures (ethical publishing practice page, checked 2026-11-30); the manuscript carries that disclosure.

## D045 — 2026-11-30 — Fig 1 is drawn by code
- **Owner's request:** Fig 1 is made here too, instead of by the team in a browser tool.
- **Done:** `fig_design` in `phishbench/figures.py`. The counts come from `results/`; only the numbers of parents behind PE1 and PE2 (932 and 1,000, deviation 20) are constants, because they depend on private parent lists. An editable SVG copy is kept.
- **Naming.** In the manuscript, D2 now means only the detector (linear SVM). The HarmJ0y corpus is called the in-source corpus. The repository documents keep their older name for it.

## D046 — 2026-11-30 — Affiliations of three authors; practice round 1; deviation 23
- **Affiliations given by the owner:** Dipra Das, Melbourne Institute of Technology, Sydney, New South Wales, Australia; Johora Bibi Juhi, East Delta University, Chattogram 4209, Bangladesh (Computer Science and Engineering); Amit Dasgupta, University of Technology Sydney, Sydney, New South Wales, Australia. They replace the "EliteLab" entry in D015. Recorded in the manuscript, `CITATION.cff` and `.zenodo.json`. Degree names are not part of an affiliation line. Personal contact emails are not stored in the repository.
- **Runs finished:** `05-transformers-b` (20 models) and `05-format` (21 models), all gates PASS, scores sealed.
- **Practice round 1:** returned by both raters; one item excluded as unreadable (a workbook defect). Agreement was low on (c) and DN. Deviation 23: workbook fix and a second practice round.
- **Independence.** Before round 2 the coordinator asks both raters to confirm that their answers and comments are their own and that no AI tool or web search was used, as the guide requires. Round 1 counts nowhere, so nothing is lost if it was not followed there.

## D047 — 2026-11-30 — 06 released early, after hardening
- **Reason:** the owner reports 8 GPU hours left this week, and 06 is the only step that can run (07 waits for the ratings).
- **Hardening before the first run (the scoring rule is unchanged):** logits for the last position only and no cache; a batch that does not fit is split after the exception handler has ended; a non-finite score is computed again for that email alone, and the run fails if any remains; the run stops after validation when its estimated time exceeds 6.5 h.
- **Checked:** a dry run with a small model, an injected out-of-memory event and an injected non-finite score; batched and single scores agree to 1e-7.
- **Affiliations (owner, 2026-11-30):** Das, Juhi and Dasgupta study at the institutions given in D046; 4ELITE is not a second affiliation for them.

## D048 — 2026-12-02 — Practice round 2; a third round before the real rating
- **06 finished** on 2026-11-30 in 4.5 h (estimate 5.1 h; 37 out-of-memory splits, no rescoring); all gates PASS; scores sealed.
- **Round 2** (after the team discussion of round 1; answers in `results/04_human_validation/practice/practice2_ratings.csv`, no text):
    - rater A: every cell filled; the RW label equals the original label in 12 of 12 items;
    - rater B: the DN sheet was left empty; in (b) 9 of 12 answers are "added", although the links, addresses and numbers of most rewrites are unchanged; the RW label equals the original label in 4 of 12;
    - agreement on RW: (a) 7/12, (b) 1/12, (c) 4/12.
- **Action:** a written note for rater B on (a), (b), (c) and the DN sheet, with the round-2 answers set against the reference labels; a third practice round of 20 new items for both raters (`practice3-kit`, seed 2028, no overlap with rounds 1–2, deviation 23).
- **Proposed readiness rule (owners to confirm):** the real workbooks are handed out only after a practice round in which every cell is filled, each rater's RW label equals the original label in at least 10 of 12 items, and the raters agree on (c) in at least 10 of 12. If a rater does not reach it, another author may take the rater's place; this is recorded before the real rating starts.

## D049 — 2026-12-03 — Practice round 3
- **Answers** (no text): `results/04_human_validation/practice/practice3_ratings.csv`. Every cell filled by both raters, and no item text changed.
- **Agreement:** RW (a), (b) and (c) 12/12 each (kappa 1.00); DN 7/8 (kappa 0.75). The RW label equals the original label in 11/12 for each rater.
- **Independence check before the real rating.** The two raters gave identical answers to all 36 RW questions, including the only "unsure" and the only "no/removed". Rater B saved the workbook about 17 hours after rater A, and in round 2 had matched rater A on 4/12 labels. Rater A's comments changed in style from round 1 (short, informal) to round 3 (full analytic sentences). None of this proves dependence: round 3 followed a joint discussion, and it may have been done together. The owner is asked how round 3 was done before the real workbooks are handed out (deviations 9–11 require independent rating and no AI tools).

## D050 — 2026-12-03 — Real workbooks handed out
- **Owner's account of round 3:** after a joint discussion of the errors of rounds 1 and 2, each rater did round 3 separately; the improvement is attributed to that discussion. Accepted; round 3 meets the readiness rule of D048.
- **Handed out:** the corrected workbooks of deviation 23 (395 RW and 100 DN items each, no answers), with a one-page instruction sheet repeating the rules of deviations 9–11: work alone, no discussion until both are done, no AI tools or web search, comments optional, and a signed one-line independence statement on return. SHA-256 (first 16): A 47e257bd8c7cf900, B 959714512eb42e3d.
- **On return:** extract answers (`scripts/human_validation.py extract`), list disagreements, adjudicate, commit; 04-score then runs. Before 07, the owner makes Zenodo `v0.6-prescoring` (deviations 21–23).

## D051 — 2026-12-03 — Deviations 21–23 timestamped on Zenodo
- **Record.** GitHub release `v0.6-prescoring` (tag at commit 247c679, which contains deviations 21–23 and D044–D050) was archived by Zenodo as **10.5281/zenodo.24783153**, created on 2026-12-03 at 12:36:40 UTC.
- **Timing.** Every detector score (05 classical, transformers a and b, format, 06) is sealed; no seal has been opened. The raters have the real workbooks; no real rating has been returned.
- **The six pre-scoring snapshots:** v0.1-protocol 10.5281/zenodo.24627573; v0.2-extensions 10.5281/zenodo.24629702; v0.3-prescoring 10.5281/zenodo.24653349; v0.4-prescoring 10.5281/zenodo.24654756; v0.5-prescoring 10.5281/zenodo.24654993; v0.6-prescoring 10.5281/zenodo.24783153. The next release is v1.0 at submission.

## D052 — 2026-12-08 — Real ratings returned
- **Returned:** rater B on 2026-12-08 06:13 UTC, rater A at 15:22 UTC. Both complete (495 items, every cell valid); no item text changed (six cells of rater B differ only by Excel's `_x000D_` escape of carriage returns).
- **Provenance of rater A's file (owner, 2026-12-08):** rater A wrote the answers on paper in item order, because moving left and right across the sheet was awkward, and then entered them into the workbook with a script; the file was therefore saved by openpyxl, not by Excel. A row-shift check supports the entry for RW: label agreement with rater B is 85–100% in every block of 40 rows of rater A's order, and about 47% if the answers are shifted by one row. The DN entry cannot be checked this way, because rater B answered "yes" to 98 of 100. Rater A is asked to compare a sample of DN rows with the paper notes, and the notes are kept.
- **Agreement before adjudication:** (c) 380/395, kappa 0.93; (a) 379/395, kappa 0.31; (b) 370/395, kappa 0.20; DN 76/100, kappa −0.04 (rater B yes 98, rater A yes 78). Kappa is low where one category dominates; Gwet's AC1 is reported beside it (deviation 9).
- **Next:** 80 disagreements in `results/04_human_validation/ratings/adjudication.csv`; the raters resolve them (coordinator decides what remains), each rater signs the independence statement, then 04-score runs.

## D053 — 2026-12-09 — Adjudication committed; 04-score and 07 released
- **Adjudication** (`results/04_human_validation/ratings/adjudication.csv`): all 80 disagreements resolved; 79 by the two raters together, 1 by the coordinator without the key (RW-006, resolved "unsure"). In one item (RW-256, rater A "legitimate", rater B "unsure") the raters agreed on a third answer, "phishing". The `note` column records who decided. No item text was changed in the adjudication workbook.
- **Owner's instruction (2026-12-09):** commit now. The raters' written independence statements (deviation 10) had not yet been received; the owner collects them and they are recorded here when they arrive.
- **Consequence:** this commit starts 04-score; 07 then opens the sealed scores once, as pre-registered.
- **Independence statements (owner, 2026-12-09):** both raters sent their statements by message after completing the work; the adjudication itself was done by the two raters together in an online session, as the protocol requires. The messages are kept by the owner.

## D054 — 2026-12-09 — 07 run 1 cancelled before completion
- **What happened.** 07 run 1 was pushed at 05:29 UTC (commit 50363ed) and cancelled by the owner at about 05:50 UTC, before it finished.
- **Handling.** The pipeline does not collect a cancelled kernel, so no output of this run is downloaded; its Kaggle log is not to be opened either. 07 is put on hold and is not rerun automatically.
- **To record before any rerun:** whether anyone viewed the live log of run 1 on Kaggle (it prints result tables as it goes), and the reason for cancelling. Under §3.6 every run is reported; the paper states that a first run was cancelled before completion and whether any result was seen.
- **Owner's answer (2026-12-09):** nobody viewed the live log or any output of run 1. The run was cancelled so that further contributions could be fixed before any result is seen.

## D055 — 2026-12-09 — Deviation 24: third model family (Mistral-7B), false-alarm features, test kit
- **Chosen by the owner** before any result: a reusable test kit, an analysis of what drives false alarms (X4), and a third open model family (X5). A paid frontier model was not chosen.
- **Model choice.** Llama-3.1-8B and Gemma-2-9B are gated on Hugging Face (manual approval); Mistral-7B-Instruct-v0.3 is ungated, Apache-2.0 and widely used, and its family differs from every model already in the study. The revision is pinned at first download.
- **Runs:** `03-g3-mistral-7b` (4,000 tasks; at Qwen2.5-7B's speed about 5.6 GPU hours) and `05-gen3` (well under an hour). 06 is not rerun: X5 uses D2 and D5 only.
- **Order:** 03-g3 → 05-gen3 → Zenodo `v0.7-prescoring` (deviation 24) → 07 run 2 → 08.

## D056 — 2026-12-09 — Deviation 24 timestamped on Zenodo
- **Record.** GitHub release `v0.7-prescoring` (tag at commit 6692869, which contains deviation 24, D054–D055 and the pushed 03-g3 notebook) was archived by Zenodo as **10.5281/zenodo.24995763**, created on 2026-12-09 at 06:11:32 UTC.
- **Timing.** No result has been seen: 07 run 1 was cancelled unseen (D054); 03-g3 is running; 05-gen3 and 07 run 2 follow.
- **Snapshots:** v0.1 24627573, v0.2 24629702, v0.3 24653349, v0.4 24654756, v0.5 24654993, v0.6 24783153, v0.7 24995763 (all 10.5281/zenodo.*). Next: v1.0 at submission.

## D057 — 2026-12-09 — Human check of the Mistral-7B outputs (X5), fixed before the outputs exist
- **Decided by the owner** before 03-g3 has finished and before any result: the two raters rate a sample of the Mistral-7B outputs, like the main human validation.
- **Sample:** 100 L3 rewrites and 25 L4 composed emails of EXT legitimate parents, drawn with a fixed seed (2026) from the outputs that pass the §3.4 filters; parents disjoint between the two parts where possible. Both raters get the same 125 items in their own seeded order, with opaque item IDs and the key kept private, as in deviations 9–11.
- **Why 100 rewrites:** with 50, a single changed label would put the lower bound of the 95% Wilson interval below 90% (49/50: 89.5%); with 100, 99/100 gives 94.6–99.8%, close to the main generators (Qwen2.5-7B 196/198: 96.4–99.7%).
- **Questions, rules and adjudication:** as in the main validation (rating guide unchanged), with the independence statement on return.
- **Role:** descriptive only. Label preservation, intent and security-element rates and DN plausibility are reported with Wilson intervals beside X5; no decision of 07 depends on them, and X5 stays exploratory whatever the result.


## D058 — 2026-12-09 — G3 (Mistral-7B) run 1 failed without output; rerun unchanged
- **What happened.** 03-g3-mistral-7b run 1 (pushed 06:07 UTC, code 47e2b74) stopped with Kaggle status ERROR after 9,163 s. The log shows normal progress to batch 81 of 179 (2,567 of 4,000 tasks) and no Python error or traceback; the kernel wrote no output (0 B), because the notebook writes its files only after generation. The cause is not known; the owner's GPU quota was not exhausted (27 h left on 9 December).
- **What was seen.** Only the progress log (counts and throughput). No generated text, filter result or score exists or was viewed.
- **Handling.** Run 2 uses the same notebook and the same code (no change under `phishbench/` or `scripts/` since 47e2b74). It is not a continuation (deviation 14), because run 1 left no partial outputs. 05-gen3 waits for run 2. Run 1 is reported as a technical failure.

## D059 — 2026-12-10 — G3 run 2 complete; Mistral-7B human check kit drawn (D057)
- **G3 run 2.** 03-g3-mistral-7b completed (runtime 30,629 s, all gates pass). Kept of 1,000 requested: L1 940, L2 773, L3 581, L4 998. The main exclusion at L3 is changed placeholders (317). 05-gen3 completed with all gates pass (634.8 s).
- **Kit.** `scripts/human_validation.py g3-kit` drew, exactly as fixed in D057, 100 kept L3 rewrites (of 581) and 25 kept L4 compositions (of 998) of EXT legitimate parents, seed 2026; no DN parent is also an RW parent. Item IDs are G3-RW-nnn and G3-DN-nnn, so the answers are extracted to `results/04_human_validation/g3_check/ratings/` and never mix with the main ratings. The text-free sample summary and the kit manifest (item digest, key and workbook hashes, input hashes, rating-guide hash) are in `results/04_human_validation/g3_check/`; the key and the workbooks stay private.
- **Nobody has read any Mistral output.** The kit was built and checked by script (counts, item IDs, no formula cells, different order per rater) without opening the email text.

## D060 — 2026-12-17 — 07 run 2 started
- **Owner's instruction (2026-12-17):** run 07.
- **Inputs:** all sealed runs complete (05-classical, 05-transformers-a/-b, 05-format, 05-gen3, 06), 04-score decisions applied, deviation 24 timestamped (Zenodo v0.7-prescoring, D056). Code under `phishbench/` and `scripts/` changed since the 07 dry runs only in the human-validation helpers (`phishbench/human_validation.py`, `scripts/human_validation.py`), which 07 does not call; 07 reads the committed `results/04_human_validation/score/decisions.json`.
- **Run 1:** cancelled before completion and unseen (D054); reported in the paper.

## D061 — 2026-12-17 — 08 audit: Study 1 files restored to their original bytes
- **What happened.** 08 run 1 failed one gate, `result_files_match_manifests`: 55 manifest entries (31 files, all in `results/02_study1`, the exploratory Study 1) did not match their recorded SHA-256. Every file of the confirmatory study (01, 03-07) matched.
- **Cause.** The Study 1 notebooks wrote CSV files with CRLF line endings, and the manifests hash those bytes; the commit of 26 November 2026 (f36cbed) stored them with LF line endings. With CRLF restored, all 55 hashes match exactly, so no value, row or column differs.
- **Handling.** The 31 files were rewritten with their original CRLF bytes (`.gitattributes` keeps `results/**` byte-exact) and 08 is run again unchanged.
- **08 run 2 (same day).** All result files matched; one gate failed, `notebooks_rebuild_identically`, only for the step `08` itself: after run 1, its own notebook is committed under `kaggle_kernels/08`, and the audit had no builder mapping for it. The mapping `08 -> build_08.py` was added; a local check rebuilt the committed 08 notebook byte-identically at its pinned commit. 08 is run a third time.

## D062 — 2026-12-17 — 08 run 4: figure layout only
- **What:** in Fig 6 the point labels of mitigations overlapped (M1/M2, M4/M5); they are replaced by one colour and marker per mitigation and a legend below the panels, and the axis label is shortened. In Fig 7 the legend covered data; it moves below the panels with plain names (Enron original, Composed, generator).
- **Why:** readability for the journal. No number, table or statistical code changes; the plotting code reads the same committed 07 files.
- **Run:** 08 is run again from the new commit; its gates must pass as before.

## D063 — 2026-12-18 — Manuscript check after the results: deviation 25 and corrections
- **Omitted metrics.** AUPRC, Brier, ECE and risk–coverage were registered but not computed by 07; they are now computed from its committed scores (`results/07b_secondary_metrics/`, deviation 25), after the results were seen.
- **Mitigations.** The registered per-cell rates show that M5 passes PE3 for D5 only through composed email and raises false alarms on human and rewritten external email. The first draft of the Discussion recommended M5; the text now reports the rates by kind of email and does not recommend it.
- **Corrections to the draft.** Two intervals of D6 were 90% but labelled 95%; one recall bound (92.4%), two cue effects and the direction of the footer effect for D1 were corrected.
- **S8 File** is built by `scripts/make_s8_file.py` from committed CSV files.

## D064 — 2026-12-18 — Newer detectors D7–D9 (deviation 26)
- **Owner decision.** Add recent detectors and an LLM trained for phishing detection, and move the table of all detectors into the paper.
- **Steps.** `05-modern` (D7 DeBERTa-v3-base, D8 ModernBERT-base) and `05-llm` (D9 Granite-3.1-8B with QLoRA) are new parts of notebook 05. 07 is not run again; `scripts/detector_comparison.py` evaluates the sealed scores and writes `results/07c_detector_comparison/`.
- **Order.** The settings, the analysis script and the reporting rule are committed before the first training run. Both notebooks try each model on 32 rows first, so a technical failure shows early.
- **Check.** The script reproduces 16 published values of D2 and D5 (PE1, PE2 and their format-matched versions) exactly.

## D065 — 2026-12-18 — Second zero-shot judge D10, gpt-oss-20b (deviation 27)
- **Owner decision.** Run gpt-oss-20b, an open-weight model, on Kaggle as a second zero-shot judge. No paid service is used, and no email leaves the Kaggle session.
- **Steps.** `06-gptoss` is a new part of notebook 06; the notebook of D6 stays byte-identical. The step waits until one of the two GPU runs of D064 ends. `scripts/detector_comparison.py` reads its sealed scores together with those of D7–D9.
- **Order.** Deviation 27, the settings and the analysis script are committed before the run.

## D066 — 2026-12-18 — 06-gptoss run 1 failed before any scoring; rerun with a corrected request header
- **What happened.** Run 1 stopped while the model was being loaded, before any email was scored. The `kernels` package checks on the Hugging Face Hub that the publisher of the MXFP4 code is trusted. With telemetry off, version 0.17.2 sends a malformed User-Agent header, so the request failed and the check could not run.
- **Fix.** The notebook sets a generic origin ("kaggle") in the header. The publisher check stays on (the Hub lists `kernels-community` as a trusted kernel publisher), and telemetry stays off. No setting of deviation 27 changes.
- **What had been seen.** The results of D7 and D8 were opened on the same day, before run 2. No score of D9 or D10 exists outside Kaggle or was seen.

## D067 — 2026-12-18 — 06-gptoss run 2 failed before any scoring; rerun with the chat template
- **What happened.** Run 2 loaded the model, but stopped at the first prompt: the model keeps its chat template in a separate file (`chat_template.jinja`), which the list of files to download left out. No email was scored.
- **Fix.** The file is added to the list. The prompt format was then checked with the tokenizer alone. No setting of deviation 27 changes.

## D068 — 2026-12-18 — Threshold set on local human email (deviation 28)
- **Owner decision.** Test the paper's main recommendation with the existing scores: how far does a threshold set on local human email repair the false alarms?
- **Order.** Deviation 28, the script and the reading rule are committed before the first value is computed. Only a self-test of the threshold rule on random numbers was run.
- **Result.** With 200 local human emails, false alarms on human and rewritten Enron email fall to about 5-9% for D2 and D5, but 45% and 59% of composed emails are still flagged, and recall falls by up to 3.5 and 7.2 points. By the rule fixed in advance this is not sufficient for Enron email; for Apache it is sufficient for human and rewritten email only. Reported in the paper as exploratory.

## D069 — 2026-12-18 — 06-gptoss run 3 stopped by its time limit; a faster computation of the same model
- **What happened.** Run 3 scored only the validation emails (3,135 s for 304 emails). The estimate for the test cells was 35.4 hours, above the 9-hour limit, so the notebook stopped before any test email was scored. It printed no validation metric.
- **Cause.** The reference kernel computes in bf16, which the T4 GPU can only emulate. The same kernel does not compile in fp16 on a T4 (checked with invented texts).
- **Change.** `phishbench/gptoss_experts.py` computes the expert layers in plain PyTorch. The released MXFP4 weights are unpacked exactly (a test shows equality with the official conversion), multiplied in fp16, and the rest of the model runs in fp32. The model, its weights, the prompt, the email window, the score, the cells and the thresholds of deviation 27 stay the same.
- **Attention in blocks.** In fp32, the attention of two long texts does not fit in the memory of a T4. The same formula is computed for a block of positions at a time (a test shows equality with the full formula). This was added before any comparison with the reference; the acceptance rule below did not change.
- **Acceptance rule, fixed before the comparison.** On 12 invented texts (no study email), the new computation must give finite values, the same label for every text, and a logit difference within 0.5 of the reference computation for every text. Otherwise it is not used.
- **Result of the comparison: the rule is not met.** All values were finite. The largest logit difference was 1.06 (limit 0.5), 4 of the 12 texts were above the limit, and one text close to zero changed its label (0.518 against -0.001). So the new computation is not used, and no study email was scored with it. The new computation uses fp32 and fp16 and the reference uses bf16, but the cause of the difference has not been tested.

## D070 — 2026-12-18 — Second check of the faster gpt-oss computation, with a new rule (owner approved)
- **Why.** The first rule (D069) was not met. It compared fp32 with a bf16 reference, so it cannot tell a coding error from a difference in number precision.
- **Check.** The same 12 invented texts are scored by the expert, attention and decoder code of the transformers library itself (5.20.2), in fp32, with the weights unpacked by the library. No study email is used.
- **New rule, written before this check was run but after the first rule had failed.** For every text: finite values, the same label, and a logit difference of at most 0.1 between the faster computation and the library code in fp32. If it is met, D10 runs with the faster computation. If not, D10 is dropped.
- **For information only, not part of the rule.** The library code is also run in bf16, to see how far bf16 alone moves the scores.
- **Reporting.** If D10 runs, the paper says that the first rule was not met and that the rule was changed afterwards.
- **Result: the rule is not met, so D10 is dropped.** All values were finite and all 12 labels were the same, but one text differed by 0.219 (limit 0.1). The other 11 differed by at most 0.034. The cause of the one larger difference was not looked for, because the rule allows no further attempt.
- **For information.** The library code in bf16 differed from the same code in fp32 by up to 1.04, and one label changed. So the number precision alone moves the scores of this model by about as much as the difference seen in D069.
- **State.** D10 scored no test email. Run 3 scored the 304 validation emails, but no metric was printed and no score was opened. The step `06-gptoss` stays "failed" and is not started again. The code stays in the repository for the record.

## D071 — 2026-12-18 — Results of D9 (deviation 26) opened and added to the paper
- **Run.** 05-llm finished with every gate passed. The hashes of the three score files match the committed seal. `detector_comparison.py` and `local_threshold.py` ran again with D9; every earlier row is unchanged.
- **Result.** Composition raised the false alarms of D9 by 3.8 points only (10.8 with the format held equal), far less than for the other trained detectors. D9 still flagged 40.4% of the human Enron emails. The three seeds differed widely (20.7% to 46.4% of the composed emails).
- **Change in the paper.** The sentence that the composition effect does not depend on the choice of trained detector was no longer true and now names the seven classifiers that showed it. D9 is in Table 12, the Results, Discussion, Limitations, Conclusion and Abstract. No confirmatory result or claim changed.

## D072 — 2026-12-18 — One combined detector (deviation 29, owner approved): the success rule is not met
- **Order.** Rules and script were committed first (d6636fd), then the script was run once. D5 and D6 alone repeat the 126 values of deviation 28.
- **Result.** On Enron email the combined detector flagged at most 5.0% at every level (composed 4.1%; D5 at its fixed threshold 98.0%). Recall fell by 3.6 points on modern phishing and 2.1 points on AI-rewritten phishing. The limit was 2 points, so the rule is not met.
- **Consequence.** No second combination is tried. The result is reported in the paper as exploratory, with the missed limit stated in the abstract. The second step that was planned for a success (a test on new email) was not started.

## D073 — 2026-12-18 — Pre-submission review answered (deviation 30): checks run and paper revised
- **Order.** Rules and script were committed first (3dbeaf4). The first run stopped with an index error, because the same sample IDs also occur in the in-source cells. The cell filter was corrected and the script ran through. The published values (D5 at L0, number of PE1 pairs) were reproduced.
- **One addition after the results.** The description of text features (R3) was extended to the legitimate emails of LLMGen and Greco24, to describe what these corpora contain. All other output files were unchanged.
- **Threshold.** τ5 under R1 rests on 143 emails. Over resampled validation sets, the false-positive rate on human Enron email ranges from 15% to 72% (D2) and 21% to 65% (D5). The effects of rewriting and composition keep their direction at every target rate from 1% to 20%.
- **Composed email.** The effect remains for emails judged plausible, for emails of similar length and for emails without unfilled slots. The paper now calls it the effect of replacing an email by one composed from the same subject, not the effect of AI authorship.
- **Excluded rewrites.** Exclusion was not random. Re-weighting to all 1,000 parents changes PE1 by at most 0.3 points.
- **Corrections.** (1) Greco24 was scored but not reported in the main text; it is now (98% to 100% of its legitimate emails are flagged by D2 and D5). (2) The sentence that named the similarity filter as a likely reason for the order of L2 and L3 was wrong and is replaced: the filter removed no more rewritten than polished emails.
- **Paper.** Source shift is now reported before the AI effects. The mitigations are described as conditional, with false alarms on human external email beside the criteria. H0 is renamed HD. Six references now point to the published version instead of the preprint.
- **Not solvable with existing data.** Present-day company email and raters from outside the study. Both are stated as limitations.

## D074 — 2026-12-18 — Two raters from outside the study for the composed emails (owner approved; rules fixed before any answer)
- **Why.** The two raters of the main validation are authors, and they agreed weakly on composed emails. A reviewer suggested independent raters.
- **What.** Two people who are not authors rate the same 100 composed emails with the same question and the same yes/no definitions. They work alone and without AI tools. The instructions do not mention detectors or any expected result. The emails have new item IDs, because the old IDs and the authors' answers are public here; the ID map stays private. Each rater has a different order. There is no practice round, and their disagreements are not adjudicated.
- **Reported whatever they show.** Each rater's plausible share by generator with a Wilson interval; raw agreement, kappa and AC1; the share plausible for both; and the false-alarm rate of D2 and D5 on the emails that both call plausible. Script: `scripts/outside_ratings.py`, written and tested with made-up answers first.
- **Use.** Descriptive. The authors' ratings stay the pre-registered ones, and no endpoint, claim or decision changes. When the ratings arrive, this becomes the next deviation and enters the paper. If no raters are found, nothing is reported except the limitation that is already stated.
- **Thanks and ethics.** Rating alone does not meet the authorship criteria; the raters are thanked by name only if they agree. Any payment is stated in the paper. The ethics committee is told that two people outside the author team rate text.
- **Reviewer 1, second check.** Four remaining points were added to the paper: how the three external sources differ, why Greco24 is not in the mitigation criteria, PE1 and PE2 for each generator in Table 9, and the privacy safeguards.

## D075 — 2026-12-18 — Second pre-submission review answered (deviation 31): test checked, estimands and scope made explicit
- **Order.** The correction, the rules and the script were committed first (74d5607). The script then ran once, and its built-in checks reproduced the published PE1, PE2 and PE3 (a) differences.
- **Error found.** The protocol and the paper named the clustered McNemar test of Durkalski et al. (2003). The code computes the statistic of Obuchowski (1998) without the factor (K - 1)/K. The description is corrected in the paper, in `phishbench/stats.py` and in the protocol; the computation was never changed.
- **The test is valid by the rule set in advance.** Its type I error was 4.7% to 5.5% in the 18 simulated settings (limit 4% to 6%). A test that ignores the clusters gave 9% to 11%.
- **One of 44 decisions depends on the test.** D5, proofreading, format held equal: a decrease of 1.5 points (Holm p = 0.034 with the registered test, 0.057 with the computed one). By the rule, the paper reports a small decrease. It is not a primary comparison.
- **Weighting.** With equal weight for each generator or each parent, PE1 is 8.4 or 7.2 points for D2 and 15.8 or 14.9 for D5; PE2 changes by at most 0.1 points. D5 with the format held equal stays inconclusive with respect to the 3-point margin (3.5; 4.4; 2.5).
- **Another correction.** The text gave the increase after proofreading as 2.6 (D2) and 10.3 points (D5). These were differences between two rates over different emails. The paired differences are 1.6 and 9.9 points, and the paper now gives them.
- **Paper.** New Table 1 (deviations by timing), so every later table number is one higher; a full decision table (Table 7); fixed terms for AI-edited, AI-composed and AI-written email; number of emails in the notes of the result tables; L4 called a subject-conditioned replacement; related work ordered by three questions; a paragraph on what can be checked and repeated; shorter implications and grouped limitations. No endpoint, claim or published value changes.

## D076 — 2026-12-19 — Third pre-submission review (from an AI system) answered (deviation 32): joint intervals added
- **Order.** Rules and script were committed first (7e43799). The first start of the script ended without writing any file; it was started again unchanged and ran through. It reproduces the published decisions at L0 and the published PE1 values.
- **Threshold and test emails resampled together.** PE1: 4.9 to 9.8 points for D2 and 10.8 to 18.8 for D5 (90%). PE2: 27.9 to 64.1 and 33.1 to 70.5 (95%). No joint interval of PE1 or PE2 includes zero, so by the rule the statement on the direction in the abstract stays. The false-positive rate on human Enron email itself is very uncertain (14% to 70% and 20% to 65%).
- **Mitigations on external human email.** Neither M2 nor M5 for D5 stays within 2 points on all three external sources; M4 for D5 and M1, M2 and M4 for D2 do, but they failed the registered criteria. Which mitigations pass PE3 is unchanged.
- **Plausible composed emails.** PE2 is 46.7 (D2) and 40.0 points (D5) on the 45 emails judged plausible.
- **Text.** Table 10 now shows the baseline of the pairs (43.0% and 53.6% for PE1) and the joint intervals; test statistics of PE1; what the clustered test assumes; phishing shares named as assumed scenarios; primary and descriptive tables labelled.
- **No change needed.** Several comments asked for statements that the paper already makes (L4 is a replacement, the trend is not a dose-response curve, the format-matched D5 result is inconclusive, terms defined once, what can be repeated). The review had no access to the supporting files or the repository.
- **Numbering.** The ratings of the two outside raters (D074), if they arrive, become deviation 33.

## D077 — 2026-12-19 — Size of the validation set compared with other studies; two missing references added
- **Why.** The owner asked whether other studies set a threshold on as few as 143 legitimate emails.
- **Found.** CyberCane (arXiv 2604.23563) uses 240 to 409 and ConformalGuard (arXiv 2610.14365) about 2,000; the second recommends at least 1,000. Our 143 is fewer. Neither study tests AI-assisted legitimate email.
- **Paper.** Both are now cited in Related work and in the Limitations, which state this comparison. CyberCane was in our literature notes but not in the paper. The joint intervals under R2, whose threshold rests on 743 legitimate emails, are now in the main text; both conclusions hold there. No new analysis and no changed value.

## D078 — 2026-12-19 — Positioning against the newest studies; contributions stated; no new solution in this paper
- **Why.** The owner asked for a stronger position against recent work, a clearer reason for the study, and a decision on whether a solution belongs in this paper.
- **Search.** Repeated on 2026-12-19 (web, Crossref, arXiv, Research Square). Closest work found: Paul et al., Research Square preprint 10.21203/rs.3.rs-11841610/v1, posted 2026-12-10. It also measures false alarms on AI-generated and AI-edited legitimate email. The paper therefore makes no claim to be the first.
- **What is different here.** (1) The unmitigated detectors saw no email labelled as AI-written; in that study every AI-written training email was phishing. (2) Each AI version is tested against its own original, on a source not used in training. (3) The text format is held equal. (4) Mitigations are also checked on human email from other sources; M5, the closest to the remedy of that study, raised false alarms there.
- **Training data checked.** By the fields of the in-source corpus, all 1,418 R1 training emails are human originals; 105 (58 legitimate, 47 phishing) carry the year 2024 or 2025 and could contain unlabelled AI writing. The paper says so.
- **Correction.** The paper said that CyberCane does not test AI-assisted legitimate email. Its newer corpus mixes human- and LLM-written email; the text now says that it does not compare AI versions with their originals.
- **Paper.** New reason-for-the-study paragraph, related-work part on AI-assisted legitimate email, four gaps, list of five contributions, Discussion part with Table 17 (last table, so no other number changes), and five new references (paul2026confounding, ge2026spamrewrites, liu2025pimref, bibi2026edgeguard, saha2025polished; opara2025stylometry now also for its webmail test). No result or claim of the study changes and no analysis was run.
- **Solution.** Not extended here. M2 (met the registered criteria for D5) and the exploratory combined detector stay as they are. Tuning a detector further on the same test emails would be circular. A confirmatory test on present-day email is a separate study with its own protocol.

## D079 — 19 Dec 2026 — Shortening of the manuscript wording

- **Why.** The owner found the paper long and repetitive.
- **What.** About 600 words of wording were cut in the Introduction, related work, Methods, Results and Discussion (repeated sentences, restated set-up, long lists). The text is formal and plain.
- **Checked.** No number, result, claim, table, figure or reference was changed or added by this edit; each rewritten passage was checked for new numbers (none). The paper still compiles to 42 pages with no errors.
- **Open.** A larger cut needs a content decision (moving exploratory analyses to supporting files), which is left to the owner.

## D080 — 2026-12-21 — Ratings of the two outside raters received and reported (deviation 33)

- **Received.** Both completed all 100 items, with the email texts unchanged, and declared that they rated alone without AI tools. The files were shared through separate Drive links and came back re-saved (.xlsm). One rater is a relative of an author; the paper says so.
- **Result.** Plausible: 75 and 71 of 100, 70 for both (authors: 87). Agreement 94%, kappa 0.85. Phi-3.5-mini 48% plausible to both, Qwen2.5-7B 92%.
- **Open.** The written ethics determination must cover the two raters.

## D081 — 2026-12-21 — Author list changed (owner decision)

- Tze Hui Liew is no longer on the author list or in the release metadata. The corresponding author is not yet named; a placeholder for one new author is in the manuscript.
- **Open.** Tell the removed author and keep the reply; assign CRediT roles; ethics determination is being arranged by Md Kishor Morol.

## D082 — 2026-12-21 — CRediT roles assigned; five authors

- The owner states that the removed author did no work on the study. No new author is added; the placeholder is removed.
- CRediT roles as in `paper/ETHICS_AND_DECLARATIONS.md`; each author still confirms them. Corresponding author not yet named.

## D083 — 2026-12-21 — CRediT roles completed; data contact marked

- Roles added as given by the owner (data curation, formal analysis, visualization, methodology, resources). Each author still confirms them.
- The data contact is planned at 4ELITE Research Lab (not an author); a placeholder is in the manuscript's Data availability section.

## D084 — 2026-12-21 — Positioning table moved up; hypotheses written as prose (owner request)

- The table comparing this study with earlier ones moved from the Discussion to Related work and is now Table 1; every later table number is one higher.
- The labelled list of hypotheses became two paragraphs (three questions, then the registered hypotheses with the same labels). No hypothesis, endpoint or result changes.

## D085 — 2026-12-21 — Deviations table moved out of the manuscript (owner)

- The table that grouped the deviations is removed; the text gives the grouping and S1 Table lists every deviation. The count of post-result deviations in the text is corrected to 25-33.

## D086 — 2026-12-21 — Two tables written as text, two tables merged (owner)

- The quality-filter table and the interpretation table are now text in Methods; the two local-threshold tables are one table. Same rules and values; 13 tables remain.

## D087 — 2026-12-21 — Manuscript shortened; repetition removed (owner request)

- Full read of the manuscript. Repeated statements, long justifications and repeated summaries were cut or shortened, mainly in Related work, Methods and Discussion (41 to 39 pages). No result, number, claim or deviation changes.
- "Checks added before submission" is now "Further checks"; "What building the test already shows" is now "Lessons for study design".

## D088 — 2026-12-21 — Pre-submission review comments (owner)

- Conclusion: restored three limits cut in D087 (format-matched values reported per detector, composed emails differ in more than authorship, results conditional on threshold and quality filters).
- Abstract names the quality filters. Limitations note that pooled phishing recall rests mostly on LLMGen. Data availability now matches Methods on which generated texts are not released.
- No result, number or claim changes.

## D089 — 2026-12-23 — Automatic pre-submission review checked against code and results (owner)

- About 130 comments were checked. Most came from equations, minus signs and references that the tool could not read, or asked for detail that is in the repository. The claim that prompts name the label is wrong (prompts in phishbench/generation.py do not).
- Changes: language tool named; categorical-level model of PE0 reported in Results; three statements softened. No result or claim changes.

## D090 — 2026-12-23 — Second automatic review checked (owner)

- Second LeapSpace pass, partly on the version before D089. Equation, minus-sign and reference artefacts and requests for detail kept in the repository were not taken up; the kappa target of 0.6 matches the pre-registration.
- Nine statements narrowed (HD reading, M6 threshold trade-off, field claim on equivalence tests, exploratory and interpretive wording). No result or claim changes.

## D091 — 2026-12-23 — Fig 1 redrawn in Figma (owner choice)

- Fig 1 now follows one invented email through the four levels of AI assistance to the detectors, with the D2 and D5 flag rates per level from Table 14 (tau5, R1). The figure and legend say the email is invented. The owner chose this layout from several drafts.
- Drawn in Figma from an SVG and exported at 4x; make_data_figures.py no longer overwrites Fig 1 unless run with --fig1. The PE0 label in the older code layout reads "PE0: trend". No result changes.

## D092 — 2026-12-23 — Fig 1 at print size; AI-use statement as in Overleaf (owner)

- Fig 1 was redrawn at print size so that all text is 8–9 pt Arial (PLOS requires 8–12 pt Arial, Times or Symbol); the text block under the diagram moved to the legend. Same content and rates as D091.
- The Use of AI tools paragraph now matches the owner's Overleaf version. The Fig 1 legend states that its layout and example email were made with an AI assistant. One sentence in Related work reads "transfer unevenly" instead of "transfer poorly".

## D093 — 2026-12-23 — Paul et al. statements checked against their full text (owner)

- All statements about Paul et al. were checked against the full preprint PDF. Training data, the 91–97% and 1.1–1.7% rates, the recall loss against their 1.0-point limit, the 0.63% and 2.61% rates on SpamAssassin and CEAS-08, the source of the edited emails, the lowercase/no-punctuation check and the exploratory status of the edited-email part all match.
- One number changed: their unedited human emails from the training corpus were flagged at up to 2.08% (their Table 28) but up to 2.59% in their Table 13, so "at most 2.1%" now reads "at most 2.6%".

## D094 — 2026-12-23 — Paper shortened; S9 File added (owner)

- The owner judged the 40-page draft too long. After a comparison with six related papers (two in PLOS ONE), the main text was cut from about 19,100 to 15,400 words (40 to 35 pages). No result, number, citation, deviation or claim was removed; text that repeated table values was cut, and detail moved to supporting information.
- New S9 File (further methods and results): the full methods of the exploratory and post hoc analyses, the clustered McNemar comparison and its simulation, the claims fixed in advance, rater agreement, and the full secondary, exploratory and sensitivity results. The main text keeps a short summary of each and points to S9 File.
- The detector settings (old Table 4) are now Table K in S4 File, and the cue-intervention figure (old Fig 7) is S3 Fig. Main tables are renumbered (Tables 1–12); S2 File and `paper/REFORMS_CHECKLIST.md` cite the new numbers. The re-rating of the Mistral-7B sample stays stated in the main text.

## D095 — 2026-12-24 — Third shortening pass (owner)

- The owner asked to continue the shortening of D094. The main text was cut from about 15,400 to 14,300 words (35 to 34 pages), mainly in Materials and methods, Results and Discussion; the Introduction and Related work are unchanged.
- No result, citation, deviation or claim was removed. Text that repeated values given in a main table (Tables 6–10) was cut, the opening "Summary of findings" of the Discussion was dropped because the Conclusion states the same, and two passages that said the same thing twice (the human-validation rule; the Enron screening counts) were merged.
- Moved to S9 File: details of the surface-format audit, the attrition counts of Phi-3.5-mini, the transformer optimiser settings, a note on the clustered McNemar statistic, and the equal-weight values of D5's format-matched rewriting effect. Table 4 now states that M6 sets a threshold for each target cell.

## D096 — 2026-12-24 — Gaps found in a full read, fixed (owner)

- A full read of the manuscript found no numerical or logical error. The owner approved ten small fixes:
  - Table 3 named an undefined cell "E2"; it now names the Apache emails and the 400 Enron emails of X2.
  - The Fig 1 caption cited Table 7 before Table 2 was cited; it now points to Results, so tables are cited in order.
  - The sensitivity analyses S1–S7 could be read as supporting files; the text now says "sensitivity analysis S4" and so on, in main.tex and S9 File.
  - The ranges of resampled false-positive rates (15–72% and 21–65%, and two in S9 File) are the middle 95% of the resamples; the text now says so.
  - The abstract now says that the local threshold cost recall (299 words).
  - Study 1: its notebooks and results are in the repository (`results/02_study1`).
  - Why the lower-cased Enron compilation was kept: the format was found after generation (D043), so the source stayed and the format-matched analysis was added (deviation 22).
  - The Introduction no longer calls the paired comparison "missing"; it says this study makes it on the same emails.
  - The third provider of in-source rewrites is named as the corpus labels it ("randomapi").
- Not fixed: the statsmodels version is not recorded anywhere in the repository.

## D097 — 2026-12-24 — statsmodels version recorded (owner)

- The owner asked for the statsmodels version, which D096 could not find in the repository. A one-off private CPU kernel, `zz-statsmodels-probe`, ran with the pinned image (digest `fc720c15…`, no internet) and read the package versions: statsmodels 0.15.0, with Python, scikit-learn, transformers and torch as already reported. Notebooks 07 and 08 install nothing over the image, so this is the version behind the GEE models.
- The manuscript now reads "statsmodels 0.15.0". The output is in `results/00_environment/statsmodels_probe.json`.

## D098 — 2026-12-24 — Reproducibility check of the whole repository; README and release metadata brought up to date

- **Why.** Before submission, the owner asked whether every result can be reproduced and whether the repository, Overleaf and the archive agree.
- **Checked, all passed.** (1) Git clean and equal to GitHub; the repository is public. (2) Notebook 08's audit: 150 files of 21 manifests match their hashes, one image digest. (3) All 24 committed notebooks, including 05-modern, 05-llm, 06-gptoss and 08, rebuild byte for byte from their pinned commits (same logic as 08, run locally). (4) The seven analyses added after the results (07b to 07h) were run again on a fresh worktree (Python 3.13.3, pandas 3.1.1, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0; 07c and 07d with the D7 to D9 score files, 07f with the private outputs): every output identical byte for byte, except a few average-precision values in `07b/pair_metrics.csv` and one in `07f/r5_ai_written_corpora.csv`, which differ in the sixth decimal place; no printed value changes. (5) `make_supporting.py`, `make_data_figures.py` and `make_s8_file.py` reproduce S1 Table, S2 to S7 Files, Figs 2 and 3, S1 and S2 Fig, and every value of all 43 sheets of S8 File. (6) Every decimal number in the manuscript and in S9 File was found in a committed result file. (7) Unit tests: 83 run; the one error is a symlink test that needs symlink rights on Windows (it passes on the Linux runner). (8) All Overleaf text files equal the repository.
- **Fixed.** Overleaf held the S1 Table and S8 File of 19 December, without deviation 33; both were replaced by the current files. The README described the state of 28 November and had no reproduction guide; it now gives the status, a repository map, the three levels of reproduction, the Zenodo versions and the check above. `paper/README.md` and `paper/DATA_AVAILABILITY_STATEMENT.md` were updated (the latter claimed per-email scores for every detector; D7 to D9 have aggregated results and score-file hashes only, as the manuscript says). `.zenodo.json` and `CITATION.cff` carry the final title.
- **Noted.** Figs 2 and 3 and S1 and S2 Fig on Overleaf are notebook 08's files (pinned image, same code); `paper/figures/` holds the local drawings of the same code. Both show the same data.
- **Open.** (a) Zenodo's newest version is still v0.7-prescoring, so the results are not yet archived there; the owner creates the GitHub release v1.0 at submission, and its version DOI goes into the data availability statement. (b) The per-email scores of D7 to D9 are not public, so those numbers cannot be recomputed from the repository alone (closed by D099). (c) Non-author data contact. *Correction (D099):* the outside raters' answers already use the public item IDs, so their rates by generator can be recomputed without any private map.

## D099 — 2026-12-24 — D7 to D9 scores made public; gpt-oss check log saved; two leftovers removed (owner)

- **Owner decision.** Do everything left from D098 except the three owner items (non-author data contact, ethics determination, corresponding author).
- **D7 to D9 scores.** The 23 sealed score files (D7 and D8: `results/05_training/modern/scores/`, 20 files; D9: `results/05_training/llm/scores/`, 3 files; 7 MB) are now in the repository. They hold model ID, cell, sample ID and score only, no text, like the D1 to D6 file of 07 (D009). Every file's SHA-256 equals its seal manifest, written before any of them was opened. `detector_comparison.py` and `local_threshold.py` now run from the repository alone. The manuscript's sentence on what can be checked without email text says so.
- **Outside raters.** Their answers use the public item IDs of `score/items.csv`; the rates by generator and the D2 and D5 flags were recomputed from public files and match `outside/rates.csv` (Phi-3.5-mini 28, 25, 24 of 50; Qwen2.5-7B 47, 46, 46 of 50; flagged EXT 34 and 36 of 36, IN 23 and 20 of 34). No map needs to be published.
- **gpt-oss check.** The Kaggle kernel `06-gptoss-speed-probe` ran the D070 check. Its only output, the log, is saved as `results/00_environment/gptoss_check_D070.log` (12 invented texts, no study email); the kernel was then deleted, as for the earlier probes (D022).
- **Removed.** `scripts/tex2docx.py`, a converter for an editable Word copy of the manuscript; it is not part of the study, and nothing used it.
- **Still open.** Zenodo v1.0 at submission (owner), and the three owner items.

## D100 — 2026-12-24 — Zenodo description made ready for v1.0 (owner)

- **Owner decision.** Prepare the GitHub release v1.0; the owner publishes it.
- **Changed.** The `.zenodo.json` description said that version 1 is the protocol snapshot. Zenodo copies this text into every new version, so v1.0 would have described itself wrongly. It now says that v1.0 holds the results and the paper package as submitted, and that v0.1 to v0.7 are protocol snapshots taken before any result was seen. `check_release_metadata.py` passes.
- **Release form.** Tag `v1.0`, target `main`; the tag is made at the commit that `main` points to when the owner presses *Publish*.

## D101 — 2026-12-24 — v1.0 archived; eight wording fixes from a full re-read (owner)

- **v1.0.** The owner published the GitHub release v1.0 at commit 4362510. Zenodo archived it as record 25603494 (doi:10.5281/zenodo.25603494, 49 MB, the new description); the concept DOI now resolves to it. The DOI is entered in the README, `CITATION.cff` and the data availability statement.
- **Fixed in the manuscript (wording only; no number or result changed).** (1) "No mitigation brought the external false-alarm rates near the 5% target" was wrong for Apache email (D5 with M1 2.8%, M2 3.0%); it now covers human Enron and Clinton email, lowest 9.6% and 10.8%. (2) The Apache composition rates (12.5% and 8.3%) are those of the originals in the pairs, against 12.4% and 8.4% for all 500 emails; this is now said. (3) The note of the table of all detectors now says why a paired difference need not equal the difference of the columns. (4) The combined-detector text and S9 now say that the 12-point loss of either part is measured against D5 at its fixed threshold (D6 at its own threshold had 90.8%). (5) "the two published clustered tests, Eq (6) and a randomisation test" now reads "all four tests (...)". (6) "upper bound of its 95% interval" now reads "upper one-sided 95% bound", as in the table. (7) A missing comma ("in the training source, rewriting ..."). (8) The heading of contribution 2 now reads "The false alarms do not need AI-written phishing in the training data".
- **Open.** These fixes are not in v1.0. After the owner items, a final release (for example v1.0.1) would archive the submitted manuscript; the code and the results would not change.

## D102 — 2026-12-24 — Full cross-check of the paper and its supporting files; 18 fixes (owner)

- **Why.** The earlier re-reads checked the main text on its own. This pass compared the main text line by line with S1 to S9, the cover letter and the result files, and re-checked what the v1.0 release had made out of date.
- **Fixed (wording and completeness; no number or result changed).** (1) Detector settings: D1's C and D3's α were chosen by cross-validation within the training set, as Table K says; the main text had said "taken from Study 1 or defaults". (2) The AI-written corpora were screened like the other cells except for the length limits (Table B shows 32 near-duplicates removed from Greco24); the text had said "empty bodies and language only". (3) S5 (from `paper/DATASET_LICENSES.md`) still said both raters were co-authors and no one else took part; it now describes the two outside raters. (4) Use of AI tools now also names the plotting code, Fig 1 and help with drafting and editing the text, as the cover letter and the captions already did; the authors' confirmation stays pending. (5) S4 Table A gains Mistral-7B-Instruct-v0.3 (revision c170c708) and Table G its generation run (4,000 requested, 3,292 kept). (6) The registered R2 sensitivity analysis with Nigerian-fraud emails as phishing (protocol §2.2), whose results were only in S4 and S8, is now reported in one sentence (D2: 87.6% of Enron against 10.8% in source). (7) Deviation 25 is now named where AUPRC, Brier score, calibration error, risk–coverage and the table of mitigations by kind of email are described. (8) The S4 caption lists Table K. (9) The S8 caption lists all sheet groups. (10) S5 lists Mistral-7B among the generators whose texts are withheld. (11) Line 282 and the cover letter cite the v0.1 snapshot (doi:10.5281/zenodo.24627573) for the claim that the protocol was archived before training, because the concept DOI now opens v1.0. (12) The protocol now records v1.0 as the snapshot of deviations 25 to 33, and `make_supporting.py` fills the S1 Table column for deviations 1 to 14 (v0.1) and 16 and 17 (v0.3), checked against the git tags; every deviation now has its snapshot. (13) S2 item 2b names the v1.0 DOI. (14) The old labels E1 and E2 are now X1 and X2 in S2, S4 and S5. (15) "RW", "DN", "T2" and "T4" in S2 and S5 are written out. (16) "development cells" (undefined) removed. (17) "both found 48%" now reads "only 48% were plausible to both outside raters". (18) OLMo-2-7B: the causal "so" removed.
- **Result.** Main text 35 pages; S4 6 pages; S1 Table, S2 and S5 rebuilt with `make_supporting.py` (S3, S6, S7 unchanged).

## D103 — 2026-12-24 — One AI-use wording everywhere (owner)

- **Use of AI tools.** The paragraph now starts with the authors' role (they designed the study, made every decision and take responsibility), then names the assistant as a tool under their direction: the computing pipeline, keeping the work organised, the draft of Fig 1 (design chosen by the authors), and help drafting and editing the text for structure, grammar and fluency. The checks are unchanged. All authors still have to confirm it.
- **Legends.** Fig 1: "Drafted with an AI assistant and drawn in Figma; the authors chose the design." Figs 2 to 6 and S1 to S3 Fig: "Drawn with AI-assisted code (see Use of AI tools)." S1 and S2 Fig had no note before. This follows the PLOS rule that AI use in figures is disclosed in the legend.
- **Cover letter and figures README** point to the same section with the same facts.

## D104 — 2026-12-24 — Three wording fixes from a full re-read (owner)

- **Thresholds.** "Thresholds used validation email only and were never tuned on test data" was not true for M6 (set on unlabelled test cells) or the post hoc local threshold (set on 200 Enron emails). The sentence now names both as exceptions.
- **Signature edit.** "A signature raised every score" now reads "the mean score of every detector", as in the H4 results; the same change was made in S9.
- **Training data.** Contribution 2 and the comparison with Paul et al. now say "without a mitigation", because M1, M2 and M5 add AI rewrites to training.
- No number or result changed. Main text 35 pages; S9 8 pages.

## D105 — 2026-12-24 — Full check of paper and repository; six fixes (owner)

- **Checked and found in order.** Local and GitHub copies equal; no token, personal address or email text in tracked files; unit tests pass locally (79 pass, 3 skipped, 1 error from Windows symlink rights only); `make_supporting.py` and `make_s8_file.py` reproduce S1 to S3, S5 to S7 and every value of all 43 S8 sheets; all nine Zenodo records resolve; manuscript 35 pages without errors; cover-letter numbers match the paper (D6 scored every level).
- **Fixed.** (1) The PLOS style file printed "et al.." in nine references; `bbl.etal` is now "et~al", so the style's own full stop gives "et al.". (2) `ETHICS_AND_DECLARATIONS.md` still carried an early ethics draft (two author raters only, no committee, no institution) and an older AI-use summary; both now follow the manuscript and D103. (3) `DATA_AVAILABILITY_STATEMENT.md`: "EliteLab" corrected to 4ELITE Research Lab; open item names D101 to D104. (4) README v1.0 row names the later fixes D101 to D104. (5) `.zenodo.json` no longer says that version 1.0 holds the manuscript as submitted; the newest version does. (6) The corresponding-author checklist no longer asks for the ethics determination "before the main rating round": the ratings are finished, so a determination, not a prior approval, is needed now.
- **Linux CI.** It had not run since 18 December because commits carry `[skip ci]`. An empty commit (df30e42) started it again: the workflow `baseline-tests` (run 51610905095, Ubuntu, Python 3.11) passed every unit test.

## D106 — 2026-12-24 — Overleaf compared file by file with the repository; submitted figure files named (owner)

- **Checked.** Every Overleaf file was compared with the repository: main.tex, cover letter, style file, references.bib, S2 and S5 are identical; S3, S6, S7, S1 Table, S4, S8, S9, Fig 1, Figs 4 to 6 and S3 Fig have the same hashes. All TIFFs are RGB, 300 dpi, LZW and at most 7.5 in wide. Abstract 299 words; all 93 cited keys are in the bibliography.
- **Figs 2 and 3 and S1 and S2 Fig.** Overleaf holds the notebook 08 renderings (`results/08_paper/figures/`); `paper/figures/` holds local renderings from `make_data_figures.py`. Side by side they show the same values, bars and lines; only the letters are rendered differently. The owner chose to submit the notebook 08 files, made in the audited image; `paper/figures/README.md` and `paper/README.md` now say so.
- **Bibliography.** The stale first comment line ("References for paper/related_work.tex") was removed; no entry changed.

## D107 — 2026-12-25 — Novelty stated more clearly in the abstract and introduction (owner)

- **Abstract.** A new second sentence says what earlier tests did (separate collections of AI-written and human-written email, which mixes AI with source and format), and the third says what this study does instead (each legitimate email against its own AI versions, at graded levels, on a source the detectors had not learned from). To stay within 300 words, five sentences were shortened without changing any number or claim; the abstract has 299 words.
- **Introduction.** The second paragraph now ends with the novelty claim ("to our knowledge, the first …", as in the cover letter). Contributions 1 to 4 each say what is new against earlier work: separate collections or training-source email (1), the closest study's explanation by AI-written phishing in training (2), no earlier study held the text format fully equal (3, Table 1), and both mitigations that passed raised false alarms on some human email from other sources (4).
- No number or result changed. Main text 35 pages.

## D108 — 2026-12-25 — Zenodo DOIs and the GitHub address made clickable (owner)

- **Why.** In the manuscript and the cover letter the Zenodo DOIs were plain text, and the GitHub address in the Methods was plain text too, so a reader could not click them.
- **Fixed.** Every `doi:10.5281/zenodo.…` is now a link to `https://doi.org/…` (four places in the manuscript, one in the cover letter) and the address in "Computing environment and reproducibility" is a `\url`. The PDFs carry the links (checked in the annotations). No wording or number changed.

## D109 — 2026-12-25 — Study 1 builders moved to an archive folder (owner)

- `scripts/notebook_builders/archive_build_n15.py` and `archive_build_n16.py` (builders of the Study 1 notebooks) moved to `scripts/notebook_builders/archive/` as `build_n15_study1.py` and `build_n16_study1.py`, with a short README. Nothing imports them, and the pipeline of Study 2 does not use them. The builders of Study 2 (`build_01.py` to `build_08.py`, `common.py`) stay where they are, because `pipeline.py`, `make_supporting.py` (S6 File) and `review_checks.py` read them.
- `results/08_paper/zenodo_file_manifest.csv` still lists the two old paths: it records the files as they were when notebook 08 ran and is not rewritten.

## D110 — 2026-12-25 — Fewer pointers to the supporting files in the main text (owner)

- **Why.** The main text pointed to a supporting file 53 times (S9 24 times, often only "described in S9"), which interrupts reading.
- **Done.** Eighteen pointers that only said where more detail is were removed (seventeen to S9 File, one to S8 File), among them the three S9 pointers in the clustered-test paragraph and the "reports them in full" sentences of the Methods and the Results. One sentence at the start of Materials and methods now names S9 File and S8 File once. Pointers that give the source of a number or a table (Table B in S4 File, S1 Table, S5 File, the figures) and pointers to content that is not in the main text (for example the abstention and AUPRC results) stay. The main text now has 37 pointers (S9 File 8).
- No number, claim or result changed. Main text 35 pages.

## D111 — 2026-12-25 — Three procedure tables moved from S4 File into the main text (owner)

- **Why.** The owner found the many pointers to the supporting files tiresome to read. The three tables a reader needs most while reading Methods were moved into the manuscript: the models with their pinned revisions (now Table 4, in "Graded AI assistance"), the detectors fixed in advance (Table 5) and the training and validation sets (Table 6), both in "Detectors, training regimes and thresholds". The text there now says "Table 4/5/6" instead of "Table A/K/C in S4 File".
- **S4 File** keeps eight tables, lettered A to H again: screening of each source (A), cue interventions (B), human-validation sample (C), sensitivity and exploratory analyses (D), generation runs (E), retained outputs (F), measured change (G), validation performance (H). Every reference to an S4 table was changed to the new letters (main text, S9 File, S2 File through `paper/REFORMS_CHECKLIST.md`, and the S4 list in the supporting-information section).
- **Table numbers in the main text** moved: the mitigation table is now Table 7, the endpoint table Table 8, the human-validation table Table 9, the false-alarm table Table 10. The REFORMS checklist (S2 File) and the figures README were updated.
- The main text now has 35 pointers to supporting files (53 before D110). No number, claim or result changed. Main text 36 pages; S4 File 4 pages.

## D112 — 2026-12-25 — Name of Md Kishor Morol's lab corrected (owner)

- **Correction.** The lab is **ELITE Research Lab, LLC** (Queens, NY, United States), not "4ELITE". The "4" was an affiliation number in the source from which the name was copied on 2026-11-29 and was read as part of the name. Crossref records of the author's 2026 papers also give "ELITE Research Lab".
- **Fixed** in the manuscript (affiliation 5 and the Data availability section), `CITATION.cff`, `.zenodo.json`, `paper/ETHICS_AND_DECLARATIONS.md` and `paper/DATA_AVAILABILITY_STATEMENT.md`. Earlier entries of this log that say "4ELITE" (D039 onwards) are left as written; read them as ELITE Research Lab.
- Zenodo versions that are already published keep their files; the next release will carry the correct name.
