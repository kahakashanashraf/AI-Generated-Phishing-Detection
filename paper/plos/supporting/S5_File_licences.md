# Dataset licences, privacy and what is released (deviation 19)

**Status:** checked on 2026-11-29 against the official records linked below. This file is the basis of the manuscript's Data Availability and Ethics statements.

**Rule for every source:** no email text, rewritten text or generated text is redistributed. The study releases only sample IDs, cell labels, hashes, per-row detector decisions without text (D009) and aggregate statistics. Rebuilding the cells needs the original sources under their own terms, using the released code and the pinned source receipts in `results/01_data/source_receipts.json`.

| Source | Used for | Licence or terms (as checked) | Personal data | What we release |
|---|---|---|---|---|
| D1: curated email corpora: Enron, SpamAssassin, CEAS_08, Nigerian_Fraud ([Zenodo 10.5281/zenodo.8339691](https://doi.org/10.5281/zenodo.8339691)) | EXT legitimate (Enron); R2 training additions | The compilation is CC BY 4.0. The underlying corpora keep their own terms; Enron mail was made public by the US FERC | Yes: names and addresses of real people | IDs, hashes, aggregates |
| D2: HarmJ0y PhishingSpamDataSet ([GitHub](https://github.com/HarmJ0y/PhishingSpamDataSet)) | R1 training and validation; IN test cells; D2-provided rewrites | No licence file in the repository (checked 2026-11-29). Used for research evaluation only, with no redistribution | Possible | IDs, hashes, aggregates |
| Nazario phishing corpus, 2015–2025 (monkey.org) | EXT-phish-H (2022), MODERN-phish (2023–2025), R2 phishing (2015–2021) | CC BY 4.0 (pre-registration §2.1) | Phishing senders and targets, possibly real | IDs, hashes, aggregates |
| Hillary Clinton emails ([Kaggle `kaggle/hillary-clinton-emails`](https://www.kaggle.com/datasets/kaggle/hillary-clinton-emails)) | EXT2 legitimate (H2, secondary) | CC0-1.0 on Kaggle; a US government public record (FOIA) | Yes: public officials and correspondents | IDs, hashes, aggregates |
| LLMGen-Phishing-Email-Dataset ([Hugging Face, pinned revision](https://huggingface.co/datasets/Dizzzy0x00/LLMGen-Phishing-Email-Dataset)) | LLMGen-EN locked test cells | Apache-2.0 (pre-registration §2.1) | Synthetic | IDs, aggregates |
| Greco et al. 2024 LLM-generated emails ([Kaggle](https://www.kaggle.com/datasets/francescogreco97/human-llm-generated-phishing-legitimate-emails)) | Greco24 locked test cells; practice items for rating composed emails | **CC BY-NC-SA 4.0** on Kaggle (checked 2026-11-29). This corrects the pre-registration's "no licence stated". Non-commercial research use, no redistribution | Synthetic | IDs, aggregates |
| Apache Software Foundation mailing lists, 2019–2022 (lists.apache.org) | EXT3 (exploratory X1) | ASF Public Forum Archive Policy: public archives (D024, D025) | Yes: names and addresses of list participants | IDs (SHA-1 of the Message-ID), aggregates |
| E-PhishLLM | Study 1 only; development set, never confirmatory | Not used in Study 2 results | Possible | Nothing from Study 2 |

**Generated text.** Rewrites and compositions made by Qwen2.5-7B (Apache-2.0), Phi-3.5-mini (MIT), OLMo-2-7B (Apache-2.0), Qwen2.5-14B (Apache-2.0) and Mistral-7B (Apache-2.0) are not released. Phishing rewrites in particular stay private (§8).

**Human raters.** Two authors rated the rewrites and composed emails. They saw email texts only in the blinded workbooks, which stay within the author team and are never published. After the results, two volunteers outside the author team, one of them a relative of an author, rated 100 composed emails under new identifiers (deviation 33); they received only these generated emails. Rater comments are not released.

**Ethics determination (to finalise before submission).** The study analyses existing public or licensed text corpora. Apart from the authors, the only people involved were the two volunteers who rated composed emails; no data about them are analysed. Before submission, the team will record a written determination that covers these volunteers and include it in the ethics statement. If no institutional review board is available to the team, it will ask the PLOS ONE editorial office whether an exemption statement is enough.
