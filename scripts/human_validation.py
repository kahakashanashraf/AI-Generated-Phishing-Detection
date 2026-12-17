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

  python scripts/human_validation.py g3-kit path/to/records.jsonl.gz path/to/generated_mistral-7b.jsonl.gz OUT_DIR KEY_DIR
      Deviation 24 / D057: the human check of the Mistral-7B outputs. 100 kept L3 rewrites and 25 kept L4 compositions of
      EXT legitimate parents (seed 2026), item IDs G3-RW-nnn and G3-DN-nnn. Writes g3_check_A.xlsx and g3_check_B.xlsx
      to OUT_DIR and g3_check_key.csv to KEY_DIR (both private), and the text-free sample summary and kit manifest to
      results/04_human_validation/g3_check/. Workbooks with G3- item IDs are extracted to g3_check/ratings/, and
      "disagreements g3" works on that folder, so the main ratings are never touched.

  python scripts/human_validation.py g3-score path/to/g3_check_key.csv
      Final statistics of the Mistral-7B check from g3_check/ratings (rater_A, rater_B, resolved adjudication) and the
      private key (IDs and labels only). Writes agreement.csv, rates.csv, items.csv and summary.json (no text) to
      results/04_human_validation/g3_check/score/. Descriptive only (D057): no decision depends on it.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from phishbench import human_validation as hv  # noqa: E402

RATINGS = REPO / "results" / "04_human_validation" / "ratings"
G3 = REPO / "results" / "04_human_validation" / "g3_check"
G3_PREFIX, G3_GENERATOR, G3_SEED = "G3-", "mistral-7b", 2026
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
        g3 = {r["item_id"].startswith(G3_PREFIX) for r in rows}
        if len(g3) != 1:
            raise SystemExit("the workbook mixes G3 check items and main items")
        out = (G3 / "ratings" if g3 == {True} else RATINGS) / f"rater_{rater}.csv"
        _write(out, rows, FIELDS)
        print(f"{len(rows)} items -> {out}")
        return 0
    if argv[:1] == ["disagreements"]:
        folder = G3 / "ratings" if argv[1:2] == ["g3"] else RATINGS
        a, b = _read(folder / "rater_A.csv"), _read(folder / "rater_B.csv")
        out = folder / "adjudication.csv"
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
    if argv[:1] == ["g3-kit"] and len(argv) == 5:
        import json
        from phishbench import manifest
        records, gen_path, out, key_dir = Path(argv[1]), Path(argv[2]), Path(argv[3]), Path(argv[4])
        committed = json.loads((REPO / "results" / "03_generation" / G3_GENERATOR / "private_files_sha256.json").read_text(encoding="utf-8"))
        gen_sha = manifest.content_sha256(gen_path)
        if committed["content_sha256"][f"generated_{G3_GENERATOR}"] != gen_sha:
            raise SystemExit("the generated file does not match the committed content hash")
        recs = [r for r in manifest.read_jsonl(records) if not r["cell"].startswith("INFULL")]   # D029
        parents = {r["sample_id"]: r for r in recs}
        if len(parents) != len(recs):
            raise SystemExit("sample_id must be unique outside the INFULL cells")
        rw, dn, report = hv.draw_family_check(manifest.read_jsonl(gen_path), G3_GENERATOR, seed=G3_SEED)
        if [r["drawn"] for r in report] != [r["target"] for r in report]:
            raise SystemExit(f"not enough kept outputs: {report}")
        items, key = hv.make_items(rw, dn, parents, G3_SEED, prefix=G3_PREFIX)
        out.mkdir(parents=True, exist_ok=True)
        key_dir.mkdir(parents=True, exist_ok=True)
        workbooks = {}
        for rater in "AB":
            p = out / f"g3_check_{rater}.xlsx"
            hv.write_workbook(p, hv.rater_order(items, rater, G3_SEED), f"{rater} (MISTRAL CHECK)")
            if sorted(hv.workbook_item_ids(p)) != sorted(x["item_id"] for x in items):
                raise SystemExit(f"workbook {p.name} is incomplete")
            workbooks[p.name] = manifest.sha256_file(p)
        kp = key_dir / "g3_check_key.csv"
        _write(kp, key, list(key[0]))
        G3.mkdir(parents=True, exist_ok=True)
        _write(G3 / "sample_summary.csv", report, list(report[0]))
        kit = {"decision": "D057", "deviation": 24, "generator": G3_GENERATOR, "seed": G3_SEED,
               "items": {t: sum(x["task"] == t for x in items) for t in ("RW", "DN")},
               "items_digest_sha256": hv.items_digest(items), "key_sha256": manifest.sha256_file(kp),
               "workbooks_sha256": workbooks, "generated_content_sha256": gen_sha,
               "records_01_content_sha256": manifest.content_sha256(records),
               "rating_guide_sha256": manifest.sha256_file(REPO / "docs" / "RATING_GUIDE.md"),
               "code": "scripts/human_validation.py g3-kit; phishbench.human_validation.draw_family_check"}
        (G3 / "kit_manifest.json").write_text(json.dumps(kit, indent=2) + "\n", encoding="utf-8")
        print(kit["items"], "| DN parents shared with RW:", report[1]["parents_shared_with_other_part"], "| ->", out, "| key ->", kp)
        return 0
    if argv[:1] == ["g3-score"] and len(argv) == 2:
        import json
        from phishbench import manifest
        key = _read(Path(argv[1]))
        for k in key:
            k["label"] = int(k["label"])
        folder = G3 / "ratings"
        S = hv.summarize(key, _read(folder / "rater_A.csv"), _read(folder / "rater_B.csv"), _read(folder / "adjudication.csv"),
                         seed=G3_SEED)
        out = G3 / "score"
        for name in ("agreement", "rates"):
            _write(out / f"{name}.csv", S[name], list(S[name][0]))
        cols = sorted({c for y in S["items"] for c in y}, key=lambda c: (c.startswith(("A_", "B_", "final_")), c))
        _write(out / "items.csv", S["items"], cols)
        adj = _read(folder / "adjudication.csv")
        summary = {"decision": "D057", "role": "descriptive; no decision of 07 depends on it", "generator": G3_GENERATOR,
                   "n_items": len(key), "n_disagreements": S["n_disagreements"],
                   "resolved_by": {w: sum(r["note"] == f"decided by {w}" for r in adj) for w in ("raters", "coordinator")},
                   "kappa_rewrite_label": S["kappa_rewrite_label"],
                   "label_preservation": S["decisions"][G3_GENERATOR]["label_preservation"],
                   "label_preservation_ci95": S["decisions"][G3_GENERATOR]["ci95"],
                   "key_sha256": manifest.sha256_file(Path(argv[1]))}
        (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(summary, indent=1))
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
