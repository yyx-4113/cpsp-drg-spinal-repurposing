"""Build the BMC Medical Genomics submission pack.

Layout follows the BMC Research article template rather than the KJP one:
the author block sits inside the manuscript (review is single-blind), the
Declarations block has the seven required subheadings, figure legends precede
the tables, and the seven supplementary tables ship as "Additional file 1".

Reused from the KJP builder: page/line-number setup and the four display
tables, because the table content is journal-independent.
"""
import os
import re
import shutil

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import build_kjp_pack as K
import build_sr_submission_pack as B

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reports", "MVP_BMC_submission.md")
LEGENDS_SRC = os.path.join(ROOT, "reports", "MVP_PeerJ_submission.md")
OUT = os.path.join(ROOT, "BMC_submission_v0.1")
FIGDIR = os.path.join(ROOT, "PeerJ_submission_v2.0.0")
SUPP_SRC = os.path.join(FIGDIR, "Supplemental Tables S1-S7.docx")


def bmc_document():
    doc = B.new_document()
    normal = doc.styles["Normal"]
    normal.font.name = B.BODY_FONT
    normal.font.size = Pt(12)
    pf = normal.paragraph_format
    pf.line_spacing = 2.0
    pf.space_after = Pt(0)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.54)   # one inch, both sides
        s.top_margin = s.bottom_margin = Cm(2.54)
        ln = OxmlElement("w:lnNumType")             # reviewers cite line numbers
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        s._sectPr.append(ln)
        footer = s.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = footer.add_run()
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        run._r.addnext(fld)
    cp = doc.core_properties
    cp.author = "Yongxin Yang"          # BMC reviews single-blind
    cp.title = B.MS_TITLE
    return doc


def rich_para(doc, text, **kw):
    """Paragraph where a leading ``**label.**`` is set in bold."""
    m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", text.strip(), re.S)
    if not m:
        return B.para(doc, text.replace("**", ""), **kw)
    p = B.para(doc, "", **kw)
    r1 = p.add_run(m.group(1) + " ")
    r1.bold = True
    p.add_run(m.group(2).strip())
    return p


def build_front_matter(doc, md: str):
    lines = [l.strip() for l in md.split("\n") if l.strip()]
    title = lines[0][2:].strip()
    author = lines[1]
    affil = lines[2]
    corr = lines[3]

    B.para(doc, title, bold=True, size=14, space_after=12,
           align=WD_ALIGN_PARAGRAPH.LEFT)

    p = doc.add_paragraph()
    name, _, sup = author.partition("^")
    p.add_run(name).bold = True
    r = p.add_run(sup.replace("^", ""))
    r.font.superscript = True
    p.paragraph_format.space_after = Pt(6)

    p = doc.add_paragraph()
    body = affil.split("^1^", 1)[1].strip() if "^1^" in affil else affil
    r = p.add_run("1")
    r.font.superscript = True
    p.add_run(" " + body)
    p.paragraph_format.space_after = Pt(12)

    rich_para(doc, corr, space_after=12)


def build_manuscript(path: str) -> str:
    md = open(SRC, encoding="utf-8").read()
    doc = bmc_document()
    build_front_matter(doc, md)

    body = md.split("\n\n## Abstract", 1)[1]
    K.heading(doc, "Abstract", page_break=False)
    K.render_body(doc, body.split("## Background", 1)[0], first_section_new_page=True)

    markers = ["## Background", "## Methods", "## Results", "## Discussion",
               "## Conclusions", "## Declarations", "## Additional files",
               "## References"]
    for i, m in enumerate(markers):
        nxt = markers[i + 1] if i + 1 < len(markers) else None
        block = md.split(m, 1)[1]
        block = block.split(nxt, 1)[0] if nxt else block
        K.heading(doc, m[3:], page_break=True)
        K.render_body(doc, block.strip(), first_section_new_page=True)

    # ---- figure legends, then the four tables -----------------------------
    legends = open(LEGENDS_SRC, encoding="utf-8").read().split("## Figure legends", 1)[1]
    K.heading(doc, "Figure legends", page_break=True)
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

    K.render_tables(doc)

    # ---- Declarations and Additional files should not each start a sheet --
    for p in doc.paragraphs:
        if p.text.strip() in ("Ethics approval and consent to participate",
                              "Consent for publication",
                              "Availability of data and materials",
                              "Competing interests", "Funding",
                              "Authors' contributions", "Acknowledgements"):
            p.paragraph_format.page_break_before = False

    doc.save(path)
    return path


def build_additional_file(path: str) -> str:
    """Seven supplementary tables, relabelled for BMC."""
    shutil.copyfile(SUPP_SRC, path)
    d = docx.Document(path)
    for p in d.paragraphs:
        t = p.text.strip()
        if t.startswith("This file accompanies the PeerJ submission"):
            for r in p.runs:
                r.text = ""
            p.runs[0].text = (
                "Additional file 1. This file accompanies the submission to BMC "
                "Medical Genomics and contains the seven supplementary tables "
                "cited from the main text as Tables S1-S7.")
            break
    for p in d.paragraphs:
        if p.text.strip().lower().startswith("author."):
            for r in p.runs:
                r.text = ""
            p.runs[0].text = "Author. Yongxin Yang"
            break
    d.save(path)
    return path


def copy_figures() -> list[str]:
    """Same 350-dpi LZW TIFFs the KJP pack ships, rebuilt from the PNG masters."""
    from PIL import Image

    made = []
    for i in range(1, 6):
        src = os.path.join(FIGDIR, f"Figure {i}.png")
        dst = os.path.join(OUT, f"Fig. {i}.tif")
        assert os.path.exists(src), src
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
    build_manuscript(os.path.join(OUT, "Manuscript.docx"))
    build_additional_file(os.path.join(OUT, "Additional file 1.docx"))
    copy_figures()
    print(f"pack: {OUT}")
    for f in sorted(os.listdir(OUT)):
        print(f"  {f:<28} {os.path.getsize(os.path.join(OUT, f)) / 1024:8.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
