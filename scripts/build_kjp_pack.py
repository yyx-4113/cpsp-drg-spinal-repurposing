# -*- coding: utf-8 -*-
"""Build the Korean Journal of Pain (KJP) submission pack.

KJP requirements implemented here (from https://www.epain.org/author/authors.php,
revised October 2026):
  * Word/RTF, US Letter or A4, double spacing, >=10 pt, 2 cm side margins,
    3 cm top/bottom margins, line numbers                      -> kjp_document()
  * Order: title page, abstract, introduction, materials and methods, results,
    discussion, acknowledgments, references, tables, figure legends
  * Every major section starts on a new page                  -> page_break_before
  * Page numbers centred at the foot                          -> inherited
  * Abstract <=250 words with Background/Methods/Results/Conclusions
  * >=6 MeSH key words, semicolon separated, final period
  * References: square brackets in text, numbered in citation order
  * Tables and figures as separate files, figures as TIF/JPG

Not implemented (reported by kjp_gate.py instead of silently "fixed"):
  * the 8000-word meta-analysis limit - the converted main text is well over it
  * the one table still embedded in Results (the docking target list)
"""
from __future__ import annotations

import os
import re
import sys

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import build_sr_submission_pack as B
import build_peerj_pack as BP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reports", "MVP_KJP_submission.md")
LEGENDS_SRC = os.path.join(ROOT, "reports", "MVP_PeerJ_submission.md")
OUT = os.path.join(ROOT, "KJP_submission_v0.1")
FIGDIR = os.path.join(ROOT, "PeerJ_submission_v2.0.0")

RUNNING_TITLE = "DRG nerve-injury programme: repurposing null"
MIN_FONT = 10


def kjp_document():
    doc = B.new_document()
    normal = doc.styles["Normal"]
    normal.font.name = B.BODY_FONT
    normal.font.size = Pt(11)               # KJP: font size 10 or larger
    pf = normal.paragraph_format
    pf.line_spacing = 2.0                   # KJP: double spacing
    pf.space_after = Pt(0)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2)     # KJP: 2 cm sides
        s.top_margin = s.bottom_margin = Cm(3)     # KJP: 3 cm top/bottom
        ln = OxmlElement("w:lnNumType")            # KJP: line numbers
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        s._sectPr.append(ln)
    cp = doc.core_properties
    cp.author = "Yongxin Yang"
    cp.title = B.MS_TITLE
    return doc


def heading(doc, text, *, page_break=True, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.name = B.BODY_FONT
    run.font.size = Pt(12 if level == 1 else 11)
    pf = p.paragraph_format
    pf.page_break_before = page_break
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    return p


def subheading(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.italic = True
    run.font.name = B.BODY_FONT
    run.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    return p


def add_pipe_table(doc, rows):
    width = len(rows[0])
    t = doc.add_table(rows=len(rows), cols=width)
    t.style = "Table Grid"
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.size = Pt(9)
            run.bold = (r == 0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)


def split_row(line):
    line = line.strip().strip("|")
    return [c.strip() for c in line.split("|")]


def render_body(doc, md, *, first_section_new_page=False):
    """Render markdown with KJP section rules."""
    lines = md.split("\n")
    i = 0
    pending_break = first_section_new_page
    while i < len(lines):
        s = lines[i].strip()

        if not s:
            i += 1
            continue

        if s.startswith("## "):
            heading(doc, s[3:].strip(), page_break=pending_break or not first_section_new_page)
            i += 1
            continue

        if s.startswith("### "):
            subheading(doc, s[4:].strip())
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip()):
            rows = [split_row(s)]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            add_pipe_table(doc, rows)
            B.para(doc, "", space_after=4)
            continue

        if re.match(r"^[-*+]\s+", s):
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                txt = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                B.para(doc, "• " + txt, space_after=0)
                i += 1
            continue

        buf = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if (not nxt.strip() or nxt.strip().startswith("|")
                    or nxt.strip().startswith("##") or nxt.strip().startswith("###")
                    or re.match(r"^\s*[-*+]\s+", nxt)):
                break
            buf.append(nxt.strip())
            i += 1
        B.para(doc, " ".join(buf), space_after=0)


def build_title_page(doc, title_line: str):
    B.para(doc, "Title", bold=True, size=11, space_after=2)
    B.para(doc, title_line, bold=True, size=14, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=10)


def build_manuscript(path: str, title: str) -> str:
    md = open(SRC, encoding="utf-8").read()

    # split the md: title page block is everything before "## Abstract"
    head, rest = md.split("## Abstract", 1)
    rest = "## Abstract" + rest

    doc = kjp_document()

    # ---- title page -------------------------------------------------------
    for line in head.split("\n"):
        s = line.strip()
        if not s or s == "---":
            continue
        if s.startswith("# "):
            build_title_page(doc, s[2:].strip())
        elif s.startswith("**Corresponding author:**"):
            B.para(doc, "**Corresponding author.** " + s.split("**", 2)[2].strip(" :"),
                   space_before=8, space_after=0)
        elif s.startswith("¹"):
            B.para(doc, s, space_after=0)
        else:
            B.para(doc, s, bold=True, space_after=0)

    B.para(doc, f"**Running title.** {RUNNING_TITLE}", space_before=8, space_after=0)

    # ---- abstract .. references ------------------------------------------
    # Abstract starts a new page but is not itself a "major section" break target
    abstract, body = rest.split("## Introduction", 1)
    heading(doc, "Abstract", page_break=True)
    render_body(doc, abstract.replace("## Abstract", "", 1).strip(), first_section_new_page=True)
    heading(doc, "Introduction", page_break=True)
    render_body(doc, body, first_section_new_page=True)

    # ---- figure legends on their own page --------------------------------
    legends = open(LEGENDS_SRC, encoding="utf-8").read()
    legends = legends.split("## Figure legends", 1)[1]
    heading(doc, "Figure legends", page_break=True)
    for block in re.split(r"\n(?=\*\*Figure \d)", legends.strip()):
        s = block.strip()
        if not s:
            continue
        m = re.match(r"\*\*(Figure \d\..*?)\*\*\s*\n?(.*)", s, re.S)
        if m:
            B.para(doc, m.group(1), bold=True, space_after=0)
            B.para(doc, m.group(2).replace("\n", " ").strip(), space_after=8)
        else:
            B.para(doc, s, space_after=8)

    doc.save(path)
    return path


def build_table4() -> str:
    """Table 4: the ten tractable docking targets.

    These rows used to sit inside Results as two inline markdown tables
    (Panel A and Panel B).  KJP wants tables on separate sheets, and the
    journal allows at most 10 display items, so the two panels are merged
    into one sheet with a Group column rather than split into two files.
    """
    src = open(os.path.join(ROOT, "reports", "MVP_KJP_table4.md"),
               encoding="utf-8").read().strip()
    blocks = [b.strip() for b in src.split("\n\n") if b.strip()]
    doc = kjp_document()
    caption, *rest = blocks
    B.para(doc, caption, bold=True, size=12, space_after=8, align=WD_ALIGN_PARAGRAPH.LEFT)
    for b in rest:
        B.render_markdown(doc, b)
    path = os.path.join(OUT, "Table 4.docx")
    doc.save(path)
    return path


def copy_figures_tif() -> list[str]:
    from PIL import Image

    made = []
    for n in range(1, 6):
        src = os.path.join(FIGDIR, f"Figure {n}.png")
        dst = os.path.join(OUT, f"Fig. {n}.tif")
        im = Image.open(src)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            flat = Image.new("RGB", im.size, (255, 255, 255))
            flat.paste(im, mask=im.split()[-1])
            im = flat
        else:
            im = im.convert("RGB")
        im.save(dst, "TIFF", compression="tiff_lzw", dpi=(350, 350))
        made.append(dst)
    return made


def main() -> int:
    os.makedirs(OUT, exist_ok=True)

    md = open(SRC, encoding="utf-8").read()
    title = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    build_manuscript(os.path.join(OUT, "Manuscript.docx"), title)

    # tables: reuse the PeerJ builders so the numbers cannot drift
    blocks = BP.table_blocks()
    BP.OUT = OUT
    BP.build_table1(blocks["1"])
    BP.build_table2()
    BP.build_table3(blocks["3"])
    build_table4()

    figs = copy_figures_tif()

    print(f"pack: {OUT}")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f:<28} {os.path.getsize(os.path.join(OUT, f))/1024:8.1f} KB")
    print(f"running title: {RUNNING_TITLE!r} ({len(RUNNING_TITLE)} chars, limit 45)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
