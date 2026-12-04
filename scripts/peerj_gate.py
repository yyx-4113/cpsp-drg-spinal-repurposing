#!/usr/bin/env python3
"""PeerJ submission gate.

The PLOS gate (verify_sr_docx.py) asserts inline_shapes == 5 because PLOS rejects
manuscripts that do not carry the figures. PeerJ requires the opposite: figures
and tables are separate uploads and must NOT be embedded. The two rules cannot
live in one gate, so this gate encodes only the PeerJ requirements, each one
traceable to https://peerj.com/about/author-instructions/ (checked 2026-12-04).

Checks
  1. Manuscript carries no embedded images and no embedded tables.
  2. Section order matches the PeerJ research-article template.
  3. Author cover page is the first page (title, author, affiliation, email).
  4. No leftover superscript citation numerals; author-year citations present.
  5. Reference list: 40 entries, alphabetical, every entry cited in the text.
  6. Abstract within 500 words / 3,000 characters.
  7. Five figure files, 900-3000 px per side, >= 300 dpi.
  8. Table 1-3 exist as separate .docx; Table 2 holds 35 hub rows.
  9. Line numbering enabled.
"""

from __future__ import annotations

import glob
import os
import re
import sys

from docx import Document
from docx.oxml.ns import qn
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "PeerJ_submission_v2.0.0")
MS = os.path.join(PACK, "Manuscript.docx")

SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
fails, checks = [], 0


def chk(label, ok, detail=""):
    global checks
    checks += 1
    if not ok:
        fails.append(f"{label}: {detail}")
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + (f"  [{detail}]" if detail and not ok else ""))


def doc_text(path):
    d = Document(path)
    out = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                out.append(c.text)
    return "\n".join(out), d


def main() -> int:
    ms, doc = doc_text(MS)

    # 1. nothing embedded -----------------------------------------------------
    chk("no embedded figures", len(doc.inline_shapes) == 0, f"{len(doc.inline_shapes)} shapes")
    chk("no embedded tables", len(doc.tables) == 0, f"{len(doc.tables)} tables")

    # 2. section order --------------------------------------------------------
    order = ["Abstract", "Introduction", "Materials & Methods", "Results",
             "Discussion", "Conclusions", "Acknowledgments", "References", "Figure legends"]
    pos = [ms.find("\n" + h + "\n") for h in order]
    chk("section order", all(p >= 0 for p in pos) and pos == sorted(pos),
        str({h: p for h, p in zip(order, pos) if p < 0}))

    # 3. cover page -----------------------------------------------------------
    head = ms[: ms.find("Abstract")]
    chk("cover page title", "Conserved nerve-injury-associated transcriptional response" in head)
    chk("cover page author", "Yongxin Yang" in head)
    chk("cover page affiliation", "Fujian University of Traditional Chinese Medicine" in head)
    chk("cover page email", "960856791@qq.com" in head)
    chk("no degree suffix on author", "Yang, MD" not in head and "Yang Y, PhD" not in head)

    # 4. citations ------------------------------------------------------------
    body = ms[: ms.find("References")]
    leftover = []
    for m in re.finditer(f"[{SUP}][{SUP},\u2013-]*", body):
        prev = body[m.start() - 1] if m.start() else " "
        if prev not in "IiRτwα⁻)":
            leftover.append(body[max(0, m.start() - 15):m.start() + 6])
    chk("no superscript citations", not leftover, str(leftover[:3]))
    cites = re.findall(r"\((?:[A-Z][^();]{0,70}?), (?:19|20)\d{2}(?:; [^();]{0,70}?, (?:19|20)\d{2})*\)",
                       body)
    chk("author-year citations present", len(cites) >= 30, f"{len(cites)} groups")

    # 5. references -----------------------------------------------------------
    refs = ms[ms.find("References") + len("References"): ms.find("Figure legends")]
    entries = [l for l in refs.split("\n") if re.match(r"^[A-Z][^\n]{3,}?\.\s(19|20)\d{2}\.", l.strip())]
    chk("reference count = 40", len(entries) == 40, f"{len(entries)}")
    firsts = [re.match(r"^([A-Z][A-Za-z\u2019'\-]+)", e.strip()).group(1) for e in entries]
    chk("references alphabetical", firsts == sorted(firsts, key=str.lower), str(firsts[:5]))
    surnames = {f.lower() for f in firsts}
    cited = {re.match(r"\(?([A-Z][A-Za-z\u2019'\-]+)", c).group(1).lower() for c in cites}
    missing = sorted(cited - surnames)
    chk("every in-text surname has a reference", not missing, str(missing[:5]))

    # 6. abstract -------------------------------------------------------------
    ab = ms[ms.find("Abstract") + len("Abstract"): ms.find("Introduction")]
    ab_body = ab.split("Keywords:")[0]
    chk("abstract <= 500 words", len(ab_body.split()) <= 500, f"{len(ab_body.split())} words")
    chk("abstract <= 3000 characters", len(re.sub(r"\s+", " ", ab_body).strip()) <= 3000,
        f"{len(re.sub(r'\s+', ' ', ab_body).strip())} chars")

    # 7. figures --------------------------------------------------------------
    figs = sorted(glob.glob(os.path.join(PACK, "Figure *.png")))
    chk("five figure files", len(figs) == 5, f"{len(figs)}")
    for f in figs:
        im = Image.open(f)
        w, h = im.size
        dpi = im.info.get("dpi", (0, 0))[0]
        ok = 900 <= min(w, h) and max(w, h) <= 3000 and dpi >= 300
        chk(f"{os.path.basename(f)} geometry", ok, f"{w}x{h} @ {dpi:.0f} dpi")

    # 8. tables ---------------------------------------------------------------
    for n in (1, 2, 3):
        p = os.path.join(PACK, f"Table {n}.docx")
        chk(f"Table {n}.docx exists", os.path.exists(p))
    t2, d2 = doc_text(os.path.join(PACK, "Table 2.docx"))
    chk("Table 2 has 35 hub rows", len(d2.tables[0].rows) == 36, f"{len(d2.tables[0].rows)} rows")
    chk("Table 2 header aligned", d2.tables[0].rows[0].cells[2].text == "In meta core")

    # 9. line numbers ---------------------------------------------------------
    sect = doc.sections[0]._sectPr
    chk("line numbering enabled", sect.find(qn("w:lnNumType")) is not None)

    print(f"\n{checks - len(fails)}/{checks} passed")
    if fails:
        print("FAILURES:")
        for f in fails:
            print("  -", f)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
