"""Build S8 File (supplementary results) as one Excel workbook from committed, text-free result files.

Usage: python scripts/make_s8_file.py   (needs openpyxl)
Every sheet is an unchanged copy of one CSV file; the first sheet lists the source of each.
"""
from pathlib import Path
import pandas as pd
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

REPO = Path(__file__).resolve().parents[1]
P, C = REPO / "results/08_paper/tables", REPO / "results/07_confirmatory"
SHEETS = [
    ("Detectors", P / "S_T_detector_registry.csv", "Every trained detector"),
    ("Attrition", P / "S_T_attrition_by_cell.csv", "Kept and excluded outputs by test cell"),
    ("Rater agreement", P / "S_T_agreement.csv", "Agreement before adjudication"),
    ("Effects by generator", P / "S_T_pe_per_generator.csv", "PE1 and PE2 for each generator"),
    ("Format-matched", P / "S_T_format_matched.csv", "PE0 to PE2 on original and format-matched text"),
    ("Source effect H2", P / "S_T_h2_source.csv", "External minus in-source false-positive rate"),
    ("In-source H1-IN", P / "S_T_h1_in.csv", "PE1 on in-source legitimate email"),
    ("Cue interventions H4", P / "S_T_h4.csv", "Change in score after six fixed edits"),
    ("Ranking and threshold", P / "S_T_h4b.csv", "AUROC, rates at tau5 and at the recall-matched threshold, alerts, precision"),
    ("Paired metrics", REPO / "results/07b_secondary_metrics/pair_metrics.csv", "AUROC, AUPRC, Brier score, calibration error and risk-coverage (deviation 25)"),
    ("Rates by cell", C / "secondary_cell_metrics.csv", "False-positive rate and recall for every detector, cell and threshold, including all mitigations"),
    ("Extensions X1 X2", P / "S_T_exploratory_extensions.csv", "Newer email and larger generator"),
    ("Measured change X3", P / "S_T_exploratory_change_dose.csv", "False alarms by measured change"),
    ("Words and cues X4", P / "S_T_exploratory_false_alarm_features.csv", "Words (in at least 20 emails, no digits) and cues"),
    ("Model family X5", P / "S_T_exploratory_model_family.csv", "Mistral-7B"),
    ("Sensitivity S1-S7", P / "S_T_sensitivity_deviation19.csv", "Sensitivity analyses"),
    ("Calibration", P / "S_T_calibration_reliability.csv", "Reliability bins"),
    ("All detectors", REPO / "results/07c_detector_comparison/detector_comparison.csv", "False alarms and recall of every detector, R1 and R2 (deviations 26 and 27)"),
    ("All detectors, paired", REPO / "results/07c_detector_comparison/paired_effects.csv", "Paired change of each level against L0, as written and format-matched"),
    ("New detectors, seeds", REPO / "results/07c_detector_comparison/seed_spread.csv", "Rates of each single seed"),
    ("Local threshold", REPO / "results/07d_local_threshold/local_threshold.csv", "Threshold set on 50, 100 or 200 local human emails, all detectors (deviation 28)"),
    ("Combined detector", REPO / "results/07e_combined_detector/combined_detector.csv", "D5 with M2 and D6 with a local threshold, and each part alone (deviation 29)"),
    ("Outside raters, agreement", REPO / "results/04_human_validation/outside/agreement.csv", "Two raters from outside the study, composed emails (deviation 33)"),
    ("Outside raters, rates", REPO / "results/04_human_validation/outside/rates.csv", "Plausible shares by generator, and false alarms on emails plausible to both (deviation 33)"),
    ("Threshold stability", REPO / "results/07f_review_checks/r1_threshold_stability.csv", "D2 and D5 at other target rates and with resampled validation emails (deviation 30)"),
    ("Score shift", REPO / "results/07f_review_checks/r1_score_shift.csv", "Share of AI versions that score higher than their original"),
    ("Rated composed emails", REPO / "results/07f_review_checks/r2_rated_composed_emails.csv", "Counts of each rater, and false alarms by rating"),
    ("Composed, worst case", REPO / "results/07f_review_checks/r2_worst_case.csv", "Lowest possible effect if every implausible composed email was flagged"),
    ("Composed, text features", REPO / "results/07f_review_checks/r3_composed_characteristics.csv", "Length, form and cue words by level and generator, and of the two AI-written corpora (one-line texts, so greetings and sign-offs are not found there)"),
    ("Composed, by length", REPO / "results/07f_review_checks/r3_effect_by_length.csv", "Composition effect by relative length and by unfilled slots"),
    ("Kept and excluded", REPO / "results/07f_review_checks/r4_kept_and_excluded.csv", "Originals whose rewrite was kept or excluded"),
    ("Exclusion reasons", REPO / "results/07f_review_checks/r4_exclusion_reasons.csv", "First failed filter, external legitimate email"),
    ("PE1 re-weighted", REPO / "results/07f_review_checks/r4_reweighted_effect.csv", "Rewriting effect re-weighted to all 1,000 parents"),
    ("AI-written corpora", REPO / "results/07f_review_checks/r5_ai_written_corpora.csv", "LLMGen and Greco24 for every detector and mitigation"),
    ("Prevalence", REPO / "results/07f_review_checks/r6_prevalence.csv", "Precision and false alerts at 0.1%, 1% and 5% phishing"),
    ("Weighting of pairs", REPO / "results/07g_paired_test_checks/estimands.csv", "PE1 and PE2 with every output, every generator or every parent weighted equally (deviation 31)"),
    ("Clustered tests compared", REPO / "results/07g_paired_test_checks/other_tests.csv", "p values of every pooled comparison with four tests for clustered pairs"),
    ("Simulation, type I error", REPO / "results/07g_paired_test_checks/simulation_type_I.csv", "Share of false rejections at the 5% level when there is no effect"),
    ("Simulation, equivalence", REPO / "results/07g_paired_test_checks/simulation_equivalence.csv", "How often equivalence is declared at a true difference of exactly 3 points"),
    ("Joint intervals", REPO / "results/07h_threshold_uncertainty/joint_intervals.csv", "False-positive rate, PE1 and PE2 with the threshold fixed and with the threshold resampled too (deviation 32)"),
    ("External human email", REPO / "results/07h_threshold_uncertainty/external_human_email.csv", "Change of the false-positive rate on human email from four sources under each trained mitigation"),
    ("Plausible composed emails", REPO / "results/07h_threshold_uncertainty/plausible_composed.csv", "PE2 on the rated composed Enron emails"),
]
out = REPO / "paper/plos/supporting/S8_File_supplementary_results.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as w:
    idx = pd.DataFrame([(n, d, p.relative_to(REPO).as_posix()) for n, p, d in SHEETS], columns=["Sheet", "Content", "Source file in the repository"])
    idx.to_excel(w, sheet_name="Contents", index=False)
    for n, p, _ in SHEETS:
        pd.read_csv(p).to_excel(w, sheet_name=n, index=False)
    for ws in w.book.worksheets:
        ws.freeze_panes = "A2"
        for c in ws[1]:
            c.font = Font(bold=True)
        for i, col in enumerate(ws.iter_cols(min_row=1, max_row=min(ws.max_row, 200)), 1):
            ws.column_dimensions[get_column_letter(i)].width = min(60, 2 + max(len(str(c.value)) if c.value is not None else 0 for c in col))
print(out.relative_to(REPO), len(SHEETS) + 1, "sheets")
