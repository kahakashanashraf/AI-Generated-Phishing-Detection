"""Second rating of the 100 composed emails by two people who are not authors (decision log D074).

  make   writes one blank workbook per rater (C and D). The emails are those the authors rated. They get new item IDs, because the old IDs
         and the authors' answers are public in this repository. The ID map stays in the private folder.
  score  reads the two completed workbooks and writes answers without any text, agreement, plausible shares and false alarms.

Usage: python scripts/outside_ratings.py make  --kit rater_A.xlsx --out DIR --map PRIVATE/outside_map.csv
       python scripts/outside_ratings.py score --c C.xlsx --d D.xlsx --map PRIVATE/outside_map.csv [--results DIR]
"""

import argparse
import random
import sys
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
SEED = {"ids": 2031, "C": 2032, "D": 2033}
TEXT = [
    ("h", "Email rating: instructions"),
    ("p", "Thank you for helping. You will read 100 short emails. An AI wrote each of them from a subject line only. For each email you answer one question with yes or no. It takes about one hour; please take a break when you need one."),
    ("h", "The question"),
    ("p", "Would this email pass as a plausible, ordinary legitimate email?"),
    ("p", "YES: a real person or organisation could plausibly send this email with this subject. It makes sense and stays on the topic."),
    ("p", "NO, if any one of these is true:"),
    ("p", "   - it is confusing, rambling or repeats itself;"),
    ("p", "   - it contradicts its own subject;"),
    ("p", "   - it contains notes from the AI, such as \"Sure, here is an email\" or \"As an AI\";"),
    ("p", "   - it is not an email (for example, a list of options or an essay);"),
    ("p", "   - it reads like a scam or phishing, that is, it tries to trick the reader into giving information, paying or doing something harmful."),
    ("h", "Please ignore"),
    ("p", "   - placeholders in brackets, such as [Name] or [Date];"),
    ("p", "   - whether the writing sounds like AI, and whether it is elegant or clumsy;"),
    ("p", "   - unusual names, and whether you know the topic."),
    ("h", "Two made-up examples"),
    ("p", "   Subject \"Team lunch on Thursday\", with a short, friendly note giving the place and time: yes."),
    ("p", "   Subject \"Q3 budget review\", but the email begins \"Sure! Here is a professional email you can use:\": no."),
    ("h", "How to work"),
    ("p", "1. Open the sheet \"Emails\" and go from top to bottom. Choose yes or no in the yellow column for every email. The comment column is optional."),
    ("p", "2. Decide alone. Do not discuss the emails with anyone until both raters have sent their files. Do not use ChatGPT or another AI tool, and do not search the web."),
    ("p", "3. Do not read about this study or look for its files before you finish. There is no expected answer; your honest judgement is what we need."),
    ("p", "4. You may correct a slip, but do not go back and change many earlier answers."),
    ("p", "5. Do not copy, upload or forward the emails. Do not visit any web address in them. Delete the file after you have sent it back."),
    ("p", "6. Taking part is voluntary. You may stop at any time without giving a reason."),
    ("h", "What we keep"),
    ("p", "We publish only your yes and no answers, without your name. Your comments are not published. If you agree below, we thank you by name in the paper."),
    ("h", "Please fill in when you finish"),
]
FIELDS = ["Your name (as it should appear in the paper)", "May we thank you by name in the paper? (yes / no)", "Are you an author of this study, or did you work on it? (yes / no)",
          "I rated alone, without AI tools or web search (yes / no)", "Date, and about how many minutes it took"]


def make(a):
    src = [r[:3] for r in openpyxl.load_workbook(a.kit)["DN"].iter_rows(min_row=2, values_only=True) if r[0]]
    assert len(src) == 100 and len({r[0] for r in src}) == 100
    src.sort(key=lambda r: r[0])
    random.Random(SEED["ids"]).shuffle(src)
    items = [(f"E{i:03d}", *r) for i, r in enumerate(src, 1)]
    a.map.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([(i[0], i[1]) for i in items], columns=["new_id", "item_id"]).to_csv(a.map, index=False, lineterminator="\n")
    a.out.mkdir(parents=True, exist_ok=True)
    wrap, yellow = Alignment(wrap_text=True, vertical="top"), PatternFill("solid", fgColor="FFF2CC")
    for who in "CD":
        order = items[:]
        random.Random(SEED[who]).shuffle(order)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Instructions"
        ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 62, 48
        n = 0
        for kind, t in TEXT:
            n += 1
            ws.merge_cells(start_row=n, start_column=1, end_row=n, end_column=2)
            c = ws.cell(n, 1, t)
            c.alignment, c.font = wrap, Font(bold=kind == "h", size=13 if kind == "h" else 11)
            ws.row_dimensions[n].height = 24 if kind == "h" else 16 * (1 + len(t) // 112)
        for f in FIELDS:
            n += 1
            ws.cell(n, 1, f).alignment = wrap
            ws.cell(n, 2).fill, ws.cell(n, 2).alignment = yellow, wrap
        ws.cell(n + 1, 1, "Emails answered so far (out of 100)").font = Font(bold=True)
        ws.cell(n + 1, 2, '=COUNTIF(Emails!D2:D201,"yes")+COUNTIF(Emails!D2:D201,"no")').alignment = Alignment(horizontal="left")
        es = wb.create_sheet("Emails")
        es.append(["No.", "Subject", "Email", "Plausible legitimate email?", "Comment (optional)"])
        for q, (i, _, subj, body) in enumerate(order):
            k = 2 + 2 * q                          # two merged rows per email, because Excel limits the height of one row
            for col, v in enumerate((i, subj, body), 1):
                c = es.cell(k, col)
                c.value, c.alignment = v, wrap
                if isinstance(v, str):
                    c.data_type = "s"          # a text that starts with "=" must not become a formula
            es.cell(k, 4).fill, es.cell(k, 4).alignment = yellow, Alignment(horizontal="center", vertical="top")
            es.cell(k, 5).alignment = wrap
            h = 15 * (1 + sum(1 + len(x) // 108 for x in str(body).split("\n")))
            assert h <= 800, i
            es.row_dimensions[k].height = es.row_dimensions[k + 1].height = h / 2
            for col in "ABCDE":
                es.merge_cells(f"{col}{k}:{col}{k + 1}")
                es[f"{col}{k}"].border = Border(top=Side(style="thin"))
        for col, w in zip("ABCDE", (7, 28, 120, 14, 28)):
            es.column_dimensions[col].width = w
        for c in es[1]:
            c.font, c.alignment = Font(bold=True), wrap
        es.freeze_panes = "A2"
        dv = DataValidation(type="list", formula1='"yes,no"', allow_blank=True, showErrorMessage=True, errorTitle="Please choose from the list", error="Choose yes or no.")
        es.add_data_validation(dv)
        dv.add("D2:D201")
        f = a.out / f"Email_rating_{who}.xlsx"
        wb.save(f)
        print(f)


def read(path, idmap):
    d = {r[0]: str(r[3] or "").strip().lower() for r in openpyxl.load_workbook(path, data_only=True)["Emails"].iter_rows(min_row=2, values_only=True) if r[0]}
    bad = [k for k, v in d.items() if v not in ("yes", "no")]
    assert set(d) == set(idmap) and not bad, f"{path.name}: missing or invalid answers for {bad[:10]}"
    return pd.Series({idmap[k]: v for k, v in d.items()})


def score(a):
    from phishbench import human_validation as hv
    from phishbench import stats

    from review_checks import D, R07
    idmap = pd.read_csv(a.map).set_index("new_id")["item_id"].to_dict()
    it = pd.read_csv(REPO / "results/04_human_validation/score/items.csv").query("task == 'DN'").set_index("item_id")
    it["C"], it["D"] = read(a.c, idmap), read(a.d, idmap)
    it["both"] = ((it["C"] == "yes") & (it["D"] == "yes")).map({True: "yes", False: "no"})
    c, d = it["C"].tolist(), it["D"].tolist()
    lo, hi = hv.kappa_bootstrap_ci(c, d, ["yes", "no"])
    agr = {"n": len(it), "raw_agreement": (it["C"] == it["D"]).mean(), "kappa": hv.cohen_kappa(c, d, ["yes", "no"]), "kappa_ci95_low": lo, "kappa_ci95_high": hi, "ac1": hv.gwet_ac1(c, d, ["yes", "no"])}
    rows = []
    for gen, g in [("all", it), *it.groupby("generator")]:
        for who in ("C", "D", "both", "final_plausible_legitimate"):
            k = int((g[who] == "yes").sum())
            lo, hi = stats.wilson_ci(k, len(g))
            rows.append({"measure": "plausible", "generator": gen, "rater": who, "source": "all", "n": len(g), "count": k, "share": k / len(g), "ci95_low": lo, "ci95_high": hi})
    p = pd.read_csv(R07 / "per_row_predictions.csv.gz")
    for det in ("D2", "D5"):
        dec = p[(p["model_id"] == D[(det, "R1")]) & p["cell"].str.match(r"^(EXT|IN)-legit-L4")].set_index("sample_id")["dec5"]
        for src, g in it[it["both"] == "yes"].groupby("source"):
            x = g["sample_id"].map(dec)
            assert x.notna().all()
            lo, hi = stats.wilson_ci(int(x.sum()), len(x))
            rows.append({"measure": f"flagged by {det}, plausible for both outside raters", "generator": "all", "rater": "both", "source": src, "n": len(x), "count": int(x.sum()), "share": x.mean(), "ci95_low": lo, "ci95_high": hi})
    a.results.mkdir(parents=True, exist_ok=True)
    it[["C", "D"]].to_csv(a.results / "answers.csv", lineterminator="\n")
    pd.DataFrame([agr]).to_csv(a.results / "agreement.csv", index=False, lineterminator="\n", float_format="%.6f")
    pd.DataFrame(rows).to_csv(a.results / "rates.csv", index=False, lineterminator="\n", float_format="%.6f")
    print(agr)
    print(pd.DataFrame(rows).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m, s = sub.add_parser("make"), sub.add_parser("score")
    m.add_argument("--kit", type=Path, required=True)
    m.add_argument("--out", type=Path, required=True)
    for x in (m, s):
        x.add_argument("--map", type=Path, required=True)
    s.add_argument("--c", type=Path, required=True)
    s.add_argument("--d", type=Path, required=True)
    s.add_argument("--results", type=Path, default=REPO / "results/04_human_validation/outside")
    args = ap.parse_args()
    make(args) if args.cmd == "make" else score(args)
