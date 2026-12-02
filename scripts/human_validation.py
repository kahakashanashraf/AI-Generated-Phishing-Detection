"""Owner-side helpers for the 04 human validation (run locally; see docs/HUMAN_VALIDATION_PROTOCOL.md).

  python scripts/human_validation.py extract A path/to/rater_A.xlsx
      Reads ONLY item IDs and answers from a completed workbook. Writes
      results/04_human_validation/ratings/rater_A.csv, which contains no email text and is safe to commit.

  python scripts/human_validation.py disagreements
      Once both raters are extracted, writes results/04_human_validation/ratings/adjudication.csv. That file has one
      row per item and question where the raters differ. Fill its 'resolved' column after discussion. Keep the
      'note' column short, and never put email text in it.

  python scripts/human_validation.py practice path/to/practice_A.xlsx path/to/practice_B.xlsx
      Practice round (docs/RATING_GUIDE.md section 6). Prints agreement per question and every disagreement, for the
      team discussion. Writes results/04_human_validation/practice/practice_ratings.csv (answers only, no text).

  python scripts/human_validation.py practice2-kit path/to/records.jsonl.gz path/to/practice_key.csv OUT_DIR
      Second practice round (deviation 23): writes practice2_A.xlsx, practice2_B.xlsx and practice2_key.csv to OUT_DIR
      (private: they contain email text). Items never overlap with the real sample or with round 1.

  python scripts/human_validation.py practice3-kit path/to/records.jsonl.gz OUT_DIR KEY1.csv KEY2.csv
      A third round, excluding the items of every earlier round.

  python scripts/human_validation.py practice2 path/to/practice2_A.xlsx path/to/practice2_B.xlsx
      As "practice", for round 2. Writes results/04_human_validation/practice/practice2_ratings.csv.

  python scripts/human_validation.py fix-workbook IN.xlsx OUT.xlsx
      Deviation 23: stores text cells that start with "=" as text instead of formulas. No value changes.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from phishbench import human_validation as hv  # noqa: E402

RATINGS = REPO / "results" / "04_human_validation" / "ratings"
FIELDS = ["item_id", "task", *hv.ANSWER_COLUMNS]


def _write(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)


def _read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(argv: list[str]) -> int:
    if argv[:1] == ["extract"] and len(argv) == 3:
        rater, xlsx = argv[1].upper(), Path(argv[2])
        rows = sorted(hv.read_workbook(xlsx), key=lambda r: r["item_id"])
        out = RATINGS / f"rater_{rater}.csv"
        _write(out, rows, FIELDS)
        print(f"{len(rows)} items -> {out}")
        return 0
    if argv[:1] == ["disagreements"]:
        a, b = _read(RATINGS / "rater_A.csv"), _read(RATINGS / "rater_B.csv")
        out = RATINGS / "adjudication.csv"
        if out.exists():
            print(f"{out} already exists; not overwritten")
            return 1
        rows = hv.disagreements(a, b)
        _write(out, rows, ["item_id", "question", "rater_A", "rater_B", "resolved", "note"])
        print(f"{len(rows)} disagreements -> {out} (fill the 'resolved' column after discussion)")
        return 0
    if argv[:1] == ["fix-workbook"] and len(argv) == 3:
        from openpyxl import load_workbook
        wb = load_workbook(argv[1])
        fixed = []
        for sh in ("RW", "DN"):
            for row in wb[sh].iter_rows(min_row=2):
                for c in row:
                    if c.data_type == "f":
                        c.data_type = "s"
                        fixed.append((row[0].value, c.column_letter))
        wb.save(argv[2])
        print(f"text cells stored as text: {fixed} -> {argv[2]}")
        return 0
    if argv[:1] in (["practice2-kit"], ["practice3-kit"]) and len(argv) >= 4:
        # practice3-kit RECORDS OUT_DIR KEY1 KEY2 ...: a further round, excluding every earlier practice item (deviation 23)
        from phishbench import manifest
        n = 2 if argv[0] == "practice2-kit" else 3
        recs = [r for r in manifest.read_jsonl(Path(argv[1])) if not r["cell"].startswith("INFULL")]
        keys, out = (argv[2:3], Path(argv[3])) if n == 2 else (argv[3:], Path(argv[2]))
        used = {r["sample_id"] for k in keys for r in _read(Path(k))}
        items, key = hv.draw_practice_round2(recs, used, seed=2025 + n, prefix=f"P{n}")
        out.mkdir(parents=True, exist_ok=True)
        for rater in "AB":
            hv.write_workbook(out / f"practice{n}_{rater}.xlsx", items, f"{rater} (PRACTICE ROUND {n})")
        _write(out / f"practice{n}_key.csv", key, list(key[0]))
        print({t: sum(x["task"] == t for x in items) for t in ("RW", "DN")}, "items digest", hv.items_digest(items)[:16], "->", out)
        return 0
    if argv[:1] in (["practice"], ["practice2"]) and len(argv) == 3:
        a = {r["item_id"]: r for r in hv.read_workbook(Path(argv[1]))}
        b = {r["item_id"]: r for r in hv.read_workbook(Path(argv[2]))}
        if set(a) != set(b):
            raise SystemExit("the two practice workbooks hold different items")
        rows = []
        for task, qs in hv.QUESTIONS.items():
            ids = sorted(i for i in a if a[i]["task"] == task)
            for q, cats in qs.items():
                xa, xb = [a[i][q] for i in ids], [b[i][q] for i in ids]
                agree = sum(x == y for x, y in zip(xa, xb))
                print(f"{task} {q}: agreement {agree}/{len(ids)}, kappa {hv.cohen_kappa(xa, xb, cats):.2f}, "
                      f"AC1 {hv.gwet_ac1(xa, xb, cats):.2f}")
        print("\nDisagreements to discuss:")
        for d in hv.disagreements(list(a.values()), list(b.values())):
            print(f"  {d['item_id']}  {d['question']}: A={d['rater_A']}  B={d['rater_B']}")
        for i in sorted(a):
            rows.append({"item_id": i, "task": a[i]["task"], **{f"A_{q}": a[i][q] for q in hv.QUESTIONS[a[i]["task"]]},
                         **{f"B_{q}": b[i][q] for q in hv.QUESTIONS[b[i]["task"]]}})
        fields = ["item_id", "task"] + [f"{r}_{q}" for r in "AB" for q in hv.ANSWER_COLUMNS]
        out = RATINGS.parent / "practice" / ("practice_ratings.csv" if argv[0] == "practice" else "practice2_ratings.csv")
        _write(out, rows, fields)
        print(f"\n-> {out}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
