# -*- coding: utf-8 -*-
"""Fallback formats for the PeerJ uploader.

Why this exists
---------------
The submission system answered two separate DOCX uploads (Manuscript.docx and
Supplemental Data S1.docx) with the same message: "the format or name of the
file appears to differ from what was expected ... give it the correct
extension '.eps'".  EPS is only ever an acceptable extension for FIGURES
(Author Instructions: vector figures = PDF/EPS; raster = PNG/JPEG; manuscript
= DOCX/DOC/TeX/ODT/RTF).  So the message means the file landed in a figure
slot, not that the DOCX is malformed.

These outputs let the upload proceed without another round trip if the slot
really does demand EPS/PDF:

  _fallback/Supplemental Data S1.pdf
                           PeerJ accepts "Supplemental Tables: PDF, DOCX or
                           XLSX" and "Supplemental Articles: PDF", so a PDF of
                           the data supplement is always admissible
  _fallback/Figure N.eps   only with --eps.  Measured at 23-28 MB each
                           (128 MB for all five) because PIL writes EPS
                           uncompressed and no Ghostscript is installed to
                           re-compress.  That size alone shows EPS is the wrong
                           route for raster figures: PeerJ's own guidance is
                           "Raster/bitmap images: PNG (preferred)".  The PNGs
                           are 350 dpi, inside the 900-3000 px window, so they
                           are already compliant - keep them.

Deliberately NOT produced: PDF for Table 1-3.  PeerJ lists table formats as
.DOCX (preferred) / .DOC / .ODT / .TEX - PDF is not among them, so a PDF table
would be rejected on format grounds.

Usage:
    python scripts/build_peerj_fallback_formats.py
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "PeerJ_submission_v2.0.0")
OUTDIR = os.path.join(PACK, "_fallback")
SI_S1 = os.path.join(ROOT, "reports", "MVP_PeerJ_supplemental_S1.md")

DPI = 350


def png_to_eps(src: str, dst: str) -> tuple[int, int]:
    """Flatten to RGB on white (EPS has no alpha) and write a 350 dpi EPS."""
    from PIL import Image

    im = Image.open(src)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if has_alpha:
        im = im.convert("RGBA")
        flat = Image.new("RGB", im.size, (255, 255, 255))
        flat.paste(im, mask=im.split()[-1])
        im = flat
    else:
        im = im.convert("RGB")
    im.save(dst, "EPS", dpi=(DPI, DPI))
    return im.size


def md_to_pdf(src: str, dst: str, footer: str, subject: str) -> None:
    """Typeset a markdown source with the same renderer used for Article S1."""
    import build_strobe_pdf as strobe
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate

    font, bold, italic = strobe.register_fonts()
    st = strobe.build_styles(font, bold, italic)
    flow = strobe.md_to_flowables(open(src, encoding="utf-8").read(), st)

    def draw(canvas, doc):
        canvas.saveState()
        canvas.setFont(font, 7.5)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(0.75 * inch, 0.5 * inch, footer)
        canvas.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, f"page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        dst, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.7 * inch, bottomMargin=0.75 * inch,
        title=subject, author="Yongxin Yang", subject=subject,
    )
    doc.build(flow, onFirstPage=draw, onLaterPages=draw)


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--eps", action="store_true",
                    help="also emit EPS figures (large: 23-28 MB each)")
    args = ap.parse_args()

    os.makedirs(OUTDIR, exist_ok=True)

    dst = os.path.join(OUTDIR, "Supplemental Data S1.pdf")
    md_to_pdf(SI_S1, dst, "Supplemental Data S1 — per-target re-docking validation",
              "Supplemental Data S1")
    print(f"PDF  {os.path.basename(dst):<26} {os.path.getsize(dst)/1024:.0f} KB")

    if not args.eps:
        return 0

    figures = sorted(f for f in os.listdir(PACK) if f.startswith("Figure ") and f.endswith(".png"))
    if len(figures) != 5:
        print(f"expected 5 figure PNGs, found {len(figures)}: {figures}")
        return 1
    total = 0
    for f in figures:
        src = os.path.join(PACK, f)
        dst = os.path.join(OUTDIR, os.path.splitext(f)[0] + ".eps")
        w, h = png_to_eps(src, dst)
        size = os.path.getsize(dst)
        total += size
        print(f"EPS  {os.path.basename(dst):<26} {w}x{h} px @{DPI}dpi  {size/1024/1024:.1f} MB")
    print(f"total EPS {total/1024/1024:.0f} MB - decide before uploading")
    return 0


if __name__ == "__main__":
    sys.exit(main())
