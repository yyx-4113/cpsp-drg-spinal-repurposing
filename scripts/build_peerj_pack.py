#!/usr/bin/env python3
"""Build the PeerJ submission pack.

PeerJ differs from PLOS ONE in ways that are mechanical but consequential, all
verified at https://peerj.com/about/author-instructions/ on 2026-12-04:

  - figures and tables are uploaded as SEPARATE files (Figure 1.png,
    Table 1.docx); nothing is embedded in the manuscript
  - the manuscript opens with an Author Cover Page and carries line numbers,
    12 pt Times, 1-inch margins
  - standard sections are Introduction / Materials & Methods / Results /
    Discussion / Conclusions / Acknowledgments / References
  - references use author-year citations sorted by author then year

Run:  python scripts/build_peerj_pack.py
Then: python scripts/peerj_gate.py
"""

from __future__ import annotations

import csv
import glob
import os
import re
import shutil

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

import build_sr_submission_pack as B

ROOT = B.ROOT
REP = B.REP
OUT = os.path.join(ROOT, "PeerJ_submission_v2.0.0")

MS = os.path.join(REP, "MVP_PeerJ_submission.md")
TABLES_MD = os.path.join(REP, "MVP_PeerJ_tables.md")
SI_S1 = os.path.join(REP, "MVP_PeerJ_supplemental_S1.md")
SI_TABLES = B.SUP
STROBE = B.STROBE
FIGDIR = os.path.join(ROOT, "figures")


# --------------------------------------------------------------------------- #
# document helpers
# --------------------------------------------------------------------------- #
def peerj_document():
    doc = B.new_document()
    for s in doc.sections:
        # PeerJ: line numbers, continuous
        sectPr = s._sectPr
        ln = OxmlElement("w:lnNumType")
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        sectPr.append(ln)
    return doc


def heading(doc, text, level):
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(text)
    run.bold = True
    run.font.name = B.BODY_FONT
    run.font.size = Pt(13 if level == 1 else 12)
    run.font.color.rgb = RGBColor(0, 0, 0)
    p.paragraph_format.space_before = Pt(10 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    return p


TABLE_SEP = re.compile(r"\|[\s:|-]+\|")


def render(doc, md: str, *, skip_title=False) -> None:
    lines = md.split("\n")
    i = 0
    while i < len(lines):
        raw = lines[i].rstrip()
        s = raw.strip()
        if not s or s == "---" or s.startswith(">"):
            i += 1
            continue

        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not TABLE_SEP.fullmatch(lines[i].strip()):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            B.add_table(doc, rows, size=8.5)
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level, text = len(m.group(1)), m.group(2)
            if level == 1 and skip_title:
                i += 1
                continue
            if level == 1:
                B.para(doc, text, bold=True, size=14, align=WD_ALIGN_PARAGRAPH.LEFT,
                       space_before=4, space_after=10)
            else:
                heading(doc, text, 1 if level == 2 else 2)
            i += 1
            continue

        if s.startswith("- "):
            B.para(doc, "\u2022 " + s[2:], size=11)
            i += 1
            continue

        p = B.para(doc, s, size=11)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        i += 1


# --------------------------------------------------------------------------- #
# manuscript
# --------------------------------------------------------------------------- #
def build_manuscript() -> str:
    md = open(MS, encoding="utf-8").read()
    title = md.split("\n", 1)[0].lstrip("# ").strip()
    rest = md.split("\n", 1)[1]

    doc = peerj_document()

    # --- Author cover page (PeerJ: first page of the manuscript) -----------
    cover, body = rest.split("## Abstract", 1)
    cover = cover.replace("## Author cover page", "").strip()
    B.para(doc, "Author cover page", bold=True, size=13, space_after=10)
    for line in cover.split("\n"):
        if line.strip():
            B.para(doc, line.strip(), size=12, space_after=6)
    doc.add_page_break()

    # --- body ---------------------------------------------------------------
    render(doc, "## Abstract" + body, skip_title=False)

    path = os.path.join(OUT, "Manuscript.docx")
    doc.save(path)
    return path


# --------------------------------------------------------------------------- #
# tables (separate files)
# --------------------------------------------------------------------------- #
def table_blocks() -> dict[str, str]:
    md = open(TABLES_MD, encoding="utf-8").read()
    parts = re.split(r"^- \*\*Table (\d)\*\*", md, flags=re.M)
    out = {}
    for k in range(1, len(parts), 2):
        out[parts[k]] = parts[k + 1]
    return out


TABLE1_CAPTION = "Table 1. DRG-axis meta-analysis core signature summary."

TABLE2_CAPTION = (
    "Table 2. Thirty-five candidate hub genes identified by the dual-machine-learning "
    "consensus (>=2 of 3 methods: LASSO bootstrap, Random Forest mean-decrease-Gini, "
    "XGBoost |SHAP|). Methods (n/3) = number of selectors nominating the gene; In meta "
    "core = membership in the 2,750-gene core (meta_FDR < 0.05 and consistency >= 0.8), "
    "taken from the in_meta_core boolean in P3_hub_genes.csv."
)

TABLE2_NOTE = (
    "Note. LASSO freq = resampling selection frequency (B = 100); RF Gini and SHAP |abs| "
    "are the mean-decrease-Gini and mean |SHAP| importance. Bootstrap stability (B = 200): "
    "2/35 hubs reached >=0.9 resampling stability (SPRR1A 1.00, ATF3 0.94; per-gene "
    "recovery 14.0%-100.0%); the docking target set recovered a mean of 8.70 (median 9) "
    "of the 17 dock-eligible hubs per resample (P(>=3 of 17) = 1.000). Source: "
    "P3_hub_genes.csv, P3_hub_bootstrap.csv."
)


def build_table1(block: str) -> str:
    doc = peerj_document()
    B.para(doc, TABLE1_CAPTION, bold=True,
           size=12, space_after=8)
    body = block.split("\n", 1)[1] if "\n" in block else ""
    render(doc, body.strip())
    path = os.path.join(OUT, "Table 1.docx")
    doc.save(path)
    return path


def table2_rows() -> list[list[str]]:
    rows = [["Hub", "Methods (n/3)", "In meta core", "LASSO freq", "RF Gini", "SHAP |abs|"]]
    with open(os.path.join(B.TBL, "P3_hub_genes.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append([
                r["symbol"], r["n_methods"],
                "Yes" if str(r["in_meta_core"]).strip().lower() in ("true", "1", "yes") else "No",
                f"{float(r['lasso_freq']):.2f}",
                f"{float(r['rf_gini']):.4f}",
                f"{float(r['shap_meanabs']):.4f}",
            ])
    assert rows[0][2] == "In meta core"
    assert {r[2] for r in rows[1:]} <= {"Yes", "No"}
    assert len(rows) == 36, f"expected 35 hubs, got {len(rows) - 1}"
    return rows


def build_table2() -> str:
    rows = table2_rows()

    doc = peerj_document()
    B.para(doc, TABLE2_CAPTION, bold=True, size=10, space_after=8)
    B.add_table(doc, rows, size=8.5)
    B.para(doc, TABLE2_NOTE, size=8.5, space_before=6)
    path = os.path.join(OUT, "Table 2.docx")
    doc.save(path)
    return path


def build_table3(block: str) -> str:
    doc = peerj_document()
    B.para(doc, "Table 3. Full-library docking result.", bold=True, size=12, space_after=8)
    body = block.split("\n", 1)[1] if "\n" in block else ""
    render(doc, body.strip())
    path = os.path.join(OUT, "Table 3.docx")
    doc.save(path)
    return path


# --------------------------------------------------------------------------- #
# supplemental files
# --------------------------------------------------------------------------- #
def build_si_s1() -> str:
    doc = peerj_document()
    render(doc, open(SI_S1, encoding="utf-8").read())
    path = os.path.join(OUT, "Supplemental Data S1.docx")
    doc.save(path)
    return path


def build_si_tables() -> str:
    # The SI source is shared with the retired PLOS track; rename its internal
    # headings and preamble so the standalone file matches PeerJ's naming.
    md = open(SI_TABLES, encoding="utf-8").read()
    old = ("This Supplementary Information accompanies the PLOS ONE submission. It contains "
           "seven supplementary tables (S1\u2013S7) that are **not** counted toward the PLOS ONE "
           "main display-item total (5 figures + 3 tables).")
    new = ("This file accompanies the PeerJ submission and contains seven supplemental tables "
           "(Tables S1\u2013S7), cited from the main text as Table S1\u2013S7.")
    assert old in md, "SI preamble changed; update build_peerj_pack.build_si_tables"
    md = (md.replace(old, new).replace("## Supplementary Table S", "## Table S")
           .replace("Supplementary Information", "Supplemental material"))
    doc = peerj_document()
    render(doc, md)
    path = os.path.join(OUT, "Supplemental Tables S1-S7.docx")
    doc.save(path)
    return path


def build_si_article() -> str:
    # PeerJ: "Supplemental Articles: Submit as PDF".  No office suite is
    # installed on this machine, so the PDF is typeset directly from the
    # markdown source by build_strobe_pdf.py (deterministic, no MS Word).
    import build_strobe_pdf as strobe

    path = os.path.join(OUT, "Supplemental Article S1.pdf")
    strobe.register_fonts()  # fail fast if no usable Unicode face
    rc = strobe.build(args_src=STROBE, args_out=path)
    assert rc == 0, "STROBE PDF build failed"
    return path


def copy_figures() -> list[str]:
    out = []
    for png in sorted(glob.glob(os.path.join(FIGDIR, "Fig*_*.png"))):
        num = re.search(r"Fig(\d)_", os.path.basename(png)).group(1)
        dst = os.path.join(OUT, f"Figure {num}.png")
        shutil.copyfile(png, dst)
        out.append(dst)
    return out


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    blocks = table_blocks()
    built = [
        build_manuscript(),
        build_table1(blocks["1"]),
        build_table2(),
        build_table3(blocks["3"]),
        build_si_s1(),
        build_si_tables(),
        build_si_article(),
        *copy_figures(),
    ]
    print("built:")
    for p in built:
        print(f"  {os.path.relpath(p, ROOT):60s} {os.path.getsize(p) / 1024:8.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
