"""Surface-format audit of the human cells (no detector score is read; no text is written).

Some public email compilations ship lower-cased, tokenised text (for example "daren , please ..."). An LLM output restores
ordinary casing and spacing, so a difference between L0 and L1-L4 can reflect restored formatting as well as AI wording.
For every human cell this script reports aggregate markers only:
  no_uppercase       share of emails without any upper-case letter (subject + body)
  space_before_punct mean share of , . ? ! marks preceded by a space
  tokenised          share of emails where at least half of those marks are preceded by a space (emails with >= 3 marks)
  no_newline         share of bodies without a line break

Usage: python scripts/check_surface_format.py <records.jsonl.gz> [<records_ext3.jsonl.gz>]
Writes docs/surface_format.json (counts and shares per cell).
"""
import gzip
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PUNCT = re.compile(r"\w(\s?)[,.?!](?=\s|$)")
# Punctuation followed by white space or the end of the text, so that links and decimals do not count.


def markers(rec: dict) -> dict:
    text = f"{rec.get('subject') or ''}\n{rec.get('body') or ''}"
    marks = PUNCT.findall(text)
    share = sum(1 for m in marks if m) / len(marks) if marks else None
    return {"no_upper": not any(ch.isupper() for ch in text), "share": share, "n_marks": len(marks),
            "no_newline": "\n" not in (rec.get("body") or "").strip()}


def main(paths):
    by_cell = defaultdict(list)
    for p in paths:
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                by_cell[r["cell"]].append(markers(r))
    out = {}
    for cell, ms in sorted(by_cell.items()):
        shares = [m["share"] for m in ms if m["share"] is not None]
        long_ = [m for m in ms if m["n_marks"] >= 3]
        out[cell] = {"n": len(ms), "no_uppercase": round(sum(m["no_upper"] for m in ms) / len(ms), 4),
                     "space_before_punct": round(sum(shares) / len(shares), 4) if shares else None,
                     "tokenised": round(sum(m["share"] >= 0.5 for m in long_) / len(long_), 4) if long_ else None,
                     "n_with_3_marks": len(long_),
                     "no_newline": round(sum(m["no_newline"] for m in ms) / len(ms), 4)}
    dest = Path(__file__).resolve().parents[1] / "docs" / "surface_format.json"
    dest.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{'cell':26s} {'n':>6s} {'no_upper':>9s} {'sp_punct':>9s} {'tokenised':>9s} {'no_newline':>10s}")
    for c, v in out.items():
        print(f"{c:26s} {v['n']:6d} {v['no_uppercase']:9.3f} {v['space_before_punct'] if v['space_before_punct'] is not None else float('nan'):9.3f} "
              f"{v['tokenised'] if v['tokenised'] is not None else float('nan'):9.3f} {v['no_newline']:10.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
