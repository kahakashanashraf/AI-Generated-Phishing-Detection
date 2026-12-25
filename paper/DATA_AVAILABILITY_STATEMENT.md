# Data Availability Statement: final draft for PLOS ONE

**Status:** updated 2026-12-24. The manuscript carries a short form of this statement (section "Data availability" in `plos/main.tex`); the text below is for the submission form. It is built on the verified licence table (`DATASET_LICENSES.md`). Before submission, fill in the two bracketed items and re-check the current PLOS policy (https://journals.plos.org/plosone/s/data-availability).

## Statement for the submission form and the manuscript

> The analysis code, the pre-registration with all dated protocol deviations, the exact notebooks run, and every text-free study datum are publicly available on Zenodo (concept DOI 10.5281/zenodo.24627572; the version for this article is 10.5281/zenodo.25603494) and on GitHub (https://github.com/kahakashanashraf/AI-Generated-Phishing-Detection). The text-free data are the sample identifiers, cell assignments and content hashes, the human-validation answers without text, the per-email score of every detector (D1 to D9) and the per-email decision of the six pre-registered detectors, and the values behind every table and figure.
>
> The emails analysed are third-party data that we may not redistribute in full. All source corpora are publicly available from their providers, on the same terms under which we obtained them:
> - D1, the curated corpora containing Enron, SpamAssassin, CEAS_08 and Nigerian_Fraud: https://doi.org/10.5281/zenodo.8339691
> - D2, the PhishingSpamDataSet: https://github.com/HarmJ0y/PhishingSpamDataSet
> - The Nazario phishing corpus, 2015–2025: https://monkey.org/~jose/phishing/
> - The Hillary Clinton emails: https://www.kaggle.com/datasets/kaggle/hillary-clinton-emails
> - LLMGen-Phishing-Email-Dataset (revision d717e5457b71cb44dd038dafe6a81cea5e0badab): https://huggingface.co/datasets/Dizzzy0x00/LLMGen-Phishing-Email-Dataset
> - Greco et al. 2024: https://www.kaggle.com/datasets/francescogreco97/human-llm-generated-phishing-legitimate-emails
> - The Apache Software Foundation mailing-list archives, 2019–2022: https://lists.apache.org
>
> The authors had no special access privileges. The released code rebuilds every analysis cell from these sources and verifies it against the published file hashes. It regenerates the AI-assisted variants with the pinned model revisions, prompts, decoding settings and seeds.
>
> The AI-generated texts are not released. Versions of legitimate emails derive from third-party emails with personal details; they can be regenerated with the released code, though not byte for byte. Rewrites of phishing emails are withheld to avoid releasing ready-to-use phishing text. Qualified researchers can request them for research use from [non-author contact: name, role and email of a ELITE Research Lab data contact who is not an author].

## Why this form satisfies the policy (internal notes, not for submission)

- **Third-party data.** PLOS accepts third-party data that other researchers can obtain the way the authors did. Every source above is public and needs no author credential.
- **Minimal dataset.** Everything needed to reproduce the reported numbers from the public sources is released. This covers the IDs, hashes, splits, decisions and the code, and is in `results/` (the main README explains how each part is checked).
- **Restricted part.** Only the generated phishing rewrites are restricted, for a safety reason, and with an access route. PLOS asks for a **non-author** point of contact for restricted data. The owners must name one (open item 1).
- **Generated legitimate text** (L1–L4 of legitimate emails) is also not released. These texts derive from third-party emails that contain personal data. They can be regenerated with the released code, but sampling on different GPU hardware may not reproduce them byte for byte. That is why the per-email decisions are released.

## Open items (owners)

1. Name a non-author data-access contact for the withheld phishing rewrites. Owner's plan (2026-12-21): a person at ELITE Research Lab who is not an author; name not yet given. Good options are a departmental office (the CUET CSE department or the MMU Faculty of Information Science and Technology) or an ELITE Research Lab general mailbox not tied to an author. PLOS requires a contact who is not an author, so that access does not depend on any author staying reachable or deciding who gets the data.
2. v1.0 (10.5281/zenodo.25603494, 24 Dec 2026) holds all code and results, but its manuscript predates the wording fixes of D101 to D104 and the owner items. If a final version is released at submission, put its DOI in the statement above.
3. Re-check the PLOS data and code policies on the day of submission.
