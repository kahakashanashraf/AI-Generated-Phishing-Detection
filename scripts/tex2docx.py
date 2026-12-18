"""Convert paper/plos/main.tex (this manuscript only) into an editable Word file.

Usage: python tex2docx.py MAIN_TEX BBL FIG_DIR OUT_DOCX
Citations become [n] in order of first citation (PLOS style), cross-references become numbers,
figures are inserted from FIG_DIR, display equations are kept as readable linear text.
"""
import re, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

MAIN, BBL, FIGDIR, OUT = map(Path, sys.argv[1:5])
src = MAIN.read_text(encoding="utf-8")
body = src[src.index(r"\begin{document}") + len(r"\begin{document}"): src.index(r"\bibliography{")]
body = re.sub(r"(?<!\\)%.*", "", body)                      # comments

# ---------- numbering ----------
cite_order = []
for m in re.finditer(r"\\cite\{([^}]*)\}", body):
    for k in m.group(1).split(","):
        k = k.strip()
        if k not in cite_order:
            cite_order.append(k)
cite_num = {k: i + 1 for i, k in enumerate(cite_order)}
labels = {}
for env, prefix in (("table", "table"), ("figure", "fig"), ("equation", "eq")):
    n = 0
    for m in re.finditer(r"\\begin\{%s\}(.*?)\\end\{%s\}" % (env, env), body, re.S):
        n += 1
        lm = re.search(r"\\label\{([^}]*)\}", m.group(1))
        if lm:
            labels[lm.group(1)] = n
FIGFILES = {f"fig{i}": p for i, p in enumerate(sorted(FIGDIR.glob("Fig*.png")), 1)}

# ---------- inline LaTeX to runs ----------
SYM = {r"\tau": "τ", r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\Delta": "Δ", r"\kappa": "κ",
       r"\lambda": "λ", r"\pi": "π", r"\chi": "χ", r"\ell": "ℓ", r"\pm": "±", r"\geq": "≥", r"\leq": "≤", r"\times": "×",
       r"\in": "∈", r"\sum": "Σ", r"\min": "min", r"\max": "max", r"\Pr": "Pr", r"\mathrm{logit}": "logit", r"\cdot": "·",
       r"\quad": " ", r"\qquad": "  ", r"\,": " ", r"\left": "", r"\right": "", r"\Big": "", r"\%": "%", r"\{": "{", r"\}": "}"}

def math_text(s):
    s = re.sub(r"\\(mathbf|mathcal|mathrm|boldsymbol|tilde|text)\{([^{}]*)\}", r"\2", s)
    s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\frac\{(.*?)\}\{(.*?)\}", r"(\1)/(\2)", s)
    for k in sorted(SYM, key=len, reverse=True):
        s = s.replace(k, SYM[k])
    s = s.replace(r"\mathbf", "").replace(r"\mathcal", "")
    s = re.sub(r"_\{([^{}]*)\}", r"\1", s); s = re.sub(r"\^\{([^{}]*)\}", r"^\1", s)
    s = s.replace("_", "").replace("{", "").replace("}", "").replace("\\", "")
    return re.sub(r"\s+", " ", s).strip()

def ref_text(s):
    s = re.sub(r"\\cite\{([^}]*)\}", lambda m: "[" + ",".join(str(cite_num[k.strip()]) for k in m.group(1).split(",")) + "]", s)
    s = re.sub(r"\\nameref\{([^}]*)\}", lambda m: m.group(1).replace("_", " "), s)
    s = re.sub(r"\\ref\{([^}]*)\}", lambda m: str(labels.get(m.group(1), "??")), s)
    for a, b in ((r"\\`o", "ò"), (r"\\`e", "è"), (r"\\'e", "é"), (r"\\'a", "á"), (r'\\"o', "ö"), (r'\\"u', "ü"), (r"\\`a", "à")):
        s = re.sub(a, b, s)
    s = s.replace("~", " ").replace("``", "“").replace("''", "”").replace("---", "—").replace("--", "–")
    s = s.replace(r"\%", "%").replace(r"\&", "&").replace(r"\_", "_").replace(r"\textbar{}", "|").replace(r"\newline", " ")
    s = s.replace(r"\\", " ").replace(r"\thickhline", "").replace(r"\hline", "")
    return s

def runs(s, bold=False, italic=False, hl=False, sup=False):
    """Return a list of (text, bold, italic, highlight, superscript)."""
    out, i = [], 0
    s = ref_text(s)
    pat = re.compile(r"\\(textbf|emph|pending|texttt|textsuperscript|textsubscript)\{|\$")
    while i < len(s):
        m = pat.search(s, i)
        if not m:
            out.append((s[i:], bold, italic, hl, sup)); break
        if m.start() > i:
            out.append((s[i:m.start()], bold, italic, hl, sup))
        if m.group(0) == "$":
            j = s.index("$", m.end())
            out.append((math_text(s[m.end():j]), bold, True, hl, sup)); i = j + 1; continue
        depth, j = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0); j += 1
        inner, cmd = s[m.end():j - 1], m.group(1)
        if cmd == "pending":
            out += runs("[PENDING: " + inner + "]", True, italic, True, sup)
        else:
            out += runs(inner, bold or cmd == "textbf", italic or cmd == "emph", hl, sup or cmd == "textsuperscript")
        i = j
    return [(re.sub(r"\\[a-zA-Z]+\*?", "", t).replace("{", "").replace("}", ""), *f) for t, *f in out]

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
for lvl, size in ((1, 15), (2, 13), (3, 11.5)):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Arial"; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = RGBColor(0, 0, 0)
sec = doc.sections[0]; sec.left_margin = sec.right_margin = Inches(1); sec.top_margin = sec.bottom_margin = Inches(1)

def para(text, style=None, align=None, size=None, **kw):
    p = doc.add_paragraph(style=style)
    for t, b, it, hl, sp in runs(text, **kw):
        if not t:
            continue
        r = p.add_run(t); r.bold = b or None; r.italic = it or None; r.font.superscript = sp or None
        if hl:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if size:
            r.font.size = Pt(size)
    if align:
        p.alignment = align
    return p

def table_from(tex):
    cap = re.search(r"\\caption\{(.*?)\}\s*\n?\\begin\{tabular\}", tex, re.S)
    lab = re.search(r"\\label\{([^}]*)\}", tex)
    n = labels.get(lab.group(1)) if lab else "?"
    para(r"\textbf{Table %s. }" % n + (cap.group(1).strip() if cap else ""))
    tab = re.search(r"\\begin\{tabular\}\{.*?\}\s*\n(.*?)\\end\{tabular\}", tex, re.S).group(1)
    rows = [r for r in (x.strip() for x in re.split(r"\\\\", tab)) if r.replace(r"\hline", "").replace(r"\thickhline", "").strip()]
    raw = [[c.strip() for c in re.split(r"(?<!\\)&", r.replace(r"\thickhline", "").replace(r"\hline", ""))] for r in rows]
    cells, merges = [], []
    for i, r in enumerate(raw):
        row = []
        for c in r:
            mc = re.match(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}$", c, re.S)
            if mc:
                merges.append((i, len(row), len(row) + int(mc.group(1)) - 1)); row += [mc.group(2)] + [""] * (int(mc.group(1)) - 1)
            else:
                row.append(c)
        cells.append(row)
    ncol = max(len(r) for r in cells)
    t = doc.add_table(rows=len(cells), cols=ncol); t.style = "Table Grid"
    for i, r in enumerate(cells):
        for j, c in enumerate(r):
            cell = t.cell(i, j); cell.text = ""
            for tx, b, it, hl, sp in runs(c):
                rr = cell.paragraphs[0].add_run(tx); rr.bold = b or None; rr.italic = it or None
                rr.font.size = Pt(9); rr.font.superscript = sp or None
                if hl:
                    rr.font.highlight_color = WD_COLOR_INDEX.YELLOW
    for i, a, b in merges:
        m = t.cell(i, a).merge(t.cell(i, b))
        for extra in m.paragraphs[1:]:
            extra._p.getparent().remove(extra._p)
    note = re.search(r"\\begin\{flushleft\}(.*?)\\end\{flushleft\}", tex, re.S)
    if note:
        para(note.group(1).strip(), size=9)

def figure_from(tex):
    lab = re.search(r"\\label\{([^}]*)\}", tex).group(1)
    n = labels[lab]; f = FIGFILES.get(lab)
    if f and f.exists():
        doc.add_picture(str(f), width=Inches(6.2)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = re.search(r"\\caption\{(.*)\}\s*\\label", tex, re.S).group(1).strip()
    para(r"\textbf{Fig %s. }" % n + cap, size=10)

def equation_from(tex):
    lab = re.search(r"\\label\{([^}]*)\}", tex)
    e = re.sub(r"\\label\{[^}]*\}", "", tex).strip()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER   # LaTeX kept verbatim, so an edit can go straight back into main.tex
    r = p.add_run(" ".join(e.split()) + "    (Eq %s)" % (labels.get(lab.group(1), "") if lab else "")); r.font.name = "Consolas"; r.font.size = Pt(9.5)

# ---------- front matter ----------
fm = re.search(r"\\begin\{flushleft\}(.*?)\\end\{flushleft\}", body, re.S).group(1)
title = re.search(r"\\textbf\{(.*?)\}\s*\}", fm, re.S).group(1)
para(title, align=None, size=16, bold=True)
authors = re.search(r"\\\\\s*\n(.*?)\\\\\s*\n\\bigskip", fm, re.S).group(1)
para(" ".join(authors.split()))
for aff in re.findall(r"\\textbf\{(\d)\}(.*?)(?=\\\\|\\bigskip)", fm, re.S):
    para(r"\textsuperscript{%s} %s" % (aff[0], aff[1].strip()), size=10)
para(re.search(r"\\bigskip\s*(\*.*?)$", fm.strip(), re.S).group(1).strip(), size=10)
body = body[body.index(r"\end{flushleft}") + len(r"\end{flushleft}"):]

# ---------- body ----------
body = re.sub(r"\\(clearpage|linenumbers|nolinenumbers|centering)\b", "", body)
body = re.sub(r"\\newgeometry\{[^}]*\}", "", body)
body = re.sub(r"\\label\{S\d_(File|Fig|Table)\}", "", body)
tok = re.compile(r"\\begin\{(table|figure|equation|enumerate|itemize)\}(.*?)\\end\{\1\}|\\(section|subsection|subsubsection|paragraph)\*\{([^}]*)\}", re.S)
pos = 0
def flush(text):
    for chunk in re.split(r"\n\s*\n", text):
        c = " ".join(chunk.split())
        if c:
            para(c)
for m in tok.finditer(body):
    flush(body[pos:m.start()]); pos = m.end()
    if m.group(3):
        lvl = {"section": 1, "subsection": 2, "subsubsection": 3}.get(m.group(3))
        if lvl:
            doc.add_heading(ref_text(m.group(4)), level=lvl)
        else:
            para(r"\textbf{%s}" % m.group(4))
        continue
    env, inner = m.group(1), m.group(2)
    if env == "table":
        table_from(inner)
    elif env == "figure":
        figure_from(inner)
    elif env == "equation":
        equation_from(inner)
    else:
        for k, it in enumerate([x for x in re.split(r"\\item", inner) if x.strip()], 1):
            lab = re.match(r"\[([^\]]*)\]\s*", it.strip())
            text = it.strip()[lab.end():] if lab else it.strip()
            para((lab.group(1) + " " if lab else (f"{k}. " if env == "enumerate" else "• ")) + " ".join(text.split()))
flush(body[pos:])

# ---------- references ----------
doc.add_heading("References", level=1)
bbl = BBL.read_text(encoding="utf-8")
items = dict((k, v) for k, v in re.findall(r"\\bibitem\{([^}]*)\}\s*(.*?)(?=\\bibitem|\\end\{thebibliography\})", bbl, re.S))
for k in cite_order:
    v = items.get(k, k)
    v = re.sub(r"\\href\s*\{[^}]*\}\s*\{([^}]*)\}", r"\1", v).replace(r"\newblock", " ")
    v = re.sub(r"\\url\{([^}]*)\}", r"\1", v)
    para(f"{cite_num[k]}. " + " ".join(v.split()), size=10)
doc.save(OUT)
print("citations", len(cite_order), "tables", sum(1 for l in labels if l.startswith("table")), "figures", len(FIGFILES), "->", OUT)
