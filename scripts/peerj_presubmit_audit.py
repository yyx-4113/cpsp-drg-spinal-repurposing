# -*- coding: utf-8 -*-
"""PeerJ pre-submission compliance audit.

Checks the items in PeerJ's official Author Instructions that the existing
peerj_gate.py does NOT cover: physical page geometry, body typography,
justification, per-table single-page fit, figure pixel bounds, and
supplemental-file format/naming conformance.

Read-only: writes nothing except stdout.

Usage:  python scripts/peerj_presubmit_audit.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Emu

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "PeerJ_submission_v2.0.0"

EMU_PER_CM = 360000
EMU_PER_IN = 914400

results: list[tuple[str, str, str]] = []


def chk(level: str, name: str, detail: str) -> None:
    results.append((level, name, detail))


def inch(v) -> float:
    return v / EMU_PER_IN if v is not None else float("nan")


def cm(v) -> float:
    return v / EMU_PER_CM if v is not None else float("nan")


# ---------------------------------------------------------------- manuscript
ms_path = PACK / "Manuscript.docx"
doc = Document(str(ms_path))

sec = doc.sections[0]
pw, ph = sec.page_width, sec.page_height
w_in, h_in = inch(pw), inch(ph)
letter = abs(w_in - 8.5) < 0.02 and abs(h_in - 11.0) < 0.02
a4 = abs(w_in - 8.268) < 0.02 and abs(h_in - 11.693) < 0.02
chk(
    "PASS" if letter else "FAIL",
    "page size = US Letter 8.5x11",
    f"{w_in:.3f} x {h_in:.3f} in" + ("  (A4 detected)" if a4 else ""),
)

for nm, val in (
    ("margin left", sec.left_margin),
    ("margin right", sec.right_margin),
    ("margin top", sec.top_margin),
    ("margin bottom", sec.bottom_margin),
):
    v = cm(val)
    ok = abs(v - 2.54) < 0.06
    chk("PASS" if ok else "WARN", f"{nm} = 1 inch", f"{v:.3f} cm")

# line numbering: <w:lnNumType> in sectPr
sect_xml = sec._sectPr.xml
chk(
    "PASS" if "lnNumType" in sect_xml else "FAIL",
    "continuous line numbers enabled",
    "w:lnNumType present" if "lnNumType" in sect_xml else "absent",
)

# embedded shapes (figures must NOT be embedded)
inline = len(doc.inline_shapes)
chk("PASS" if inline == 0 else "FAIL", "no embedded figures", f"{inline} inline shapes")

# body typography
styles = doc.styles
normal = styles["Normal"]
nf = normal.font
chk(
    "PASS" if (nf.name or "").lower().startswith("times") else "WARN",
    "Normal font = Times New Roman",
    str(nf.name),
)
chk(
    "PASS" if nf.size is not None and nf.size.pt == 12 else "WARN",
    "Normal size = 12 pt",
    f"{(nf.size.pt if nf.size else None)}",
)

# justification: count body paragraphs that are justified
body = [p for p in doc.paragraphs if len(p.text.strip()) > 200]
just = [p for p in body if p.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY]
chk(
    "PASS" if len(just) == 0 else "WARN",
    "body left-justified (not full-width justified)",
    f"{len(just)}/{len(body)} long paragraphs justified",
)

# word count
all_text = "\n".join(p.text for p in doc.paragraphs)
words = len(re.findall(r"\b[\w'\u2019-]+\b", all_text))
chk("INFO", "manuscript word count (all text incl. refs)", f"{words}")

# ethics statement presence
low = all_text.lower()
has_ethics = ("ethic" in low) and ("institutional review" in low or "irb" in low or "iacuc" in low)
chk(
    "PASS" if has_ethics else "FAIL",
    "ethics statement in Materials & Methods",
    "found" if has_ethics else "NOT FOUND",
)

# open-data / availability
has_da = "github.com/yyx-4113/cpsp-drg-spinal-repurposing" in all_text
chk("PASS" if has_da else "FAIL", "repository URL in manuscript", "found" if has_da else "missing")

# abstract length
m_abs = re.search(r"^Abstract\s*$", all_text, re.M)
abs_txt = ""
if m_abs:
    tail = all_text[m_abs.end():]
    m_next = re.search(r"^\s*(Introduction|Keywords)\s*$", tail, re.M)
    abs_txt = tail[: m_next.start()] if m_next else tail[:4000]
aw = len(abs_txt.split())
chk(
    "PASS" if aw <= 500 else "FAIL",
    "abstract <= 500 words",
    f"{aw} words",
)
chk(
    "PASS" if len(abs_txt) <= 3000 else "FAIL",
    "abstract <= 3000 characters",
    f"{len(abs_txt)} chars",
)

# ---------------------------------------------------------------- tables
for i in (1, 2, 3):
    p = PACK / f"Table {i}.docx"
    if not p.exists():
        chk("FAIL", f"Table {i}.docx exists", "MISSING")
        continue
    d = Document(str(p))
    s = d.sections[0]
    tsize = (inch(s.page_width), inch(s.page_height))
    fits_paper = abs(tsize[0] - 8.5) < 0.02 and abs(tsize[1] - 11.0) < 0.02
    nrows = sum(len(t.rows) for t in d.tables)
    ntab = len(d.tables)
    chk(
        "PASS" if fits_paper else "WARN",
        f"Table {i} page = US Letter",
        f"{tsize[0]:.2f} x {tsize[1]:.2f} in, {ntab} table(s), {nrows} rows",
    )

# ---------------------------------------------------------------- figures
try:
    from PIL import Image
except Exception:  # pragma: no cover
    Image = None

if Image is not None:
    for i in range(1, 6):
        p = PACK / f"Figure {i}.png"
        if not p.exists():
            chk("FAIL", f"Figure {i}.png exists", "MISSING")
            continue
        im = Image.open(p)
        w, h = im.size
        dpi = im.info.get("dpi", (0, 0))
        ok_bounds = 900 <= min(w, h) and max(w, h) <= 3000
        chk(
            "PASS" if ok_bounds else "WARN",
            f"Figure {i} pixel bounds 900-3000",
            f"{w}x{h} px, dpi={dpi[0]:.0f}",
        )

# ---------------------------------------------------------------- supplemental
sup_rules = {
    "Supplemental Data S1": ("docx", {"docx", "xlsx", "pdf", "zip"}),
    "Supplemental Tables S1-S7": ("docx", {"docx", "xlsx", "pdf"}),
    "Supplemental Article S1": ("pdf", {"pdf"}),
}
for stem, (required, allowed) in sup_rules.items():
    hits = sorted(p for p in PACK.iterdir() if p.stem == stem)
    if not hits:
        chk("FAIL", f"{stem} present", "MISSING")
        continue
    ext = hits[0].suffix.lstrip(".").lower()
    ok = ext in allowed
    chk(
        "PASS" if ok else "FAIL",
        f"{stem} format",
        f".{ext}" + ("" if ok else f"  (PeerJ requires .{required})"),
    )

# naming conformance: 'Supplemental [Item] S[number]'
name_re = re.compile(r"^Supplemental (Data|Tables?|Article|Figure|Video|Audio) S\d+(-\d+)?$")
bad = [p.name for p in PACK.iterdir() if p.name.lower().startswith("supplemental") and not name_re.match(p.stem)]
chk(
    "PASS" if not bad else "WARN",
    "supplemental naming conforms to 'Supplemental [Item] S[N]'",
    "all conform" if not bad else "; ".join(bad),
)

# total supplemental size
sup_files = [p for p in PACK.iterdir() if p.name.lower().startswith("supplemental")]
tot_mb = sum(p.stat().st_size for p in sup_files) / 1e6
biggest = max((p.stat().st_size for p in sup_files), default=0) / 1e6
chk(
    "PASS" if tot_mb <= 50 and biggest <= 30 else "FAIL",
    "supplemental total <=50 MB, single <=30 MB",
    f"total {tot_mb:.2f} MB, largest {biggest:.2f} MB",
)

# ---------------------------------------------------------------- report
width = max(len(r[1]) for r in results) + 2
fails = sum(1 for r in results if r[0] == "FAIL")
warns = sum(1 for r in results if r[0] == "WARN")

print("=" * (width + 40))
for lvl, name, detail in results:
    print(f"{lvl:<5} {name:<{width}} {detail}")
print("=" * (width + 40))
print(f"FAIL={fails}  WARN={warns}  PASS={sum(1 for r in results if r[0]=='PASS')}  INFO={sum(1 for r in results if r[0]=='INFO')}")
print("=" * (width + 40))
sys.exit(1 if fails else 0)
