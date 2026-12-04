# -*- coding: utf-8 -*-
"""Render the STROBE checklist (markdown) to a submission-ready PDF.

PeerJ's Author Instructions require Supplemental Articles to be supplied as
PDF ("Supplemental Articles: Submit as PDF"), while Supplemental Data and
Supplemental Tables may be DOCX.  No Word/LibreOffice binary is available on
this machine, so the PDF is typeset directly from the markdown source with
reportlab.  This is deterministic and does not depend on any office suite.

Supports the subset of markdown actually used by reports/MVP_STROBE_checklist.md:
  - '#'/'##' headings
  - pipe tables (with header separator row)
  - paragraphs
  - inline **bold** and *italic*
  - a leading '# ' H1 and '**Label:** text' bold-lead paragraphs

Usage:
    python scripts/build_strobe_pdf.py [--out PATH]
"""
from __future__ import annotations

import argparse
import os
import re
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    KeepTogether,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reports", "MVP_STROBE_checklist.md")
DEFAULT_OUT = os.path.join(ROOT, "PeerJ_submission_v2.0.0", "Supplemental Article S1.pdf")


# --------------------------------------------------------------------------- #
# fonts
# --------------------------------------------------------------------------- #
def register_fonts() -> tuple[str, str, str]:
    """Register a Unicode TrueType family; fall back to Helvetica."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    candidates = []
    try:  # DejaVu ships with matplotlib and covers ↑ ↓ ₂ ≤ ρ –
        import matplotlib

        d = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
        candidates.append(d)
    except Exception:
        pass
    candidates.append(r"C:\Windows\Fonts")

    for d in candidates:
        reg = os.path.join(d, "DejaVuSans.ttf")
        bold = os.path.join(d, "DejaVuSans-Bold.ttf")
        ital = os.path.join(d, "DejaVuSans-Oblique.ttf")
        if all(os.path.exists(p) for p in (reg, bold, ital)):
            pdfmetrics.registerFont(TTFont("Body", reg))
            pdfmetrics.registerFont(TTFont("Body-Bold", bold))
            pdfmetrics.registerFont(TTFont("Body-Italic", ital))
            pdfmetrics.registerFontFamily(
                "Body", normal="Body", bold="Body-Bold", italic="Body-Italic",
                boldItalic="Body-Bold",
            )
            return "Body", "Body-Bold", "Body-Italic"

    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


# --------------------------------------------------------------------------- #
# inline markdown
# --------------------------------------------------------------------------- #
def inline(text: str) -> str:
    """Convert inline markdown to reportlab mini-HTML (escaped)."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # images/links are not present in this source; strip md link syntax defensively
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+)`", r"<font face='Courier'>\1</font>", text)
    return text


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def is_sep(line: str) -> bool:
    return bool(re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", line)) and "-" in line


# --------------------------------------------------------------------------- #
# flowable construction
# --------------------------------------------------------------------------- #
def build_styles(font: str, bold: str, italic: str) -> dict[str, ParagraphStyle]:
    ss = getSampleStyleSheet()
    base = dict(fontName=font, alignment=TA_LEFT, textColor=colors.HexColor("#111111"))
    return {
        "h1": ParagraphStyle("h1", fontName=bold, fontSize=14.5, leading=18,
                             spaceBefore=0, spaceAfter=10, alignment=TA_LEFT,
                             textColor=colors.HexColor("#000000")),
        "h2": ParagraphStyle("h2", fontName=bold, fontSize=11.5, leading=15,
                             spaceBefore=12, spaceAfter=6, alignment=TA_LEFT),
        "p": ParagraphStyle("p", fontSize=9.2, leading=12.6, spaceAfter=6, **base),
        "cell": ParagraphStyle("cell", fontSize=7.9, leading=10.2, **base),
        "head": ParagraphStyle("head", fontSize=8.1, leading=10.4, fontName=bold,
                               alignment=TA_LEFT, textColor=colors.white),
        "li": ParagraphStyle("li", fontSize=9.2, leading=12.4, **base),
    }


def md_to_flowables(md: str, st: dict) -> list:
    lines = md.splitlines()
    flow: list = []
    i = 0
    cols_total = 7.0 * inch  # usable width: 8.5 - 2*0.75

    while i < len(lines):
        line = lines[i]
        s = line.strip()

        if not s:
            i += 1
            continue

        # table block
        if s.startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            header = split_row(s)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i].strip()))
                i += 1
            n = len(header)
            # width heuristic: '#' column narrow, last column widest
            if n == 3:
                widths = [0.30 * inch, 1.75 * inch, cols_total - 0.30 * inch - 1.75 * inch]
            else:
                widths = [cols_total / n] * n
            data = [[Paragraph(inline(c), st["head"]) for c in header]]
            for r in rows:
                r = (r + [""] * n)[:n]
                data.append([Paragraph(inline(c), st["cell"]) for c in r])
            t = Table(data, colWidths=widths, repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#333333")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F4F4F4")]),
            ]))
            flow.append(Spacer(1, 4))
            flow.append(t)
            flow.append(Spacer(1, 8))
            continue

        # headings
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level = len(m.group(1))
            txt = inline(m.group(2))
            flow.append(Paragraph(txt, st["h1"] if level == 1 else st["h2"]))
            i += 1
            continue

        # bullet list
        if re.match(r"^[-*+]\s+", s):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append(ListItem(Paragraph(inline(re.sub(r"^\s*[-*+]\s+", "", lines[i])), st["li"]),
                                      leftIndent=12))
                i += 1
            flow.append(ListFlowable(items, bulletType="bullet", start="•", leftIndent=14))
            continue

        # paragraph: gather until blank line / block start
        buf = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if (not nxt.strip() or nxt.strip().startswith("|")
                    or re.match(r"^(#{1,4})\s+", nxt.strip())
                    or re.match(r"^\s*[-*+]\s+", nxt)):
                break
            buf.append(nxt.strip())
            i += 1
        flow.append(Paragraph(inline(" ".join(buf)), st["p"]))

    return flow


def build(args_src: str = SRC, args_out: str = DEFAULT_OUT) -> int:
    """Render the checklist; callable from build_peerj_pack.build_si_article."""
    font, bold, italic = register_fonts()
    st = build_styles(font, bold, italic)
    md = open(args_src, encoding="utf-8").read()
    flow = md_to_flowables(md, st)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont(font, 7.5)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(0.75 * inch, 0.5 * inch, "Supplemental Article S1 — STROBE 2007 checklist")
        canvas.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, f"page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        args_out, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.7 * inch, bottomMargin=0.75 * inch,
        title="STROBE 2007 checklist", author="Yongxin Yang",
        subject="Supplemental Article S1",
    )
    doc.build(flow, onFirstPage=footer, onLaterPages=footer)
    size = os.path.getsize(args_out)
    print(f"wrote {args_out}  ({size/1024:.1f} KB, font={font})")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=SRC)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    return build(args.src, args.out)


if __name__ == "__main__":
    sys.exit(main())
