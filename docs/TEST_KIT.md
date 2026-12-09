# Paired AI-assistance test kit for phishing detectors

**For:** researchers and engineers who build or deploy an email phishing detector and want to know whether it raises false alarms on legitimate email that a person wrote with AI help.

**What it answers.** For the same legitimate emails, does your detector flag the AI-assisted versions more often than the human originals? And does that depend on how much the AI did (proofreading, polishing, rewriting, composing a new email from the subject), or on the source of the mail rather than the AI?

The kit is the test used in our pre-registered study (`docs/PREREGISTRATION_V2.md`). It contains no email text. You rebuild the texts from the public source corpora with our code, so every user tests exactly the same emails.

## 1. What is in it

| Part | Where |
|---|---|
| Test cells: identifiers of every email and its AI versions | `results/01_data/locked_test_v2_manifest.json` (SHA-256 of the ID lists); the per-row ID files of notebook 07 (`results/07_confirmatory/per_row_predictions.csv.gz`, IDs and decisions only) |
| How each source is loaded, filtered and decontaminated | `phishbench/loaders.py`, `phishbench/freeze.py`, `phishbench/dedup.py`; notebook 01 |
| The four levels of assistance, frozen prompts and decoding | `phishbench/generation.py`; `paper/plos/supporting/S6_File_prompts.md` |
| Quality filters for AI outputs | `phishbench/generation.py` (`quality_check`) |
| Format matching for the lower-cased Enron text | `phishbench/textnorm.py` (`format_match`, deviation 22) |
| Statistics: paired change, parent-clustered McNemar, cluster bootstrap, equivalence test, GEE trend, Holm | `phishbench/stats.py` |
| Threshold rule (false-positive rate on your own validation data) | `phishbench/stats.py` (`threshold_at_fpr`) |

## 2. How to test your own detector

1. **Rebuild the texts.** Run notebook 01 (data) and, if you want new AI versions, notebook 03 with any generator. To test on exactly our AI versions, ask the corresponding author for the generated texts: they are withheld from the public release because some are rewritten phishing.
2. **Choose your operating point on your own validation data,** never on the test cells: for example the smallest threshold whose false-positive rate on your legitimate validation email is at most 5% (`threshold_at_fpr`).
3. **Score every cell** with your detector. The input is the subject and the body (`textnorm.detector_input`).
4. **Compare each AI version with its own original.** For level L, take every parent with a kept output at L, pair the two decisions, and report:
   - the paired change in false-positive rate with a 90% and 95% cluster-bootstrap interval (resample parents, keep all versions of a parent together);
   - the parent-clustered McNemar test when more than one generator rewrote the same parents;
   - equivalence within ±3 percentage points (two one-sided tests: the 90% interval inside the margin);
   - the trend over L0–L4 (GEE, logistic, exchangeable correlation, clustered by parent).
5. **Always report recall on human, AI-rewritten and recent phishing next to the false-alarm results.** A detector that stops flagging AI-assisted legitimate email by ignoring AI style may also miss AI-rewritten phishing.
6. **Check the format.** The Enron parents are lower-case and tokenised. If your detector is case-sensitive, repeat step 4 on the format-matched versions (`format_match`) as well.

## 3. Reading the result

The claim for each pattern of outcomes is fixed in Table 7 of the paper (pre-registration §7, reworded in deviation 19): equivalence is not "no effect", an undetected composition effect is not proof of absence, and every effect is conditional on quality-filtered AI outputs.

## 4. Citing

Cite the paper and the Zenodo record (concept DOI 10.5281/zenodo.24627572). Code is MIT-licensed; documents and results are CC BY 4.0. The source corpora keep their own licences (`paper/DATASET_LICENSES.md`).
