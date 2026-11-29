# Design-stage precision of the paired endpoints (deviation 19, reviewer Q2; basis changed by deviation 20)

Computed on 2026-11-29 from the retained generation outputs only. No detector score was used.
Script: `scripts/design_precision.py`. Discordance is the share of parent pairs whose decision differs between the original and the AI version; Study 1 observed at most 1%.

- EXT legitimate parents with kept outputs at every level (the PE0–PE2 complete-case set): Qwen2.5-7B 819, Phi-3.5-mini 397, both 345, either 871.
- Kept outputs per level, Qwen: {'L1': 968, 'L2': 911, 'L3': 866, 'L4': 999}; Phi: {'L1': 911, 'L2': 644, 'L3': 586, 'L4': 989}.
- SE of a paired ΔFPR ≈ sqrt(discordance × design effect / pairs). The design effect is 1 for independent pairs and 2 when the two generators' versions of a parent always flip together (pooled analyses repeat each parent).
- MDE: two-sided α = 0.05, power 0.80. TOST power: the probability that the 90% CI lies inside ±3 pp when the true Δ is 0.

| Analysis | Pairs | Parents (clusters) | Discordance | Design effect | SE (pp) | 90% CI half-width (pp) | MDE (pp) | TOST power at ±3 pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 1% | 1 | 0.26 | 0.43 | 0.74 | 1.00 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 1% | 2 | 0.37 | 0.61 | 1.04 | 1.00 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 5% | 1 | 0.59 | 0.97 | 1.64 | 1.00 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 5% | 2 | 0.83 | 1.37 | 2.32 | 0.95 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 10% | 1 | 0.83 | 1.37 | 2.32 | 0.95 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 10% | 2 | 1.17 | 1.93 | 3.29 | 0.64 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 20% | 1 | 1.17 | 1.93 | 3.29 | 0.64 |
| PE1 primary: L3 available pairs, both generators (deviation 20) | 1452 | 932 | 20% | 2 | 1.66 | 2.73 | 4.65 | 0.13 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 1% | 1 | 0.22 | 0.37 | 0.63 | 1.00 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 1% | 2 | 0.32 | 0.52 | 0.89 | 1.00 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 5% | 1 | 0.50 | 0.82 | 1.41 | 1.00 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 5% | 2 | 0.71 | 1.17 | 1.99 | 0.99 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 10% | 1 | 0.71 | 1.17 | 1.99 | 0.99 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 10% | 2 | 1.00 | 1.65 | 2.81 | 0.82 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 20% | 1 | 1.00 | 1.65 | 2.81 | 0.82 |
| PE2 primary: L4 available pairs, both generators | 1988 | 1000 | 20% | 2 | 1.42 | 2.33 | 3.97 | 0.36 |
| PE1 L3, Qwen2.5-7B only | 866 | 866 | 1% | 1 | 0.34 | 0.56 | 0.95 | 1.00 |
| PE1 L3, Qwen2.5-7B only | 866 | 866 | 5% | 1 | 0.76 | 1.25 | 2.13 | 0.98 |
| PE1 L3, Qwen2.5-7B only | 866 | 866 | 10% | 1 | 1.07 | 1.77 | 3.01 | 0.75 |
| PE1 L3, Qwen2.5-7B only | 866 | 866 | 20% | 1 | 1.52 | 2.50 | 4.26 | 0.26 |
| PE1 L3, Phi-3.5-mini only | 586 | 586 | 1% | 1 | 0.41 | 0.68 | 1.16 | 1.00 |
| PE1 L3, Phi-3.5-mini only | 586 | 586 | 5% | 1 | 0.92 | 1.52 | 2.59 | 0.89 |
| PE1 L3, Phi-3.5-mini only | 586 | 586 | 10% | 1 | 1.31 | 2.15 | 3.66 | 0.49 |
| PE1 L3, Phi-3.5-mini only | 586 | 586 | 20% | 1 | 1.85 | 3.04 | 5.18 | 0.00 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 1% | 1 | 0.29 | 0.47 | 0.80 | 1.00 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 1% | 2 | 0.41 | 0.67 | 1.14 | 1.00 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 5% | 1 | 0.64 | 1.05 | 1.80 | 1.00 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 5% | 2 | 0.91 | 1.49 | 2.54 | 0.90 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 10% | 1 | 0.91 | 1.49 | 2.54 | 0.90 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 10% | 2 | 1.28 | 2.11 | 3.59 | 0.51 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 20% | 1 | 1.28 | 2.11 | 3.59 | 0.51 |
| Complete case, both generators (sensitivity) | 1216 | 871 | 20% | 2 | 1.81 | 2.98 | 5.08 | 0.01 |
| Complete case, Phi-3.5-mini only (sensitivity) | 397 | 397 | 1% | 1 | 0.50 | 0.83 | 1.41 | 1.00 |
| Complete case, Phi-3.5-mini only (sensitivity) | 397 | 397 | 5% | 1 | 1.12 | 1.85 | 3.14 | 0.70 |
| Complete case, Phi-3.5-mini only (sensitivity) | 397 | 397 | 10% | 1 | 1.59 | 2.61 | 4.45 | 0.19 |
| Complete case, Phi-3.5-mini only (sensitivity) | 397 | 397 | 20% | 1 | 2.24 | 3.69 | 6.29 | 0.00 |

**Reading.** At the discordance Study 1 observed (≤ 1%), every analysis has a 90% CI half-width far below 3 pp, so equivalence at ±3 pp is well powered. If discordance were as high as 20%, the single-generator analyses would lose TOST power. That outcome would itself be informative: a fifth of decisions flipping is a large effect of AI rewriting.
