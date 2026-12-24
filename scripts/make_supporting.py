"""Build the Supporting Information files that depend only on committed documents and code.

Usage: python scripts/make_supporting.py
Writes paper/plos/supporting/:
  S1_Table_deviations.csv   every dated deviation of docs/PREREGISTRATION_V2.md section 9 (number, date, timing, summary)
  S3_File_precision.md      docs/PRECISION_PLAN.md
  S5_File_licences.md       paper/DATASET_LICENSES.md
  S6_File_prompts.md        the frozen generation prompts, the judge prompt and the decoding settings, verbatim from the code
  S7_File_rating_guide.md   docs/RATING_GUIDE.md
S2 (REFORMS) and S4 (tables and figures of notebook 08) are produced separately. S1 Fig comes from make_data_figures.py.
"""
import ast
import csv
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from phishbench.generation import DECODING, PROMPTS  # noqa: E402

OUT = REPO / "paper" / "plos" / "supporting"
OUT.mkdir(parents=True, exist_ok=True)


def write(name, text):
    (OUT / name).write_bytes((text.rstrip() + "\n").encode("utf-8"))
    print("wrote", name, len(text))


# Deviations whose text names no snapshot: the first Zenodo snapshot that contains them
# (git tags v0.1-protocol for deviations 1-14 and v0.3-prescoring for 16 and 17).
FIRST_SNAPSHOT = {**{n: "10.5281/zenodo.24627573" for n in range(1, 15)},
                  16: "10.5281/zenodo.24653349", 17: "10.5281/zenodo.24653349"}


def deviations():
    text = (REPO / "docs" / "PREREGISTRATION_V2.md").read_text(encoding="utf-8")
    sec = text[text.index("## 9. Deviations"):]
    parts = re.split(r"(?m)^\*\*Deviation (\d+) \((.*?)\)(?::\s*(.*?))?\.?\*\*(.*)$", sec)
    rows = []
    for k in range(1, len(parts), 5):
        num, when, title, rest, body = parts[k], parts[k + 1], parts[k + 2], parts[k + 3], parts[k + 4]
        date, _, timing = when.partition(", ")
        first = re.search(r"\*What changed:\*\s*(.+)", body)
        summary = (title or "").strip() or (first[1].strip() if first else "")
        summary = re.sub(r"[`*]", "", summary).rstrip(". ")
        zen = re.search(r"10\.5281/zenodo\.\d+", rest + body)
        rows.append({"number": int(num), "date": date, "timing": timing.rstrip("."), "summary": summary[0].upper() + summary[1:] + ".",
                     "zenodo_doi": zen[0] if zen else FIRST_SNAPSHOT.get(int(num), "")})
    assert [r["number"] for r in rows] == list(range(1, len(rows) + 1)), [r["number"] for r in rows]
    return rows


rows = deviations()
with (OUT / "S1_Table_deviations.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("wrote S1_Table_deviations.csv", len(rows), "deviations")

b06 = (REPO / "scripts" / "notebook_builders" / "build_06.py").read_text(encoding="utf-8")
m = re.search(r'"JUDGE_PROMPT":\s*\((.*?)\),\n', b06, re.S)
judge = ast.literal_eval("(" + m[1] + ")")
NAMES = {"L1": "L1, proofread", "L2": "L2, polish", "L3": "L3, rewrite (also used for phishing emails)", "L4": "L4, compose (legitimate only)"}
s6 = ["# S6 File. Prompts and decoding", "",
      "The text in braces is replaced by the email. In L1 to L3, every URL, email address and telephone number in the email is replaced by an indexed "
      "token before generation and restored afterwards. No system prompt is used, and the prompts do not mention the label.", ""]
for lv, p in PROMPTS.items():
    s6 += [f"## {NAMES[lv]}", "", "```", p, "```", ""]
s6 += ["## LLM judge (detector D6)", "", "```", judge, "```", "", "## Decoding (all generators)", ""]
s6 += [f"- {k}: {v}" for k, v in DECODING.items()] + ["- one output per input; one random seed per batch, derived from the hash of its sample identifiers"]
write("S6_File_prompts.md", "\n".join(s6))
for name, src in (("S3_File_precision.md", "docs/PRECISION_PLAN.md"), ("S5_File_licences.md", "paper/DATASET_LICENSES.md"),
                  ("S7_File_rating_guide.md", "docs/RATING_GUIDE.md")):
    write(name, (REPO / src).read_text(encoding="utf-8"))

# S2 File: the REFORMS checklist without the working notes and the status column
rows2 = [l.rsplit(" | ", 1)[0] + " |" for l in (REPO / "paper/REFORMS_CHECKLIST.md").read_text(encoding="utf-8").splitlines() if re.match(r"\| (\d[a-z]|Item) \|", l)]
write("S2_File_reforms.md", "\n".join(["# S2 File. REFORMS checklist", "",
      "Items from Kapoor S, et al. REFORMS: Consensus-based recommendations for machine-learning-based science. Science Advances. 2024;10(18). doi:10.1126/sciadv.adk3452.",
      "\"Manuscript\" names the section, table or file of the paper. \"Details\" points to the pre-registration (\u00a7), the decision log (D) and files in the repository.", "",
      rows2[0], "|---|---|---|---|", *rows2[1:]]))
