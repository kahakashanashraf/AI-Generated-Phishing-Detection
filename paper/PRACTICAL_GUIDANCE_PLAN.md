# Practical guidance: from results to recommendations (fixed before any detector is scored)

**Status:** fixed on 2026-11-29 (D032), before any detector was trained or scored. The manuscript's "Implications" section follows this mapping. Recommendations are chosen by the observed outcome and are never written first and fitted to results.

**Audience of that section:**
- organisations that run email filters;
- developers of phishing detectors;
- people who write email with AI assistance.

## 1. Starting point

- Writing or rewriting legitimate email with AI assistance is ordinary and legitimate. A phishing detector should judge **intent signals**, such as credential requests, deceptive links, pressure tactics and sender mismatch, and not **who or what wrote the text**.
- AI-assistance neutrality cuts both ways. A detector must not flag legitimate mail for its AI style, and it must not let AI-written phishing pass either. This is why the pre-registered success criterion for a mitigation (§5) requires criteria (a), (b) and (c) together:
  - (a) lower false alarms on AI-written legitimate mail;
  - (b) no loss of recall on human-written, AI-rewritten and modern phishing;
  - (c) no rise in false alarms on in-source legitimate mail.

## 2. Recommendations that do not depend on the results

These follow from the study design and are stated as **evaluation practice**, not as findings.

1. **Paired AI-assistance test.** Evaluate a detector on the same legitimate emails before and after AI proofreading, polishing and rewriting (L0–L3), and on AI-composed emails (L4). Report the change in false-alarm rate with paired statistics, as PE0–PE2 do.
2. **Report both sides together.** Report the false-alarm rate on AI-assisted legitimate mail **next to** recall on AI-rewritten and modern phishing. Either number alone can hide a harmful trade-off.
3. **Validate thresholds on the target mail stream.** A threshold set on one source's validation data may not carry over to another source (Study 1: 77–97% external FPR at a 5% validation FPR).

## 3. Mapping from outcome to recommendation

These are the rows of the §7 claim table (PE1, PE2), read together with PE0, H2 and PE3. Only mitigations that pass all of §5 (a)–(c) for a detector are recommended for that detector.

| Observed pattern | What it means | Recommendation for filter operators and detector developers | Message to people using AI to write email |
|---|---|---|---|
| PE1 equivalent, PE2 not significant, H2 large | **Consistent with source shift**: no practically relevant rewriting effect (within ±3 pp) and no detected composition effect. Source shift is not shown to be the sole cause, and results are conditional on quality-filtered outputs (deviation 19) | Re-validate or re-set thresholds on local legitimate mail before deployment. Recommend M6 (label-free alert budget) and/or M3 (multi-source training) only if they pass. Do not treat "AI-written" as a phishing signal | AI assistance does not by itself raise the chance of being flagged |
| PE1 equivalent, PE2 significantly > 0 | Paraphrase style is harmless, but **AI-composed content or genre** adds false alarms | Include AI-composed legitimate mail in training and testing. M5 (balanced AI exposure) if it passes | AI editing of your own text is safe. Fully AI-composed messages may be flagged more often, by a measured amount (report Δ with CI) |
| PE1 not equivalent, Δ > 0 significant | **AI rewriting style itself** raises false alarms (a style shortcut) | Use the paired consistency and augmentation methods (M2, M1) and/or M5 if they pass. Require the §2.1 paired test before deployment | Heavier rewriting raises the chance of a false alarm. Report the size; it is not a reason to avoid AI tools |
| PE1 inconclusive (CI crosses ±3 pp) | No directional conclusion | No change in practice can be recommended from this study. Recommend the §2.1 test as evaluation practice and larger paired samples | No claim |
| PE2 (or PE1) significantly < 0 | AI-written legitimate mail is flagged **less** often | **Security implication.** If AI style lowers suspicion, attackers benefit. Check recall on AI-rewritten phishing (PE3 (b), attacker benefit), and do not loosen thresholds for AI-styled mail | No claim beyond the measured effect |

**PE0, read with the rows above:**
- If the trend rises, state from which level (L1, L2 or L3, against L0) the increase starts. That is the practical threshold for AI-assisted senders.
- If only L4 rises, attribute the effect to content or genre, not to the amount of assistance.

**Exploratory X3 (deviation 18), always worded with "may" and never as a recommendation on its own:**
- If false alarms rise with the **measured** amount of change (X3a or X3b > 0), the guidance may add that light-touch AI editing is less likely to trigger false alarms than extensive rewriting.
- If X3 is flat, the amount of change is not the driver.

**Mitigations (PE3):**
- Each mitigation is reported as recommended or not recommended per detector, with all three criteria shown.
- If none passes, say so plainly. The guidance then rests on §2 (evaluation practice and threshold validation) and on the reported trade-off curves.

## 4. Wording rules for the Implications section

- Tie each recommendation to its endpoint and table (PE0–PE3, H2, X1–X3).
- Say "within the ±3 pp equivalence margin", never "no effect"; an undetected effect is not proof of absence; every effect is conditional on quality-filtered AI outputs (deviation 19).
- Do not generalise beyond the tested generators (Qwen2.5-7B, Phi-3.5-mini; Qwen2.5-14B in 4-bit as exploratory E2), detectors (D1–D6), sources (IN, EXT, EXT3) and the τ5 operating point.
- Exploratory results (X1–X3, extensions E1 and E2) are labelled exploratory wherever they are mentioned.
- Never state or imply that AI-assisted writing is suspicious, or that AI-text detection is a substitute for phishing detection.
