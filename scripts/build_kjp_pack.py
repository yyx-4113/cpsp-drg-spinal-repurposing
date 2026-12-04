# -*- coding: utf-8 -*-
"""Build the Korean Journal of Pain (KJP) submission pack.

KJP requirements implemented here (from https://www.epain.org/author/authors.php,
revised October 2026):
  * Word/RTF, US Letter or A4, double spacing, >=10 pt, 2 cm side margins,
    3 cm top/bottom margins, line numbers                      -> kjp_document()
  * Double-blind review: the manuscript carries no author names, affiliations,
    e-mail or ORCID; those live on a separate title page file   -> build_title_page()
  * Order: title, abstract, introduction, materials and methods, results,
    discussion, acknowledgments, conflict of interest, funding, generative-AI
    declaration, data availability, author contributions, references, tables,
    figure legends
  * Every major section starts on a new page                  -> page_break_before
  * Page numbers centred at the foot                          -> inherited
  * Abstract <=250 words with Background/Methods/Results/Conclusions
  * >=6 MeSH key words, semicolon separated, final period
  * References: square brackets in text, numbered in citation order
  * Tables inside the article, one per sheet; figures as separate TIF files
  * No separate Conclusion heading (merged into the Discussion)

Not implemented (reported by kjp_gate.py instead of silently "fixed"):
  * the 8000-word meta-analysis limit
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
TITLEPAGE_SRC = os.path.join(ROOT, "reports", "MVP_KJP_titlepage.md")
TABLE4_SRC = os.path.join(ROOT, "reports", "MVP_KJP_table4.md")
LEGENDS_SRC = os.path.join(ROOT, "reports", "MVP_PeerJ_submission.md")
OUT = os.path.join(ROOT, "KJP_submission_v0.1")
FIGDIR = os.path.join(ROOT, "PeerJ_submission_v2.0.0")

RUNNING_TITLE = "DRG nerve-injury programme: repurposing null"
MIN_FONT = 10

# These are separate headings in the KJP template but run on continuously after
# the Acknowledgments, as they do in published KJP articles; forcing a page break
# on each would add five near-empty pages.
BACK_MATTER = ("Conflict of interest", "Funding", "Declaration of generative AI use",
               "Data availability", "Author contributions")

TABLE3_CAPTION = ("Table 3. Reverse-control and enrichment verdicts for the five "
                  "ChEMBL-annotated docking targets.")

SEPARATOR = re.compile(r"^\|[\s:|-]+\|$")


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
    # Metadata is not part of the visible file, but a name here is still an
    # identifier a reviewer can read from the .docx properties.
    cp.author = "KJP blinded manuscript"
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


def pipe_rows(text: str) -> list[list[str]]:
    """All pipe-table rows in a markdown fragment, header first."""
    rows = []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("|") and not SEPARATOR.match(s):
            rows.append(split_row(s))
    return rows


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


# --------------------------------------------------------------------------- #
# title page (separate file: KJP reviews blind)
# --------------------------------------------------------------------------- #
def build_title_page(path: str) -> str:
    md = open(TITLEPAGE_SRC, encoding="utf-8").read()
    doc = kjp_document()
    for line in md.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s.startswith("# "):
            B.para(doc, s[2:].strip(), bold=True, size=14, space_after=12,
                   align=WD_ALIGN_PARAGRAPH.LEFT)
        elif s.startswith("**") and s.count("**") >= 2:
            B.para(doc, s.replace("**", ""), bold=True, space_before=6, space_after=4)
        else:
            B.para(doc, s, space_after=4)
    doc.save(path)
    return path


# --------------------------------------------------------------------------- #
# tables (inside the manuscript, one per sheet)
# --------------------------------------------------------------------------- #
def render_tables(doc) -> int:
    """Append the four display tables, each starting a new sheet.

    Table 3 and Table 4 previously held the same ten docking targets, because
    the merged ten-target sheet (Table 4) was added without retiring the split
    Panel A/Panel B version (Table 3).  The ten-target evidence now lives only
    in Table 4; Table 3 keeps the reverse-control and enrichment verdicts,
    which Table 4 does not carry.
    """
    blocks = BP.table_blocks()
    n = 0

    # ---- Table 1: text table (bulleted), no grid --------------------------
    p = B.para(doc, BP.TABLE1_CAPTION, bold=True, size=12, space_after=8,
               align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.page_break_before = True
    render_body(doc, blocks["1"].split("\n", 1)[1].strip())
    n += 1

    # ---- Table 2: 35 hub genes, rows from the CSV -------------------------
    p = B.para(doc, BP.TABLE2_CAPTION, bold=True, size=10, space_after=8,
               align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.page_break_before = True
    B.add_table(doc, BP.table2_rows(), size=8.5)
    B.para(doc, BP.TABLE2_NOTE, size=8.5, space_before=6)
    n += 1

    # ---- Table 3: reverse-control / enrichment verdicts -------------------
    body3 = blocks["3"]
    verdict = body3.split("(3b)", 1)[1]
    p = B.para(doc, TABLE3_CAPTION, bold=True, size=12, space_after=8,
               align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.page_break_before = True
    B.para(doc, "The ten dockable targets and their meta-analysis evidence are "
                "in Table 4. AUC-based enrichment is reported raw and after "
                "size-independent correction, with the reverse positive control "
                "as the gate.", space_after=8)
    B.add_table(doc, pipe_rows(verdict), size=8)
    flip = [l.strip()[2:] for l in verdict.split("\n") if l.strip().startswith("- Breadth flip")]
    if flip:
        B.para(doc, flip[0], size=9, space_before=8, space_after=0)
    n += 1

    # ---- Table 4: ten tractable targets, merged with a Group column ------
    raw = [b.strip() for b in open(TABLE4_SRC, encoding="utf-8").read().split("\n\n") if b.strip()]
    caption, table_md, note = raw[0], raw[1], raw[2]
    p = B.para(doc, caption, bold=True, size=10, space_after=8,
               align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.page_break_before = True
    B.add_table(doc, pipe_rows(table_md), size=8)
    B.para(doc, note, size=8.5, space_before=6, space_after=0)
    n += 1

    return n


# --------------------------------------------------------------------------- #
# manuscript (blinded)
# --------------------------------------------------------------------------- #
def build_manuscript(path: str) -> str:
    md = open(SRC, encoding="utf-8").read()
    rest = md.split("\n", 1)[1]

    doc = kjp_document()

    # ---- title (blinded: no authors, no affiliations) --------------------
    title = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    B.para(doc, title, bold=True, size=14, space_after=12,
           align=WD_ALIGN_PARAGRAPH.LEFT)

    # ---- abstract .. references ------------------------------------------
    abstract, body = rest.split("## Introduction", 1)
    heading(doc, "Abstract", page_break=False)
    render_body(doc, abstract.replace("## Abstract", "", 1).strip(),
                first_section_new_page=True)
    heading(doc, "Introduction", page_break=True)
    render_body(doc, body, first_section_new_page=True)

    # ---- back matter runs on after the acknowledgments -------------------
    for p in doc.paragraphs:
        if p.text.strip() in BACK_MATTER:
            p.paragraph_format.page_break_before = False

    # ---- tables, then figure legends ------------------------------------
    render_tables(doc)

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

    # Tables now live inside the manuscript.  Remove the standalone files the
    # previous build wrote, so the pack cannot ship the same table twice.
    for f in os.listdir(OUT):
        if re.match(r"^Table \d\.docx$", f):
            os.remove(os.path.join(OUT, f))

    build_manuscript(os.path.join(OUT, "Manuscript.docx"))
    build_title_page(os.path.join(OUT, "Title Page.docx"))
    copy_figures_tif()

    print(f"pack: {OUT}")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f:<28} {os.path.getsize(os.path.join(OUT, f))/1024:8.1f} KB")
    print(f"running title: {RUNNING_TITLE!r} ({len(RUNNING_TITLE)} chars, limit 45)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
