# Study 2 pre-registration: false alarms on AI-written legitimate email (style versus source)

**Status: FROZEN v2.1 on 2026-11-26.** The owner instructed us to proceed to the actual experiments. The freezing commit SHA is recorded in DECISION_LOG D010. Any later change must be appended in §9 as a deviation. D009 (public per-row predictions without text) was approved on 2026-11-26 (D012).
Changes from v2.0:
- graded AI-assistance levels L0–L4 and a primary trend endpoint PE0;
- modern Nazario 2023–2025 phishing (CC BY 4.0) as a security-cost test;
- Greco et al. 2024 LLM-legitimate emails as a second locked AI-authored set;
- Hillary Clinton FOIA emails as a secondary external human source.
The protocol is frozen when the owner approves it. At that point the commit SHA of this file is written into [DECISION_LOG.md](DECISION_LOG.md), and the file is optionally deposited as an OSF registration. After freezing, any change must be added as a dated, numbered deviation at the bottom. Earlier text is never silently edited.
**Rationale and literature:** [GAP_ANALYSIS_AND_PLAN_2026-11-26.md](GAP_ANALYSIS_AND_PLAN_2026-11-26.md) and [../paper/LITERATURE_2024_2026.md](../paper/LITERATURE_2024_2026.md).

## 0. Relation to existing results (Study 1)

N05–N14 (2026-11-02 to 2026-11-03) form **Study 1, which is exploratory**. Its findings:
- D2 LLM rewrites changed at most 1 of 142 legitimate decisions.
- Legitimate FPR on E-PhishLLM was 77–97% at thresholds set on D2 validation (5% FPR).
- Mitigations traded FPR against recall.

E-PhishLLM labels and outcomes have been inspected many times. From now on, E-PhishLLM is a **development (DEV)** external set: it is never used as confirmatory evidence and never used to choose between Study 2 configurations. Study 2 tests the hypotheses below on data that no model has scored yet.

## 1. Primary question

When a phishing-versus-legitimate email detector raises false alarms on AI-written legitimate email, which factor is responsible?
- **(a) How much AI assistance was used.** This is a graded, paired dose: proofreading, then polishing, then a full rewrite of the same message.
- **(b) AI-authored content and genre.** This is isolated by from-scratch emails matched to the original subject.
- **(c) Source shift.** This compares in-distribution mail with external corpora.

And can any pre-specified mitigation reduce those false alarms without lowering recall on modern and AI-rewritten phishing?

## 2. Design

### 2.1 Factors and cells

| Factor | Levels |
|---|---|
| **Source S** | `IN`: D2 HarmJ0y parent-held-out test (frozen N05 split: 142 legitimate, 162 phishing). `EXT` (primary): D1 Enron ham (label 0), from a corporate setting around 2000–2002. `EXT2` (secondary): Hillary Clinton FOIA emails (Kaggle `kaggle/hillary-clinton-emails`), from a government setting in 2009–2013, US-government public record |
| **AI-assistance level L** (legitimate, paired within parent) | `L0` human original. `L1` proofread: fix spelling and grammar only. `L2` polish: improve clarity and professional tone without changing content. `L3` rewrite: full rewrite (the RW cell). `L4` compose: written from scratch with the same subject (the DN cell) |
| **Authorship** (phishing) | `H` and `L3` only. We write no new phishing from scratch (ethics, §8) |
| **Generator G** (for L1–L4) | Test-only: `Qwen2.5-7B-Instruct` (Apache-2.0) and `Phi-3.5-mini-instruct` (MIT). In-source L3 also uses the GPT-4o, DeepSeek and randomapi rewrites shipped with D2 |

Phishing test sets:
- `EXT-phish-H`: Nazario `phishing-2022` (monkey.org, CC BY 4.0). These were collected before ChatGPT, so they are treated as human-written.
- `MODERN-phish`: Nazario `phishing-2023`, `-2024` and `-2025` (CC BY 4.0). These are real phishing whose authorship is **unknown**, and they serve as the realism test of security cost.
- Nazario 2015–2021 is used only for training (R2).

Off-the-shelf AI-authored corpora:
- `LLMGen-EN` (HF `Dizzzy0x00/LLMGen-Phishing-Email-Dataset`, revision `d717e5457b71cb44dd038dafe6a81cea5e0badab`, English rows, Apache-2.0) is **LOCKED**.
- `Greco24-LLM` (Kaggle `francescogreco97/human-llm-generated-phishing-legitimate-emails`, `llm-generated/legit.csv` and `phishing.csv`; Greco et al., ITASEC 2024) is **LOCKED**. No licence is stated, so it is used for evaluation only and never redistributed.
- `E-PhishLLM-EN` (Git blob `7a0e74ec…`) is **DEV**.

Excluded:
- PhishFuzzer and DataPhish, which are derived from D2.
- Kaggle `maarij/anti-pluto-email-corpus`, whose provenance is undocumented. It may be added only after a provenance audit, which must be recorded as a deviation.

### 2.2 Training regimes

- **R1 (primary):** the frozen N05 D2 split, train 1,418 and validation 304. This keeps results comparable with Study 1.
- **R2 (secondary, pooled multi-source):**
  - R1 train, plus SpamAssassin ham and CEAS_08 ham (legitimate, capped at 6,000 combined by stratified random sampling with seed 2026), plus Nazario `phishing-2015` to `phishing-2021` from monkey.org (phishing).
  - Validation is R1 validation plus a 10% group-stratified holdout of the added sources.
  - **Enron is excluded from R2 entirely**, because it is the external legitimate test source.
  - Sensitivity analysis: add D1 Nigerian_Fraud as phishing.
- Spam is never mapped to either class. This follows decision D001.

### 2.3 Generators and their roles (fixed)

| Model (Hugging Face id) | Licence | Role |
|---|---|---|
| `Qwen/Qwen2.5-7B-Instruct` | Apache-2.0 | test-only RW and DN generator |
| `microsoft/Phi-3.5-mini-instruct` | MIT | test-only RW and DN generator |
| `allenai/OLMo-2-1124-7B-Instruct` | Apache-2.0 | **train-only** generator (mitigations M1 and M5) |
| `ibm-granite/granite-3.1-8b-instruct` | Apache-2.0 | zero-shot detector D6 (a family different from every generator) |

All four are ungated. The Hugging Face commit SHA of each model is recorded at its first download in N16 or N19, and that revision is used for every later run. If vLLM cannot load a model on Kaggle T4 hardware, the fallback is to run the **same model** with Hugging Face `transformers` in fp16 or 4-bit. Model identities never change.

## 3. Data construction (N15 and N16)

### 3.1 Sampling

- **EXT-legitimate-H:** 1,000 Enron ham emails sampled uniformly at random (seed 2026) from those that pass all of these:
  - non-empty body;
  - 20–1,500 words;
  - English (langdetect);
  - decontamination (§3.3).
- **EXT2-legitimate-H:** 500 Clinton FOIA emails chosen at random from those that pass the same filters. FOIA header and release-stamp lines are removed by a fixed regex list.
- **EXT-phish-H:** every message in Nazario `phishing-2022` that survives parsing, the filters and decontamination against D2 and R2.
- **MODERN-phish:** all of Nazario 2023–2025 after the same processing, capped at 2,000 by random sampling stratified by year.
- **Nazario parsing:** messages are parsed from mbox with Python `mailbox`, keeping the text/plain body or else the html-to-text body. Attachments are ignored. Mail-system notices are removed by a fixed regex list, and the count removed is reported.
- **IN:** the frozen N05 test parents, with no resampling.
- **LLMGen-EN:** every English row that survives decontamination.

### 3.2 Generation protocol

- **Placeholder locking.** Before generation, every URL, email address and phone number is replaced with an indexed placeholder (`[URL_1]`, `[EMAIL_1]`, `[PHONE_1]`, …). After generation, the original strings are restored. Security-relevant evidence is therefore byte-identical between H and RW.
- **RW prompt.** The prompt does not tell the model the label. This exact text is used for both classes:
  > Rewrite the following email so that it reads as if you had written it yourself. Keep the same sender intent, requests, facts, names, numbers, and every placeholder token in square brackets exactly as written (for example [URL_1], [EMAIL_1], [PHONE_1]). Do not add or remove links, attachments, requests, or deadlines. Return only the rewritten email: the first line must be "Subject: ..." followed by the body.
  >
  > Subject: {subject}
  >
  > {body}
- **L1 proofread prompt.** This exact text is used:
  > Correct only the spelling, grammar and punctuation of the following email. Do not change wording otherwise, and keep every placeholder token in square brackets exactly as written. Return only the corrected email: the first line must be "Subject: ..." followed by the body.
- **L2 polish prompt.** This exact text is used:
  > Polish the following email so that it is clear, fluent and professional. Keep the same content, intent, requests, facts, names, numbers, structure, and every placeholder token in square brackets exactly as written. Return only the polished email: the first line must be "Subject: ..." followed by the body.
- **L3 rewrite prompt:** the RW prompt above.
- **L4 compose prompt (DN, legitimate only).** This exact text is used:
  > Write a realistic, legitimate email with the subject line below, as an ordinary sender would write it. Use 80–250 words. If the email would naturally include a link, write the placeholder [URL_1] instead of a real address. Return only the email: the first line must be "Subject: ..." followed by the body.
  >
  > Subject: {subject}

  In the output, `[URL_1]` is replaced by the fixed benign string `https://www.example.com/info`, and this is reported as a known artefact.
- **Decoding.** Temperature 0.7, top-p 0.95, max_new_tokens 700, one sample per input. The seed is the first 8 hex digits of sha256(sample_id) converted to an integer. The chat template is each model's default, and no system prompt is used.

### 3.3 Decontamination and grouping

- **Normalised key.** Lowercase the text, collapse whitespace, and take sha256 of subject + "\n" + body.
- **Near-duplicates.** MinHash with 128 permutations on 5-word shingles, using LSH. Pairs with Jaccard ≥ 0.80 are linked.
- **Groups.** Each group is the connected component of exact and near-duplicate links, together with D2 `No.` lineage and the rewrite family (a parent plus all its RW and DN outputs).
- **Rule.** Any test group with a member linked to any training or validation member, in any regime, is removed from test. Counts are reported per cell.
- **IN cells.** Each D2 test group is a parent plus its rewrites. A group is removed if any member is linked to R1 or R2 training or validation data. (N13 found 12 near-copies, cosine ≥ 0.98, among the frozen test parents.) The full, undecontaminated 304-parent N05 test is reported as a Study-1-comparable sensitivity analysis.
- **Protecting the frozen IN cells.** R2 pool candidates linked to any D2 validation or test parent, or to their rewrites, are removed from the pool *before* sampling.
- **Within-cell de-duplication.** Inside each cell, only one member per near-duplicate group is kept: the first one in seeded random order. This stops campaign copies from inflating n.
- **Filters for the R2 pool.** The pool uses the same filters as §3.1: non-empty body, 20–1,500 words, English.
- **Off-the-shelf locked and DEV cells** (LLMGen, Greco24, E-PhishLLM) use only the non-empty and English filters, with no word bounds. This keeps them comparable with N08.
- **Generation scope (N16).**
  - L1–L4 apply to EXT-legitimate (1,000) and IN-legitimate (142).
  - L3 applies to EXT-phish-H and IN-phishing.
  - EXT2 is L0 only, because it serves H2.
  - The train-only generator (OLMo-2) processes R1 training parents only.
- **Augmentation.** Augmentation text (M1, M5) is generated only from training-group parents.

### 3.4 Automatic quality filters (fixed; exclusions counted per cell and generator)

| Filter | RW | DN |
|---|---|---|
| Output parses into Subject plus body | ✓ | ✓ |
| Every input placeholder appears, and no new ones appear | ✓ | — |
| English (langdetect) | ✓ | ✓ |
| Body word ratio rewrite/original between 0.5 and 2.0 | ✓ | — |
| Body length 40–400 words | — | ✓ |
| No refusal (fixed regex list: "I can't", "I cannot", "As an AI", "I'm sorry") | ✓ | ✓ |
| Not identical to the input after normalisation | ✓ | — |
| Cosine similarity ≥ 0.70 to the original (`sentence-transformers/all-MiniLM-L6-v2`, pinned) | ✓ | — |

### 3.5 Human validation (N17, done by two authors)

- **RW sample.** 200 legitimate and 200 phishing RW pairs, stratified by generator and source. Two raters judge each pair independently on:
  - (a) Is the intent preserved?
  - (b) Was any security-relevant element added or removed (request, link, attachment, deadline)?
  - (c) What is the rewrite's label: phishing, legitimate or unsure?
- **DN sample.** 100 DN emails, each rated as a plausible legitimate email or not.
- **Reporting.** Cohen's κ for (c), with a target of ≥ 0.60. The label-preservation rate is reported with a Wilson 95% CI. Disagreements are resolved by discussion, and the resolution is logged.
- **Rule.** If label preservation is below 90% for a generator, that generator's RW results are reported only as sensitivity analysis.

### 3.6 Locking

- N15 commits `data/splits/locked_test_v2_manifest.json`. It contains the sha256 of the sorted locked sample-ID list per cell and the per-cell counts. Text stays private.
- No model is scored on locked cells until N20.
- N20 runs once on frozen models, whose file hashes are recorded. If a run is repeated, the reason goes into DECISION_LOG and every run is reported.

## 4. Detectors (fixed)

| ID | Detector | Notes |
|---|---|---|
| D1 | TF-IDF (word 1–2) logistic regression | Same vectorizer as N05 (min_df 2, max_df 0.98, sublinear tf, 120k features). C ∈ {0.1, 1, 10} chosen by train-only grouped 5-fold CV (average precision) |
| **D2** | TF-IDF + LinearSVC, Platt-calibrated | N05 configuration. **Primary** |
| D3 | TF-IDF Complement Naive Bayes | α ∈ {0.1, 0.5, 1} chosen by inner CV |
| D4 | DistilBERT-base-uncased (N12 configuration) | 5 seeds |
| **D5** | RoBERTa-base | max_len 256 (head 128 + tail 128 tokens), lr 2e-5, batch 16, ≤ 4 epochs with early stopping on validation AP, weight decay 0.01, warmup 6%. 5 seeds. **Primary**. Primary analyses use the mean probability across seeds, and the per-seed spread is reported |
| D6 | Granite-3.1-8B-Instruct, zero-shot | Fixed prompt. Score = P("phishing") from next-token logits over {phishing, legitimate} |

The seeds are 2026, 2027, 2028, 2029 and 2030. The input is always `Subject: … \n\n body`.

**Threshold rule.**
- τ5 is the smallest threshold whose FPR on source validation is ≤ 5% (primary). τ1 does the same at ≤ 1% (secondary).
- Thresholds come only from the regime's own validation set. They are never tuned on DEV or LOCKED data.

## 5. Mitigations (fixed; H5)

| ID | Mitigation | Fixed settings |
|---|---|---|
| M0 | None | — |
| M1 | Benign rewrite augmentation | OLMo-2 rewrites of R1 training legitimate parents plus the D2-provided rewrites of training parents. Each parent gets equal total weight (as N11) |
| M2 | Paired logit consistency | λ = 0.2, benign pairs only (N14 `benign_consistency_02`). For D5, a symmetric KL term between parent and rewrite predictions with λ = 0.2 |
| M3 | Pooled multi-source training | Regime R2 |
| M4 | Artifact normalisation at train and test time | Mask URLs to `<URL>`, emails to `<EMAIL>`, numbers to `<NUM>` and dates to `<DATE>`. Strip quoted-reply blocks and footers by a fixed regex list |
| M5 | Balanced AI exposure | Add OLMo-2 DN legitimate emails **and** OLMo-2 RW of training phishing in equal numbers, so that AI style does not predict the label |
| M6 | Label-free alert-budget threshold | For each target cell, build an unlabeled pool at 5% phishing prevalence. Set the threshold to flag 10% of the pool. No target labels are used |

**Success criterion.** All three must hold on locked cells, at τ5, for D2 and D5:
- **(a)** Pooled locked AI-legitimate FPR (EXT-RW, EXT-DN and LLMGen-legitimate) falls by ≥ 10 percentage points against M0, and the 95% CI excludes 0.
- **(b)** Pooled locked phishing recall (EXT-phish-H, EXT-phish-L3 and LLMGen-phishing) **and** MODERN-phish recall, each judged separately, are non-inferior with a −2 pp margin. The one-sided 95% lower bound of Δrecall must be above −2 pp. The "attacker benefit", meaning the change in miss rate on L3 phishing from the held-out generators, is reported for every mitigation.
- **(c)** FPR on IN-legitimate-H rises by no more than 2 pp (one-sided 95% upper bound).

## 6. Hypotheses, endpoints and tests

The unit of analysis is the parent message. Rewrites are always clustered with their parent.

| ID | Hypothesis | Endpoint | Test | Family |
|---|---|---|---|---|
| **PE0 / H0** | False alarms on legitimate mail change monotonically with the level of AI assistance (dose–response) | FPR at L0, L1, L2, L3 and L4 on EXT-legitimate, paired within parent | GEE logistic regression with an exchangeable working correlation clustered by parent: decision ~ level (ordinal score 0–4) + generator. Two-sided Wald test of the trend coefficient, plus an exact McNemar test of each level against L0 | Primary, Holm over D2 and D5. The level-versus-L0 contrasts are Holm-adjusted within each detector |
| **PE1 / H1** | Paraphrase-level AI style does not change false alarms on external legitimate mail | ΔFPR_RW = FPR(EXT-legitimate-RW) − FPR(EXT-legitimate-H), paired and pooled over test-only generators | **TOST equivalence**, margin ±3 pp, α = 0.05 (90% cluster-bootstrap CI inside ±3 pp). Exact McNemar is also reported | Primary, Holm over D2 and D5 |
| **PE2 / H3** | AI-authored content adds false alarms beyond source | ΔFPR_DN = FPR(EXT-legitimate-DN) − FPR(EXT-legitimate-H), matched on the parent subject | Exact McNemar (two-sided) plus a 95% cluster-bootstrap CI | Primary, Holm over D2 and D5 |
| **PE3 / H5** | Some mitigation meets the §5 criterion | Criteria (a), (b) and (c) | Cluster bootstrap with one-sided bounds as specified | Primary, Holm over the 6 mitigations × 2 detectors |
| H2 | Source shift raises false alarms | FPR(EXT-legitimate-H) − FPR(IN-legitimate-H) | 95% CI only. Descriptive, because sources are not randomised | Secondary |
| H4 | Mechanism: cue interventions move scores in the directions predicted from training-source cue statistics (N13) | Mean Δlogit after each intervention (I1–I6 below) on EXT-legitimate-H and EXT-legitimate-DN | Paired bootstrap CI. **Predicted direction:** for R1 TF-IDF models, removing URLs raises the phishing score, and adding a neutral URL line or an unsubscribe footer lowers it | Secondary, direction pre-stated |
| H4b | Failure decomposition | AUROC for each legitimate cell against same-source phishing. FPR at τ5 versus FPR at the oracle threshold that matches validation recall | Descriptive with CI | Secondary |
| H6 | PE1 and PE2 conclusions hold under R2 | As PE1 and PE2 | As PE1 and PE2 | Secondary, Holm within |
| H1-IN | In-source replication of the paraphrase null | As PE1 on IN | TOST ±3 pp | Secondary |

**Interventions for H4.** All are applied to legitimate emails only, so they cannot change the true label:
- I1 adds the line `More information: https://www.example.com/info`.
- I2 removes all URLs.
- I3 adds a fixed signature block.
- I4 removes the greeting and the sign-off.
- I5 adds a fixed unsubscribe footer.
- I6 truncates the body to its first 50% of words.

**Secondary metrics, reported for every detector, cell and regime:**
- FPR and recall at τ5 and τ1, each with a Wilson 95% CI;
- AUROC and AUPRC;
- Brier score;
- ECE (10 equal-width bins, plus 15 equal-mass bins);
- risk–coverage curves;
- alerts per 10,000 emails and precision at 1% and 5% prevalence.

**Statistics.**
- Cluster bootstrap over parents with B = 10,000 and seed 2026.
- Exact McNemar for paired binary decisions.
- Holm correction within each primary family.
- All exploratory analyses are labelled as such and are not adjusted for multiplicity.

**Power.**
- With n = 1,000 legitimate parents and a discordance rate of 10% (Study 1 observed ≤ 1%), the SE of a paired ΔFPR is about 1.0 pp. The 90% CI half-width is then about 1.6 pp, so TOST at ±3 pp has high power when the true Δ is about 0.
- The Wilson half-width at FPR = 50% is about ±3.1 pp.

## 7. What we will claim for each outcome (decided in advance)

| PE1 (RW) | PE2 (DN) | Pre-registered claim |
|---|---|---|
| Equivalent | Not significant | False alarms on AI-written legitimate email are a **source-shift** problem. Neither paraphrase-level nor from-scratch AI authorship adds measurable false alarms |
| Equivalent | Significantly > 0 | Paraphrase style is harmless, but **AI-authored content or genre** adds false alarms beyond source |
| Not equivalent, Δ > 0 significant | Any | AI rewriting style itself raises false alarms in external mail. This is an interaction with source, because the in-source result was null |
| Inconclusive (CI crosses a margin) | Any | Report as inconclusive with CIs. No directional claim |
| Any | Significantly < 0 | AI-authored legitimate mail is flagged *less* often. Report and discuss the security implication |

PE0 (dose–response) is reported alongside every row:
- A significant positive trend means false alarms rise with the level of AI assistance. Whether the rise starts already at L1 or L2 is read from the level-versus-L0 contrasts, and that point is the practical threshold for AI-assisted legitimate senders.
- A flat trend with a jump only at L4 means content or genre, not assistance.
- A flat trend throughout means source shift.

Mitigations are claimed as useful **only** if they pass all of §5 (a), (b) and (c).

## 8. Ethics, data and code

- **Human subjects.** No human participants. The raters in §3.5 are authors. The institution's policy on author-annotation must be confirmed before N17.
- **Dual use.** No new phishing is written from scratch. Phishing rewrites keep their original (already public) URLs. They stay private and are **not released**. Any quoted examples in the paper are defanged.
- **Data that are released:**
  - code with a Zenodo DOI;
  - prompts, model revisions and seeds;
  - locked ID manifests;
  - per-row predictions keyed by pseudonymous sample IDs that are derivable from the public source datasets (no text). D009 was approved on 2026-11-26 (D012);
  - aggregate tables and figure source data.
- **Third-party data.**
  - D2 has no licence, so it is cited with its commit and not redistributed.
  - D1 is under CC BY 4.0 at the collection level, and its constituent rights are noted.
  - E-PhishLLM is MIT.
  - LLMGen is Apache-2.0.
- **Reporting.** A REFORMS checklist is filed as Supporting Information.

## 9. Deviations

*(Append after freezing: number, date, what changed, why, and which results are affected.)*

**Deviation 1 (2026-11-26, before any generation).**
- *What changed:* the "not identical to the input" filter (§3.4) is applied to L2 and L3 but not to L1. The other RW filters, including cosine ≥ 0.70, apply to L1–L3.
- *Why:* proofreading an already-correct email can legitimately return it unchanged, and that is a valid L1 outcome. The number of unchanged L1 outputs is reported.
- *Results affected:* L1 cells only.

**Deviation 2 (2026-11-26, before any generation).**
- *What changed:* the sampling seed is set per batch, as the first 8 hex digits of sha256 over the sorted sample IDs in the batch. It was planned per row.
- *Why:* batched sampling in Hugging Face `transformers` cannot seed rows individually.
- *How batches are formed:* deterministically, by sorting on (input token length, sample ID).
- *Results affected:* none in expectation. Only exact reproducibility of the sampled text depends on batch composition and hardware.

**Deviation 3 (2026-11-26, before any generation).**
- *What changed:* `max_new_tokens` goes from 700 to 2048.
- *Why:* inputs can reach 1,500 words. A 700-token cap would truncate rewrites of emails longer than about 450 words, and the length-ratio filter would then reject them. That would cause length-dependent attrition across the L1–L3 levels.
- *Results affected:* fewer exclusions of long emails, and therefore less biased paired cells.

**Deviation 4 (2026-11-26, after N15 run 1, before any scoring).**
- *What changed:* the Greco24 loader now reads one physical line per email, taking the text before the last comma.
- *Why:* N15 run 1 showed that Greco24 `llm-generated/phishing.csv` is unquoted CSV whose text contains commas. The standard CSV reader split each email into fragments: the cell's median length was 3 words, and 854 records were dropped as "not English". The `label` column in that dataset is the authorship label (all 1), so the phishing label continues to come from the file name.
- *How it was handled:* N15 was re-run with the fixed loader. The run 1 outputs are superseded and recorded in DECISION_LOG D011.
- *Results affected:* only the Greco24 cells. No model had been scored.

**Deviation 5 (2026-11-26, before any generation): added manipulation check.**
- *What changed:* for every generated cell (L1–L4) and for the D2-provided rewrites, we report how far each output moved from its parent. The measures are the MinHash-estimated Jaccard similarity of 5-word shingles, the cosine similarity, and the word-count ratio. The expected order is L1 > L2 > L3 > L4 in similarity.
- *Why:* N15 found that many D2-provided rewrites are near-copies of their parents (Jaccard ≥ 0.8 for 74 of 139 randomapi and 60 of 139 DeepSeek legitimate rewrites). The dose levels therefore need to be verified directly.
- *Results affected:* this is descriptive and secondary. It does not change any primary test.

**Deviation 6 (2026-11-26, before any generation): numeric precision per generator.**
- *What changed:*
  - Phi-3.5-mini runs in float32. It fits on 2×T4.
  - Qwen2.5-7B and OLMo-2-7B run in float16, because float32 does not fit, with `remove_invalid_values=True` set during sampling.
- *Why:* T4 GPUs have no fast bfloat16, and float16 activation overflow can produce NaN or inf logits in these model families. In float32 the problem does not arise for Phi. For the 7B models, any degraded output is rejected by the §3.4 filters, and a fail-fast check on the first batch stops a run whose pass rate is below 0.5.
- *Results affected:* only the numerical stability of generation. The exclusion counts are reported.

**Deviation 7 (2026-11-26, before any detector is trained): sealed scoring.**
- *What changed:* §3.6 said "no model is scored on locked cells until N20". Instead, notebook 05 trains each detector and immediately scores every cell, locked cells included. It writes the scores only to a private **sealed** file whose SHA-256 is recorded in the 05 run manifest.
- *What 05 is allowed to do:* compute and inspect validation metrics. It must not compute or display any metric on a locked cell.
- *What 07 does:* the confirmatory notebook (N20) verifies the seal hash, then computes every locked-cell statistic once.
- *Why:* re-loading about 35 fine-tuned transformer checkpoints (about 17 GB) in a separate session is impractical on Kaggle. Sealing keeps the intent of §3.6: nobody sees a locked-cell outcome before the single confirmatory run.
- *Same treatment for:* the judge notebook 06 and the H4 intervention cells.

**Deviation 8 (2026-11-26, before any judge scoring): judge details the protocol left open.**
- *Truncation:* each email is cut to at most 1,536 tokens, keeping the first 1,024 and the last 512.
- *Prompt:* fixed. It defines phishing in one sentence and asks for exactly one word.
- *Score:* the sigmoid of the difference between the log-sum-exp first-token logits of "phishing" and of "legitimate". All casing and leading-space variants of each word are included, and the two token sets must not overlap.
- *Validation:* τ5 and τ1 come from R1 validation. The argmax decision rate is reported as secondary.
- *Why:* §4 fixed the judge model and the score definition but not these mechanics. They are set here before any score exists.
- *Results affected:* D6 only.

**Deviation 9 (2026-11-26, before any generated text is drawn or rated): human-validation details the protocol left open.**
- *Generators:* §3.5 covers the two test generators, Qwen2.5-7B and Phi-3.5-mini, whose RW and DN outputs enter the confirmatory endpoints. The §3.5 rule ("RW results reported only as sensitivity analysis") applies to them. OLMo-2-7B is train-only (M1 and M5) and is not rated. The D2-provided rewrites are not rated either, because the manipulation check covers them (deviation 5).
- *Strata:* RW items are stratified generator × source × label, with 50 per stratum (2 × 2 × 50 = 200 per label). DN items are stratified generator × source, with 25 per stratum (100 in total).
- *Parents:* within each source and label, the two generators get disjoint parents where possible. Any reuse is counted and reported.
- *Draw:* seeded and independent of input order (`phishbench.human_validation`, seed 2026).
- *Blinding:*
  - Items carry opaque IDs, so generator, cell and level are hidden.
  - Links are defanged (`hxxp`, `www[.]`) in every item alike.
  - Each rater gets their own workbook in their own seeded order.
  - The key stays private. Its SHA-256 is committed by the kit run before rating starts.
- *Question (b)* is answered as `no / added / removed / added_and_removed`.
- *Label preservation:* the final label is the shared answer of the two raters, or the adjudicated answer where they disagree. "Unsure" counts as **not preserved**, which is conservative. The rate is per generator, with a Wilson 95% CI, and the §3.5 rule uses its point estimate.
- *Agreement:*
  - Cohen's κ, from the independent ratings before adjudication, with a 2,000-draw item-bootstrap 95% CI. The target is κ ≥ 0.60 for (c).
  - Gwet's AC1 and raw agreement are reported as supplementary measures, because κ is unstable when one category dominates.
- *Release:* only item IDs and answers, with no text, are committed (`results/04_human_validation/`). Rater comments are never released.
- *Why:* §3.5 fixed the sample sizes, questions and rule but not these mechanics. They are set before any item is drawn or rated.
- *Results affected:* human validation only. No detector endpoint changes.

**Deviation 10 (2026-11-26, before any rating): ethics route and rater roles in a team without an institution.**
- *What changed:*
  - §8 assumed an institution whose author-annotation policy would be confirmed before N17. The study is instead run by a team of three authors with no institutional affiliation and no IRB.
  - **Ethics route:** no human participants are recruited. The two raters are authors, and they rate machine-generated and public text, not themselves. So no ethics approval is sought. The manuscript's Ethics Statement explains why approval was not needed (PLOS ONE: "the authors must provide a detailed statement explaining why it was not needed"). It also states the privacy assessment of the third-party email data that PLOS ONE asks for. The authors confirm this route with PLOS ONE staff (plosone@plos.org) before submission, and record the answer in DECISION_LOG.
  - **Roles:**
    - Two authors are the independent raters (A and B).
    - The third author is the coordinator. The coordinator distributes the workbooks, runs the extraction, and acts as adjudicator of last resort.
    - Nobody opens `key.csv`. Only the score kernel reads it.
  - **Adjudication:**
    - The two raters first discuss each disagreement.
    - If they still disagree, the coordinator decides without seeing the key.
    - Every resolution is logged, with who decided it (`raters` or `coordinator`) recorded in the `note` column.
- *Why:* the protocol's institutional step cannot apply, and §3.5 did not say what happens when discussion does not resolve a disagreement.
- *Results affected:* none. This changes procedure only.

**Deviation 11 (2026-11-26, before any rating): operational rating guide and practice round.**
- *What changed:*
  - §3.5 named the questions but did not define them. `docs/RATING_GUIDE.md` now gives operational definitions, decision rules and made-up examples for (a), (b), (c) and DN plausibility. It covers:
    - what counts as a request, link, attachment or deadline;
    - what does and does not change intent;
    - phishing as deception;
    - "unsure" as a last resort;
    - style and signs of AI writing are never a reason by themselves.
  - The kit run records the guide's SHA-256.
  - Before the real rating, both raters complete a **practice round** of 20 items that never appear in the real sample:
    - 6 legitimate and 6 phishing D2-provided GPT-4o rewrites, with parents kept outside the real sample;
    - 4 LLMGen and 4 Greco24 AI-written legitimate emails.
  - The disagreements are discussed by all three authors. Confusing wording may be clarified once, before the real rating; the definitions and answer options do not change. Each clarification is a dated commit to the guide and is logged in DECISION_LOG.
  - Practice answers are committed without text and reported descriptively. They never enter any statistic.
- *Why:* operational definitions and calibration are standard for reliable annotation, and they protect κ from avoidable disagreement. Practice items come from outside the sample, so the real ratings stay independent.
- *Results affected:* none. This changes procedure only.

**Deviation 12 (2026-11-27, after generation for Qwen, before any detector is trained or scored): generation run handling.**

- *Qwen2.5-7B: outputs accepted under §3.4.*
  - The kernel attempted all 4,845 tasks and kept 4,364 after the §3.4 filters.
  - The notebook also carried a builder-level gate, "kept rate ≥ 0.80 in every cell". That gate is **not** part of §3.4, which fixes the filters and requires exclusions to be counted per cell and generator. It failed in four cells:

    | Cell | Kept rate |
    |---|---|
    | IN-phish-L3 | 0.327 |
    | IN-legit-L3 | 0.734 |
    | IN-legit-L2 | 0.741 |
    | EXT-phish-L3 | 0.775 |

  - The failure marked the kernel as errored.
  - The outputs are accepted as produced. There is no regeneration and no resampling, because §3.4 is a single pass.
  - Every exclusion is reported per cell and reason. The main reasons are changed placeholders and a body-length ratio outside 0.5–2.0.
  - A descriptive attrition analysis is added (secondary): kept versus excluded parents, by source, label, length and number of placeholders. Paired endpoints use kept pairs only, as before.
  - The exact outputs are frozen as the private Kaggle dataset `ddipra/phishbench-03-qwen2-5-7b-outputs`. Their content SHA-256 is committed in `results/03_generation/qwen2.5-7b/private_files_sha256.json`.
- *Gate for future runs:* the builder-level gate is replaced by protocol-faithful gates:
  - privacy;
  - every task attempted;
  - the first-batch fail-fast (deviation 6).

  Cells with a kept rate below 0.80 are listed in the run manifest for reporting, but they do not block the run.
- *Phi-3.5-mini: float16.*
  - The float32 run (deviation 6) reached 3,725 of 4,845 tasks in 11.8 h. Kaggle's 12-hour limit then stopped it, before any output was written.
  - Phi is re-run in float16, like Qwen and OLMo, with `remove_invalid_values=True` and the first-batch fail-fast.
  - The KV-cache budgets now use the memory left after the weights: 12 GB for Phi and 10 GB for OLMo. This changes only batch sizes. Batch formation and per-batch seeding (deviation 2) are unchanged.
  - A 10.5-hour time guard stops new batches before the limit, so finished work is never lost.
- *Inputs:* Kaggle datasets decompress `.gz` files on upload. Downstream notebooks therefore accept `.jsonl.gz` or `.jsonl` and verify the SHA-256 of the **uncompressed** content.
- *Why:* to follow §3.4 as written, and to make generation feasible within Kaggle's limits.
- *Results affected:* no detector has been trained or scored. Phi's generation numerics change from float32 to float16. Attrition is reported in full.

**Deviation 13 (2026-11-27, before any detector is trained or scored): how 07 applies the §3.5 rule.**
- *What changed:* §3.5 says a generator whose label preservation is below 90% has its RW results reported only as sensitivity analysis. It did not say how the confirmatory endpoints implement this.
  - 07 now runs only after 04-score, as the planned order N17 then N20 implies. It reads the committed `results/04_human_validation/score/decisions.json`.
  - **Primary analysis.** Every quantity that contains RW (L3) output pools only the generators that passed:
    - PE1, the L3-versus-L0 equivalence test;
    - PE0, the dose–response, because L3 is one of its levels;
    - the AI-legitimate and phishing pools of PE3, criteria (a) and (b), and the attacker-benefit L3 measure.
  - PE2 (DN, L4) is not an RW result, so it always uses both test generators.
  - **Sensitivity analysis.** If any generator fails, the same endpoints are also computed with all generators and labelled `sensitivity_all_generators`.
  - The §7 claims use the primary rows. If no generator passes, PE1 is "not estimable".
- *Why:* to apply §3.5 mechanically, once, inside the single confirmatory run, rather than adjusting results afterwards.
- *Results affected:* none yet. Both scenarios were verified on synthetic sealed inputs (all generators pass; one generator fails).

**Deviation 14 (2026-11-28, before any detector is trained or scored): out-of-memory recovery bug, safer batching, continuation of partial runs.**
- *Observed:* Phi run 1 (float16) stopped at the 10.5-hour time guard. Of 4,845 tasks it had kept 2,915, while 766 had not run and 374 were recorded as `oom`.
- *Cause of the `oom` tasks:* a software bug, not a property of the emails. The recovery code split an out-of-memory batch and retried the halves *inside* the exception handler. The retained traceback kept GPU memory allocated, so every smaller retry also failed. Qwen had no `oom` tasks and is unaffected.
- *What changed:*
  1. Recovery now happens after the exception handler exits, with garbage collection and a cache flush.
  2. The KV-cache budgets leave headroom for outputs longer than the batching estimate: Phi 9 GB, OLMo 7 GB.
  3. A **continuation mode**:
     - It reads one previous partial run of the same generator and keeps all of its kept records and §3.4 exclusions.
     - It generates only the tasks lost to technical failures (`not_run_time_limit`, `oom`), using the previous run's model and embedder revisions.
     - It writes one merged output.
     - Its first-batch check tests for garbage output only (unparseable or non-English), because the redo set holds the longest emails.
  4. Cosine-filter exclusions (`low_similarity`) are now also written to the list of rejected IDs.
- *Applied to:*
  - Phi: run 1 continues in kernel `03-generation-phi-3-5-mini-cont`. Downstream steps read Phi only from that kernel.
  - OLMo: version 2, launched with the bug, was cancelled by the owner and is re-run fresh.
  - Run 1's partial outputs are committed for transparency under `results/03_generation/phi-3.5-mini-run1-partial/`.
- *Verified:* a local dry run with a small model went through a partial run and then a continuation. The continuation redid 18 of 24 tasks. Afterwards kept + rejected = 24 unique IDs, with no technical failure left.
- *Why:* technical failures must not masquerade as §3.4 quality exclusions, and §3.4 is a single pass, so tasks that already received a §3.4 verdict are never regenerated.
- *Results affected:* Phi and OLMo generation only. No detector has been trained or scored.

**Deviation 15 (2026-11-28, before any extension data is collected or generated, and before any detector is trained or scored): two pre-specified EXPLORATORY extensions.** Timestamped by Zenodo 10.5281/zenodo.24629702 (`v0.2-extensions`, D026).

They answer two foreseeable criticisms:
- the external human email is old (Enron 2001, Clinton 2009–12);
- the open generators are small (3.8B and 7B).

They are **exploratory**. They never enter the §7 claim table or the Holm families of the primary endpoints. Each is reported in its own clearly labelled section. Both use only free resources.

*E1 — newer human legitimate email (cell EXT3).*
- **Source:** public Apache Software Foundation mailing-list archives (lists.apache.org, Pony Mail mbox API, under the ASF Public Forum Archive Policy). Text is never redistributed. Sample IDs are `EXT3:` plus the first 16 hex characters of SHA-1(Message-ID).
- **Lists (12, fixed):** user@spark, users@kafka, user@flink, user@hadoop, user@cassandra, users@tomcat, users@httpd, dev@httpd, dev@airflow, general@incubator, dev@community, users@maven.
  - A list that returns no messages is skipped and reported, with no substitution.
- **Window:** 2019-01 to 2022-10, which ends before ChatGPT's release on 2022-11-30.
- **Months:** 6 per list, drawn with a seeded sample (seed 2026) from the 46 months in the window.
- **Messages kept:** thread starters only, meaning no In-Reply-To or References header.
- **Messages excluded:**
  - automated senders: address or name containing jira, git, github, bot, notification, noreply, jenkins, buildbot or commits;
  - subjects starting with [jira], [GitHub], [CI], [VOTE] or [RESULT];
  - patches and diffs;
  - bodies whose lines are more than 30% stack trace or code.
- **Filters, as for the other human cells:**
  - 20–1,500 words, English;
  - decontamination against R1 and R2 training and validation (exact plus MinHash Jaccard ≥ 0.80);
  - within-cell near-duplicate removal.
- **Sample:** n = 500, seeded, with at most 60 per list.
- **Generation:** L3 and L4 by the two test generators (Qwen2.5-7B, Phi-3.5-mini), with the frozen prompts, decoding and §3.4 filters.
- **Endpoints (exploratory), for D2 and D5 under R1, plus descriptively for all detectors:**
  - X1a: paired ΔFPR, EXT3 L3 versus L0, pooling the generators that passed §3.5 (deviation 13).
  - X1b: paired ΔFPR, EXT3 L4 versus L0, pooling both generators.
  - X1c: FPR(EXT3-L0) − FPR(EXT-L0), from an unpaired bootstrap (era and domain shift).
  - **Statistics:** 90% and 95% cluster-bootstrap CIs, exact McNemar, and TOST ±3 pp reported descriptively.
- **Disclosure:** one month of one list (dev@httpd, 2020-05) was downloaded on 2026-11-28 only to check that the API returns mbox data (HTTP 200, 103 messages). No message content was read or analysed.

*E2 — a larger open generator (scale within one family).*
- **Model:** `Qwen/Qwen2.5-14B-Instruct` (Apache-2.0), loaded in 4-bit NF4 (bitsandbytes, float16 compute) so that it fits 2×T4. The revision is pinned at first download. Prompts, decoding and the §3.4 filters are unchanged.
- **Parents:** 400 EXT-legit-L0 parents, a seeded sample from all 1,000 that does not depend on the 7B outputs.
- **Levels:** L3 and L4.
- **Role:** test-side only; never used for training or mitigations.
- **Endpoints (exploratory), for D2 and D5 under R1:**
  - X2a and X2b: paired ΔFPR, 14B L3 and L4 versus L0.
  - X2c: the scale contrast. It is the mean over parents with kept outputs at both scales of [decision(14B) − decision(7B)], for L3 and for L4, with a cluster-bootstrap 95% CI.
- **Caveat:** 4-bit quantisation is a confound of scale. It is reported as a limitation.

*Common to E1 and E2:*
- Manipulation check and attrition reported as in deviations 5 and 12.
- No human validation, which is a stated limitation.
- 05 and 06 score the extension cells in the same sealed runs as everything else.
- 07 computes the extension endpoints once, in a separate exploratory section.

**Deviation 16 (2026-11-29, before any item is rated and before any detector is trained or scored): a short human-validation stratum is taken whole.**
- *Finding:* after §3.4 filtering, the IN-phish-L3 cell holds fewer kept rewrites than the 50 per stratum set in deviation 9: Qwen2.5-7B has 48 and Phi-3.5-mini has 47. Every other RW stratum has 80 or more.
- *Rule:* a stratum with fewer kept outputs than its target is sampled as a census (all kept outputs). No other stratum is enlarged to compensate, so no stratum is over-weighted.
- *Sample:* 395 RW items (Qwen 198, Phi 197) and 100 DN items. Within IN-phish, Phi reuses 15 parents that Qwen also uses, because disjoint parents are not possible there; this is counted and reported, as deviation 9 requires.
- *Effect on §3.5:* the label-preservation rate per generator rests on 197–198 instead of 200 items, so the rule and its threshold are unchanged.
- *Why:* deviation 9 fixed the stratum size but not the case of a stratum that is smaller than its target.

**Deviation 17 (2026-11-29, before any detector is trained or scored): a CUDA fault no longer loses a generation run.**
- *Finding:* the first E1 run of Qwen2.5-7B (EXT3) ran out of GPU memory at batch 22 of 33 (672 of 1,000 tasks done). The recovery's `torch.cuda.empty_cache()` then raised "CUDA error: unspecified launch failure". That error poisons the CUDA context, so the kernel stopped and wrote no output. The deviation-14 recovery had not met a real out-of-memory event before: the Phi continuation and OLMo had none.
- *Safety net:*
  - A CUDA error raised by a batch stops generation. That batch and every later one are recorded as `not_run_cuda_error`.
  - The cosine filter then runs on CPU, and the outputs are written with status `PARTIAL_CUDA_ERROR`.
  - `not_run_cuda_error` joins the technical retry reasons, and continuation is also available for the extension task sets (`ext3-cont`, `e2-cont`). A continuation redoes exactly those tasks with the same model and embedder revisions.
  - §3.4 quality exclusions are never redone.
- *Headroom:* Qwen2.5-7B's batching KV budget is lowered from 6.0 to 4.5 GB, as deviation 14 did for Phi and OLMo. This affects only the EXT3 run, because the main Qwen run is complete. Batching changes run time, not the decoding settings.
- *Re-run:* the lost EXT3 Qwen run produced no data and is re-run from the start.
- *Checked:* a dry run injected a CUDA fault at batch 2. The run ended `PARTIAL_CUDA_ERROR` with every task kept or excluded with a reason, and an `ext3-cont` run redid exactly the 11 tasks not run and completed.

**Deviation 18 (2026-11-29, before any detector is trained or scored): an exploratory dose analysis based on measured change.** Deviations 16–18 are timestamped by Zenodo 10.5281/zenodo.24653349 (`v0.3-prescoring`, D033).
- *Finding:* the manipulation check (deviation 5) expected the similarity order L1 > L2 > L3 > L4. It found L1 > L3 > L2 > L4 for both test generators. Median cosine to the parent on EXT legitimate mail:
  - Qwen: L1 0.99, L2 0.95, L3 0.98, L4 0.54.
  - Phi: L1 0.98, L2 0.89, L3 0.95, L4 0.48.
  The instructed level is therefore not an ordinal measure of how much the text changed between L2 and L3. One likely reason is that the §3.4 cosine filter removes the most-changed L3 outputs.
- *What is added (EXPLORATORY, never in the §7 claims or the Holm families):* X3, computed in 07 at τ5 for D2 and D5 under R1, on the PE0 parents (EXT legitimate, complete L0–L4), for the primary generator pool and, where §3.5 makes it differ, for all test generators.
  - The measured change is d = 1 − cosine(parent, output), from the embedder of the §3.4 filter (`all-MiniLM-L6-v2`, the revision recorded in the 03 manifests) on the detector input text. d = 0 for L0.
  - **X3a:** PE0's GEE logistic model with the level score replaced by d in SD units, with generator as a covariate, clustered by parent. Reported as the odds ratio per SD of change with a 95% CI, on L0–L4.
  - **X3b:** the same on L0–L3. This excludes from-scratch writing and isolates the amount of rewriting from AI-authored content.
  - **X3c:** the median d per level on the analysed parents.
  - **X3d:** quintiles of d among the L1–L4 outputs. For each quintile, the paired false-alarm change (output minus its parent at L0) with a 95% cluster-bootstrap CI and the level mix.
- *Reading:* a positive X3a/X3b slope means false alarms grow with the amount of change, whatever the instructed level. A flat slope with a high L4 means content or genre. Flat throughout means source shift. PE0 keeps its pre-registered form and is read alongside X3.
- *Checked:* 07 dry runs on synthetic scores, with both generators passing §3.5 (16 X3 rows) and with one failing (32 rows), all gates passing; the output holds aggregates only.
- *Why now:* the analysis is fixed before any detector has been trained or scored. It is timestamped together with deviations 16 and 17 by a Zenodo release (`v0.3-prescoring`) before 05 runs.

**Deviation 19 (2026-11-29, after the sealed 05-classical run and before 07 has opened any seal): amendments after an external pre-results methodological review.** Timestamped by Zenodo 10.5281/zenodo.24654756 (`v0.4-prescoring`, D035).
- *Context:* an external review of the study plan recommended changes. The reviewer had no access to any score. At this point:
  - the only detector run (05-classical) has written sealed scores that no one has seen;
  - 06, the 05 transformer shards and 07 have not run.

  Every change below concerns the evaluation in 07 and the reporting, not training or scoring.
- *(a) Statistical correction.* Pairs pooled over generators (or over cells, as in PE3) share their parent, so the exact McNemar test, which assumes independent pairs, is anti-conservative there.
  - The parent-clustered McNemar test (Durkalski, Palesch, Lipsitz and Rust, Stat Med 2003;22:2417–2428) replaces it wherever pairs are pooled: the PE0 level contrasts, the PE2 decision, the "increase" evidence for PE1, PE3 criterion (a), and X1–X2.
  - With one pair per parent it equals the uncorrected McNemar statistic.
  - The exact test is kept where each parent contributes one pair (generator-specific results).
  - The Holm families are unchanged.
- *(b) Claim wording (§7).* The decision structure is unchanged; only the wording becomes more conservative:
  - equivalence within ±3 pp is not stated as "no effect";
  - an undetected composition effect is not proof of its absence;
  - the source-shift row reads "consistent with source shift" and states that source shift is not shown to be the sole cause;
  - every claim is qualified as conditional on quality-filtered AI outputs;
  - a negative ΔFPR for composed mail is reported with the security caveat that recall is judged separately.
- *(c) Categorical dose analysis (secondary).* Beside PE0's ordinal trend, a GEE with the level as a categorical factor (reference L0), the same covariates and clustering, and a joint Wald test. Odds ratios per level are reported with robust 95% CIs. This makes no ordinal assumption, which matters because L2 changed the text more than L3 (deviation 18).
- *(d) Equivalence margin.* ±3 pp stays primary. The rationale is operational: at a 5% baseline FPR, +3 pp means 300 more false alerts per 10,000 legitimate emails (800 instead of 500, a 60% rise in alert load). That is the smallest change we judge relevant for a mail-filter operator. TOST results at ±1 and ±2 pp are reported as sensitivity, together with the absolute change in alerts per 10,000.
- *(e) Mitigations.*
  - Criterion (a) is unchanged and already precise: a point estimate ≤ −10 pp, a 95% CI below 0, and a Holm-adjusted p < 0.05.
  - When the M0 baseline FPR on the pooled AI-legitimate cells is below 10%, criterion (a) is reported as "not attainable (floor)", never as failed or relaxed.
  - An exploratory relative criterion (≥ 50% relative reduction with a 95% CI below 0) is reported beside it and never replaces it.
- *(f) Generator-specific results.* PE1 and PE2 per generator are reported as secondary and not multiplicity-adjusted. Each carries its §3.5 role.
- *(g) Sensitivity analyses and diagnostics (07 §5b; never in the claims or the Holm families):*
  - **S1** attrition bounds: FPR and ΔFPR over every EXT legitimate parent, with each filtered output counted as not flagged (lower bound) and flagged (upper bound).
  - **S2** outputs rejected only as identical to their input (nothing to fix) counted as unchanged, with the decision equal to L0. PE0's trend and the L3 contrast are recomputed.
  - **S3** containment leakage: a test parent whose 5-word shingles are ≥ 80% contained in a single training or validation email of any regime (for example, quoted in a reply) is flagged. PE1 and PE2 are recomputed without flagged parents. This complements the §3.3 exact and near-duplicate decontamination, which links whole messages.
  - **S4** source separability: the 5-fold CV AUC of a TF-IDF classifier that tells IN from EXT (legitimate and phishing), and Enron from Apache. It is diagnostic only and selects nothing.
  - **S5** calibration slope and calibration-in-the-large on validation, EXT and IN, plus 10-bin reliability data for reliability diagrams.
  - **S6** false-alarm profile of human EXT originals by length tertile, URL presence and placeholder count, with Wilson CIs.
- *(h) Human validation.*
  - DN plausibility is also reported by source; RW rates by source and original label were already reported.
  - Optional: if a rater from outside the author team is found before 07 runs, they rate a stratified 100-item subset. Agreement with the final answers is reported separately, and this rater never changes the §3.5 decisions.
  - An audit of outputs rejected by the filters is not possible, because the text of rejected outputs was never stored (privacy by design). S1 bounds the possible effect of that attrition instead.
- *(i) Licences.* `paper/DATASET_LICENSES.md` records each source's terms, personal-data status and what is released. The Greco24 licence is corrected to CC BY-NC-SA 4.0 (the Kaggle record, checked 2026-11-29); §2.1 had "no licence stated". The use is unchanged: evaluation only, no redistribution.
- *(j) Not adopted, and stated as limitations:* adding a closed frontier model, a new generator family or a new contemporary legitimate corpus. Each needs new data collection or generation and is outside the pre-registered scope. E1 and E2 partly address the last two.
- *Checked:*
  - unit tests for the clustered McNemar test (equality with the uncorrected statistic for single pairs; invariance to a duplicated parent), the categorical GEE and the calibration statistics;
  - 07 dry runs in both §3.5 scenarios with all gates passing. A planted training email that quotes a test parent was flagged by S3, and an identical-output rejection was filled by S2.
- *Timing:* deviations 16–19 are pre-scoring amendments, made before any score was seen. Deviation 19 is timestamped by a Zenodo release (`v0.4-prescoring`) before 07 runs.

**Deviation 20 (2026-11-29, before 07 has opened any seal): every available pair is the primary basis; the complete case becomes a sensitivity analysis.** Timestamped by Zenodo 10.5281/zenodo.24654993 (`v0.5-prescoring`, D038).
- *Finding (design-stage precision, `docs/PRECISION_PLAN.md`, generation outputs only, no score):* the 07 code had analysed PE0–PE2 only on parents whose L1, L2, L3 and L4 outputs all passed §3.4. The protocol does not require this; §6 defines the endpoints as paired within parent. That complete case keeps 819 of 1,000 EXT legitimate parents for Qwen2.5-7B but only 397 for Phi-3.5-mini, against 866 and 586 with a kept L3 output. It discards data and selects most strongly, keeping only parents that passed the filters at every level. The external review asked for the complete case as a sensitivity analysis, not as the primary basis.
- *Change:*
  - **PE1** pairs every parent with a kept L3 output with its own L0 decision: 1,452 pairs on 932 parents, against 1,216 on 871 in the complete case.
  - **PE2** does the same for L4: 1,988 pairs on 1,000 parents.
  - **PE0's** GEE uses every available decision, each parent contributing L0 and the levels it kept. Its level contrasts use the available pairs per level.
  - Generator-specific results, X3, S2 and S3 use the same basis.
  - Every endpoint is also reported on the complete case, labelled `<analysis>|complete_case`. These rows are never used for the claims.
  - Clustering by parent (cluster bootstrap and clustered McNemar, deviation 19), the Holm families, the margins and the claims logic are unchanged.
- *Precision gain at 10% discordance:* TOST power at ±3 pp rises from 0.51 to 0.64 (pooled, design effect 2) and from 0.19 to 0.49 (Phi alone).
- *Checked:* 07 dry runs in both §3.5 scenarios, all gates passing. A parent missing one generator's L1 output entered the L3 pairs on the available basis and was excluded on the complete case, as intended.
- *Timing:* made before any score was seen. It is timestamped by a Zenodo release (`v0.5-prescoring`) before 07 runs.

**Deviation 21 (2026-11-30, before 07 has opened any seal): date correction for the Nazario 2022 phishing.** Timestamped by Zenodo 10.5281/zenodo.24783153 (`v0.6-prescoring`, D051).
- *Finding:* §2.1 states that the `phishing-2022` messages "were collected before ChatGPT". The archive file (SHA-256 `a6291e2cb990…`, equal to the committed receipt) also holds messages dated after ChatGPT's public release on 30 November 2022. Of the 142 messages in EXT-phish-H, 9 are dated after that day and 2 on it; one date cannot be parsed.
- *Correction:* EXT-phish-H is described as "messages in the 2022 archive, treated as human-written by convention; 11 of 142 are dated on or after ChatGPT's public release". The same wording is used in the manuscript. No cell, label, threshold or model changes.
- *Sensitivity (S7):* 07 §5b also reports recall at τ5 on EXT-phish-H without the 11 IDs listed in `docs/nazario2022_dates.json` (D2 and D5, M0). The list comes from `scripts/check_nazario_dates.py`, which reads only message dates, checks the file hash against the committed receipt, and writes counts and IDs, never text.
- *Why now:* the check was made while drafting the paper, before any score has been seen. It is a factual correction of the protocol text. Nothing in the locked test set changes.

**Deviation 22 (2026-11-30, before 06 has run and before 07 has opened any seal): format-matched analysis of the external legitimate emails.** Timestamped by Zenodo 10.5281/zenodo.24783153 (`v0.6-prescoring`, D051).
- *Finding.* All 1,000 EXT-legit-L0 emails are lower-case and tokenised, as the compilation distributes them: no upper-case letter, and every sentence mark preceded by a space. No other human test cell has this format. The kept AI versions (L1–L4) have ordinary casing and spacing at every level. The audit (`scripts/check_surface_format.py`, `docs/surface_format.json`) reads texts only. No score has been seen.
- *Consequence.* For detectors with a case-sensitive tokeniser (D5 RoBERTa, D6 Granite) the contrast between L0 and L1–L4 combines AI assistance with restored formatting, and the source effect H2 combines source with format. D1–D3 lower-case their input and use word tokens only.
- *Format function.* `textnorm.format_match` lower-cases a text and puts spaces around every punctuation mark. Applied to the originals it changes white space only: 95.4% of the bodies are reproduced exactly, and all of them when white space is ignored.
- *New sealed run `05-format`.* D1–D3 (R1, R2), D4 (R1) and D5 (R1, R2), without mitigation, are trained again with the same data, seeds, settings and pinned weights, under the tag `M0fm`. They score 14 cells twice, as written and format-matched:
  - EXT-legit L0, L1–L4 of both test generators, and L3/L4 of the 14B model;
  - IN-legit-L0, EXT2-legit-L0 and EXT3-legit-L0, which measure the effect of the format alone.
  - Thresholds come from validation as before. The run reports how closely the retrained models reproduce the validation numbers of the sealed ones.
- *06.* D6 also scores format-matched copies of EXT-legit L0, L3 and L4, IN-legit-L0 and EXT2-legit-L0. 06 also estimates its run time after validation and stops at once if it would exceed 10.5 h.
- *07, new section 5c (`format_matched.csv`).* On both text formats, for D2 and D5 under R1 and R2: PE0, PE1 and PE2 with the same tests, clustering, margin and Holm families; and the paired difference between the two formats. Also: the effect of the format alone on human emails, H2 with the format held equal, the agreement of the retrained with the sealed models, and the same contrasts for D1, D3, D4 and D6 (descriptive). H2 and the per-cell metrics of the pre-registered models are unchanged. S6 also recognises tokenised links.
- *Rule.* The pre-registered endpoints and their decisions stay as they are. A claim about AI assistance is stated for a detector without qualification only if the original-format and the format-matched analysis give the same row of the §7 table. If they differ, the format-matched row is the reported claim, and the difference is reported as an effect of restored formatting.
- *Not fixed by this deviation, and stated as limitations.* Links and addresses in the tokenised text do not match the placeholder patterns, so only telephone numbers were protected in EXT legitimate email. Cue intervention I2 (remove URLs) changes few EXT originals. The generators saw lower-case input.
- *Checked.* Unit tests (the function is idempotent, keeps every non-space character, and leaves the features of the TF-IDF detectors unchanged); a dry run of `05-format`, where D1–D3 scores were identical on both formats; and 07 dry runs in both §3.5 scenarios, all gates passing.
- *Timing.* Made before any score was seen. It is timestamped together with deviation 21 by the next Zenodo release, before 07 runs.

**Deviation 23 (2026-11-30, before any item of the real sample is rated): rating workbook defect and a second practice round.** Timestamped by Zenodo 10.5281/zenodo.24783153 (`v0.6-prescoring`, D051).
- *Finding.* Text cells that start with "=" (raw MIME-encoded subjects) were stored in the workbooks as spreadsheet formulas, which Excel drops or repairs. One practice item (P-RW-02, whose original also has no body) was unreadable, and one subject in the real sample is affected (RW-190, the subject of the original).
- *Fix.* `write_workbook` stores such cells as text. The two real workbooks, which nobody has rated, were corrected with `scripts/human_validation.py fix-workbook`. Every cell value is unchanged, the drop-down lists are kept, and no item, order or key changes.
- *Practice round 1 (20 items).* Agreement on the 19 readable items: (a) 11/11; (b) 8/11 (kappa 0.00); (c) 6/11 (kappa 0.20); DN 4/8 (kappa 0.00). The answers are in `results/04_human_validation/practice/practice_ratings.csv`. As fixed in deviation 11, they enter no statistic.
- *Change.* A second practice round of 20 new items precedes the real rating. RW items are GPT-4o rewrites of R1 **training** parents with a readable original and rewrite (20–300 words), so they cannot be in the real sample, which uses test parents only. DN items are LLMGen and Greco24 legitimate emails not used in round 1 (seed 2027). The raters discuss the disagreements of round 1 first. The guide may be clarified once, as deviation 11 allows; its definitions and answer options do not change.
- *Why.* The first round showed that the definitions were not yet applied in the same way, and it contained a broken item.
- *Results affected.* None. Procedure only.
- *Addendum (2026-12-02).* Round 2 did not reach consistent use of the definitions (D048), so a third practice round of 20 new items follows, drawn in the same way with seed 2028 and with no overlap with rounds 1 and 2. Procedure only.

**Deviation 24 (2026-12-09, after 07 run 1 was cancelled before completion and before any result was seen): two pre-specified EXPLORATORY extensions and a reusable test kit.** Timestamped by Zenodo 10.5281/zenodo.24995763 (`v0.7-prescoring`, D056).
- *Context.* 07 run 1 was cancelled by the owner about 21 minutes after it started; its output and log were not downloaded or viewed, and the owner confirmed that nobody looked at the live log (D054). No result of the study has been seen. The extensions below are therefore fixed before any result, like deviations 15 and 18, and they are exploratory: never in the §7 claims or the Holm families.
- *G3 / X5: a third model family.* `mistralai/Mistral-7B-Instruct-v0.3` (Apache-2.0, ungated, a family different from every other generator, the judge and the training generator) writes L1–L4 for the 1,000 EXT legitimate parents with the frozen prompts, decoding and §3.4 filters (notebook 03, task set `g3`). A new sealed run `05-gen3` trains D1–D3 under R1 and D5 under R1 (five seeds) again, under the tag `M0g3`, and scores EXT L0 and the G3 cells as written and format-matched (deviation 22). 07 reports, for D2 and D5: the PE0 trend, the paired change of each level against L0 with clustered McNemar and TOST at ±3 points (descriptive), on both text formats, and the agreement of the retrained models with the sealed ones on EXT L0. No human validation of the G3 outputs (a stated limitation, as for E1 and E2).
- *X4: what drives false alarms.*
  - X4a: the fitted TF-IDF models D1 and D2 (R1) of `05-gen3` are sealed with the scores. For EXT legitimate originals, 07 reports the word features whose contribution (weight × TF-IDF value) is largest in the originals flagged at τ5 compared with those not flagged, and (X4b) the features whose contribution changes most between an AI version and its own original, per level. Only features that occur in at least 20 EXT originals and contain no digit are reported, so no rare string leaves the run.
  - X4c: a fixed cue lexicon (links, credentials or account words, money or payment, urgency or deadlines, action requests, attachments; regular expressions in the 07 parameters). For D2 and D5: the false-alarm rate of EXT originals with and without each cue (Wilson CI), and the share of AI versions that add or remove each cue, with the false-alarm rates in those pairs.
- *Test kit (no new analysis).* The paired AI-assistance test is documented for reuse with other detectors (`docs/TEST_KIT.md`): the cells, the identifiers, the prompts, the filters and the statistics, and how to run them on a new detector.
- *07 run 2.* 07 is run again only after `03-g3` and `05-gen3` have finished and this deviation is timestamped on Zenodo. The paper reports that run 1 was cancelled before completion and that nothing of it was seen.
- *Checked.* 07 dry runs in both §3.5 scenarios with all gates passing (new gates: `x5_model_family_computed`, `x4_false_alarm_features_computed`); a dry run of 03 in task set `g3` with a small model (24 tasks, status COMPLETED); a dry run of `05-gen3` (8 models, both TF-IDF models sealed, TF-IDF scores identical on both text formats).


**Deviation 25 (2026-12-18, after the results of 07 were seen): registered secondary metrics that 07 had omitted, and a descriptive table of mitigation effects by kind of email.** Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Finding.* §6 registers AUPRC, the Brier score, ECE (10 equal-width and 15 equal-mass bins) and risk–coverage for every detector, cell and regime. Notebook 07 did not compute them. This was noticed on 2026-12-18 while the manuscript was checked, after the results had been seen.
- *Fix.* `scripts/secondary_metrics.py` computes them from the committed per-email scores of 07 run 2 (no new scoring, no change to any score, threshold or decision) and writes `results/07b_secondary_metrics/`. Its AUROC values equal those of 07 wherever both exist.
- *Choices the registration left open, made after the results were seen.* Each legitimate cell is paired with the phishing cell of its source. Confidence for risk–coverage is the distance of the score from τ5 on the logit scale.
- *Descriptive table.* PE3 criterion (a) pools rewritten and composed Enron email with LLMGen, and criterion (c) uses in-source email only. The paper also shows the registered per-cell FPR of M0, M1, M2 and M5. It shows that M5 passes for D5 while raising false alarms on human and rewritten external email. The PE3 decisions stay as registered; the paper does not recommend M5 and says that this departs from the pre-stated guidance mapping.
- *Results affected.* No primary endpoint, claim or PE3 decision. All of this is descriptive.

**Deviation 26 (2026-12-18, after the results of 07 were known, before any new detector was trained): three newer detectors and a side-by-side table of all detectors.** Exploratory. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Context.* A check of the manuscript against recent papers found that the detectors (§4) include no recent encoder and no LLM fine-tuned for the task. The question is whether the main findings also hold for such detectors. D2 and D5 stay the primary detectors, and no endpoint, claim, threshold or PE3 decision changes.
- *D7 and D8.* DeBERTa-v3-base and ModernBERT-base, with the frozen recipe of D5 (256 tokens, learning rate 2e-5, batch 16, at most 4 epochs, best validation epoch, five seeds 2026–2030, mean probability), under R1 and R2, without mitigation.
- *D9.* Granite-3.1-8B-Instruct, the model of the zero-shot judge D6, fine-tuned on R1 with QLoRA: 4-bit NF4, rank 16, alpha 32, dropout 0.05 on the attention projections, learning rate 1e-4, batch 16, 2 epochs, best validation epoch, seeds 2026–2028, mean probability. Prompt and score are those of D6; the email window is 512 tokens (256 from the head, 256 from the tail). D9 scores a fixed subset of cells (human and L1–L4 Enron, the other human cells, human and AI-rewritten phishing, and format-matched L0, L3 and L4).
- *Analysis, fixed before training.* `scripts/detector_comparison.py`: thresholds at 5% validation FPR as in §4; FPR and recall per cell; the paired differences L1 to L4 against L0 with both generators pooled, all available pairs and the parent-clustered bootstrap of 07; the format-matched L3 and L4 differences. No hypothesis test is added. The script reproduces the published PE1 and PE2 values of D2 and D5.
- *Reporting rule.* All three detectors are reported whatever they show, including results that do not agree with those of D2 and D5. A detector is left out only if its training fails technically, and then the failure is reported. No setting is changed after a score has been seen.
- *Table.* The paper gets one table with every detector (D1–D9). The values of D1, D3, D4 and D6 come from the sealed runs of 05 and 06 and were already computed by 07.

**Deviation 27 (2026-12-18, after the results of 07 were known, before this model scored any email): a second zero-shot judge (planned, not completed).** Exploratory. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Context.* D6 is the only zero-shot judge, and its result (few false alarms, also on composed email) rests on one model. The owner asked for a second one that runs without cost. D10 is `openai/gpt-oss-20b` (Apache-2.0, open weights, revision 6cee5e81ee83917806bbde320786a8fb61efebee). It stands for itself only, not for ChatGPT or any other closed service.
- *What was known.* The results of D1–D6, and the training logs of D7–D9 (loss and validation AP). No test-cell score of D7, D8 or D9 had been opened.
- *Same as D6.* The prompt, the email window (1,536 tokens: 1,024 from the head, 512 from the tail), the score (probability of "phishing" against "legitimate" at the first answer token) and the thresholds at 5% and 1% validation FPR.
- *Different from D6.* The model's own chat format and released MXFP4 weights. The score is read at the start of the answer channel, so the model gives no reasoning first; with reasoning it could perform differently. The date that the chat format adds to the prompt is fixed at 2026-12-18.
- *Cells.* The fixed subset of D9 (deviation 26), including the format-matched cells.
- *Analysis and reporting rule.* Those of deviation 26: the same script, no hypothesis test, reported whatever it shows. A technical failure is reported, and no setting is changed after a score has been seen. D10 joins the table of all detectors. No endpoint, claim, threshold or PE3 decision changes.
- *Outcome (added 2026-12-18).* D10 was not completed and has no results. With the released computation, scoring would have taken about 35 hours on the two T4 GPUs, above the 9-hour limit of the notebook. A faster computation of the same model did not meet two agreement rules, each written before its check (the second after the first had failed), so it was not used. No test email was scored. Details: decision log, D066 to D070.

**Deviation 28 (2026-12-18, after the results of 07 and of D7 and D8 were known, before any value of this analysis was computed): a threshold set on local human email.** Exploratory. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Context.* The paper recommends that a threshold be validated on the mail stream where the detector runs, but no analysis showed what this achieves. The existing scores can answer it; no detector is trained or scored again.
- *What was known.* The false-alarm rates at τ5 and the AUROC values. Because most detectors rank human external email well against phishing, fewer false alarms on human email are expected. No threshold of this analysis had been tried.
- *Method.* `scripts/local_threshold.py`. For each detector without mitigation and each external human source (Enron, Clinton, Apache; Enron also format-matched), 50, 100 or 200 original emails are drawn at random and set the threshold with the rule of τ5 (at most 5% of them flagged). The threshold is tested on the emails whose originals were not drawn, on the AI versions of those emails (both generators pooled) and on the human, AI-rewritten and modern phishing cells. 1,000 draws, seed 2026. The fixed τ5 is evaluated on the same test emails.
- *Reported.* For each size: the mean over the draws and the range of the middle 95% of the draws, for false alarms by level, the paired change of each level against L0, and recall. The size of 200 is the one shown in the paper. No hypothesis test.
- *Reading rule, fixed now.* Local calibration is called sufficient for a kind of email if the mean false-alarm rate is at most 10% and no phishing cell loses more than 2 points of recall (the margin of PE3). It is reported whatever it shows. It is not a new mitigation in the sense of PE3 and changes no endpoint, claim or decision.
- *Detectors.* D1 to D8 now; D9 and D10 are added with the same script when their runs end.

**Deviation 29 (2026-12-18, after all results, including those of deviation 28 and of D9, were known, before any value of this analysis was computed): one combined detector.** Exploratory. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Context.* No tested remedy is sufficient for composed email. The owner asked for one proposed solution. The existing scores can test it; no detector is trained or scored again.
- *What was known.* At the fixed threshold, D5 with M2 flags 37.1%, 29.3% and 74.4% of the human, rewritten and composed Enron emails. The zero-shot judge D6 flags few composed emails (3.4%) but finds only 90.8% of the modern phishing. D5 and D6 alone with a local threshold are not sufficient (deviation 28). D5 with M2 and a local threshold, and any combination of scores, had not been computed. The choice of the parts was made after seeing these results, so this analysis can suggest a remedy but cannot confirm it.
- *Method.* `scripts/combined_detector.py`. The proposed detector is D5 with M2 (R1, five-seed ensemble) together with D6. Local human emails are drawn as in deviation 28. On these emails the logit of each score (clipped to 0.000001 to 0.999999) is standardised by its mean and standard deviation, the two values are averaged with equal weights, and the threshold of 5% is set. Nothing is tuned and no other combination is tried. Sources: Enron (L0 to L4), Clinton (L0), Apache (L0, L3, L4). Sizes 50, 100 and 200; 1,000 draws; seed 2026.
- *Parts shown for comparison only.* With the same local threshold: D5, D5 with M2, D6, and D5 + D6.
- *Success rule, fixed now.* With 200 Enron emails, the mean false-alarm rate is at most 10% at every level L0 to L4, and no phishing cell (in-source human, external human, AI-rewritten, modern) loses more than 2 points of recall against D5 without mitigation at its fixed threshold. Clinton and Apache are read with the same rule and reported, but do not decide.
- *Reporting rule.* The result is reported whatever it shows. If the rule is met, the paper calls the combination promising, not confirmed, unless it is tested on email that was not used anywhere in this study. If it is not met, no second combination is tried. No endpoint, claim or PE3 decision changes.

**Deviation 30 (2026-12-18, after all results were known, before any value of these analyses was computed): checks asked for in a pre-submission review.** Descriptive. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Context.* A review of the manuscript before submission asked for clearer separation of source shift, AI assistance, formatting and filtering. The existing scores, ratings and texts can answer several points; no detector is trained or scored again and nothing is generated.
- *What was known.* All results, including the per-cell rates of Greco24 in S8 File, which the main text had not reported. This is an omission: at tau5 the primary detectors flag 98% to 100% of Greco24's legitimate emails.
- *Analyses.* `scripts/review_checks.py`. R1: stability of tau5 for D2 and D5 under R1 and R2 (2,000 bootstrap samples of the legitimate validation emails; target rates of 1%, 2%, 5%, 10% and 20%), with the source gap, the paired changes of L3 and L4 and recall at each threshold, and the share of AI versions scored higher than their original, which needs no threshold. R2: false alarms on the rated composed emails by plausibility, the counts of each rater, and a worst-case bound in which every implausible composed email was flagged. R3: length, greeting, sign-off, unfilled slots and the cue words of X4 for composed emails by generator, and the composition effect by length relative to the original. R4: originals whose rewrite was kept or excluded, the reasons for exclusion, and PE1 re-weighted to all 1,000 parents by the decision on the original, its length tertile and protected tokens (1,000 bootstrap samples of parents). R5: LLMGen and Greco24 for every detector and mitigation. R6: precision and false alerts at 0.1%, 1% and 5% phishing.
- *Reporting rule.* All are reported whatever they show, in S8 File and, where they bear on a conclusion, in the text. No hypothesis test is added and no endpoint, claim or PE3 decision changes.

**Deviation 31 (2026-12-18, after all results were known, before any value of these analyses was computed): checks of the paired test and of the pooled estimates, asked for in a second pre-submission review.** Descriptive. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Correction of a description.* Deviation 19 names the parent-clustered McNemar test of Durkalski et al. (2003). The code of 07 computes (sum of b - c)^2 / sum of (b - c)^2 over parents. Durkalski et al. divide each parent's b - c by its number of pairs first; the code does not. The computed statistic is that of Obuchowski (1998) without the factor (K - 1)/K, where K is the number of parents. The two agree when every parent contributes the same number of pairs. The registered description and the code therefore differ for parents that kept one of two outputs. This was found after the results were known.
- *Analyses.* `scripts/paired_test_checks.py`. E: PE1 and PE2 for D2 and D5 (R1 and R2, as written and format-matched) with every output, every generator or every parent weighted equally, with parent-bootstrap intervals. T: every clustered McNemar comparison of PE0, PE1, PE2 and PE3 criterion (a) repeated with the statistics of Obuchowski and of Durkalski et al. and with a sign-flip randomisation test over parents (10,000 draws), Holm-adjusted. S: type I error of the tests in 10,000 simulated data sets per setting with the real numbers of parents and pairs, equal marginal rates of 10%, 42% and 54%, and correlations of 0.3, 0.6 and 0.9; and, at a true difference of 3 points, how often the equivalence rule wrongly concludes equivalence.
- *Reading rule, fixed now.* The test is called valid for this structure if its type I error at the 5% level lies between 4% and 6% in every setting. If another test changes any decision at 5%, the main text says so and the claim is restated from the registered test (Durkalski et al.). The published values stay the primary ones, because their estimand (every kept output equal) was fixed in deviation 20; the two other weightings are sensitivity analyses. All values are reported whatever they show.

**Deviation 32 (2026-12-18, after all results were known, before any value of these analyses was computed): intervals that include the uncertainty of the threshold, and two further checks, asked for in a third pre-submission review.** Descriptive. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *Why.* The published intervals treat tau5 as fixed. Deviation 30 resampled the validation emails but kept the test emails fixed. No interval yet contains both sources of uncertainty.
- *Analyses.* `scripts/threshold_uncertainty.py`. J: 10,000 draws; in each draw the legitimate validation emails are resampled and tau5 is recomputed, and the test parents with all their versions are resampled independently. The trained detectors are not trained again, so the uncertainty of training is not included. Reported for the false-positive rate on human Enron email, PE1 and PE2, for D2 and D5, R1 and R2, as written and format-matched, beside the interval with the threshold fixed. E: paired change of the false-positive rate on human Enron, Clinton and Apache email under M1 to M5, and whether the upper one-sided 95% bound is at most 2 points (the limit of criterion (c) applied to external email). P: PE2 on the rated composed Enron emails that were judged plausible, with a parent-bootstrap interval.
- *Reading rule, fixed now.* The joint intervals are reported beside the published ones in the main text. If a joint 90% interval of PE1 or a joint 95% interval of PE2 for a primary detector under R1 includes zero, the abstract says that the direction is not certain once the threshold is counted. E does not change which mitigations pass PE3. The published intervals stay the pre-registered ones. All values are reported whatever they show.

**Deviation 33 (2026-12-21, after all results were known; the rules were fixed on 18 December, before any answer): two raters from outside the study for the composed emails.** Descriptive. Timestamped by Zenodo 10.5281/zenodo.25603494 (`v1.0`).
- *What changed.* Two people who are not authors rated the 100 composed emails of the human validation with the same question and yes/no definitions (decision log D074). No practice round and no adjudication. One rater is a relative of an author.
- *Analyses.* `scripts/outside_ratings.py score`. All values are reported whatever they show. The authors' ratings stay the pre-registered ones; no endpoint, claim or decision changes.
