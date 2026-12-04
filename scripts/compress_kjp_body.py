# -*- coding: utf-8 -*-
"""Splice the compressed body into the KJP manuscript and audit it.

Compression is the one editorial step that can silently destroy evidence, so it
is done as a checked transformation rather than by hand-editing the output:

  1. the four body sections are replaced by the text in
     reports/MVP_KJP_body_compressed.md;
  2. every numeric token in the replaced sections is looked up in the new text,
     and any token that disappeared is listed.  A knowingly superseded number
     must be declared in EXPECTED_DROPS with its reason, otherwise the script
     exits non-zero.

The word count is recomputed with the same rule kjp_gate.py uses, so the two
cannot disagree about whether the 8,000-word limit is met.
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS = os.path.join(ROOT, "reports", "MVP_KJP_submission.md")
SRC = os.path.join(ROOT, "reports", "MVP_KJP_body_compressed.md")

SECTIONS = ["Introduction", "Materials and Methods", "Results", "Discussion"]

# Numbers removed on purpose.  Each is either superseded within the manuscript
# itself or an artefact of an earlier merge, never a reported result.
EXPECTED_DROPS = {
    "14,445": "superseded exploratory gene universe in _R4_translation_noncircular.csv",
    "3,564": "superseded exploratory core size from the same earlier merge",
    "1,981": "superseded all-four-present intersection count",
    "1385": "corrected: 'recovering 1,385 of the 1,853' contradicted 2,750 - 1,737 = 1,013; "
            "replaced by the self-consistent 717 of 1,013",
    "1853": "same correction as 1,385",
    "2008": "author-year residue 'Flatters et al., 2008' removed; the citation is now [10]",
    "2016": "author-year residue 'Yin et al., 2016' removed; the citation is now [13]",
    "05": "file-stratum label NI_FDR05_AND_NIcons>=0.8, dropped with the internal provenance sentence",
    "19": "spelled out as 'Nineteen' in the compressed sentence",
    "1.01.0": "tokenisation artefact of the retained interval '[1.0, 1.0]'",
}


def words(s: str) -> int:
    return len(re.findall(r"\b[\w'’\-]+\b", s))


def split_sections(md: str) -> dict[str, str]:
    """Return {heading: body} for the four body sections, in document order.

    Stops are taken from every level-2 heading, not only the four we keep:
    otherwise the last section (Discussion) would run to end of file and pull
    the reference list into the comparison.
    """
    heads = [(m.start(), m.end(), m.group(1)) for m in
             re.finditer(r"^## (.+?)\s*$", md, re.M)]
    out: dict[str, str] = {}
    for i, (start, end, name) in enumerate(heads):
        if name not in SECTIONS:
            continue
        stop = heads[i + 1][0] if i + 1 < len(heads) else len(md)
        out[name] = md[end:stop]
    return out


def numbers(text: str) -> set[str]:
    """Numeric tokens, normalised so that 17.52 matches 17.52 and 2,750 2750."""
    text = text.replace("\u00a0", " ")
    toks = set()
    for m in re.finditer(r"\d[\d,\.]*\d|\d", text):
        t = m.group(0).rstrip(".,")
        toks.add(t.replace(",", ""))
    return toks


def main() -> int:
    ms = open(MS, encoding="utf-8").read()
    src = open(SRC, encoding="utf-8").read()

    if "## Introduction" not in src:
        print("compressed source has no Introduction - abort")
        return 1

    old = split_sections(ms)
    new = split_sections(src)
    missing = [s for s in SECTIONS if s not in new]
    if missing:
        print(f"compressed source lacks {missing} - abort")
        return 1

    old_body = " ".join(old[s] for s in SECTIONS)
    new_body = " ".join(new[s] for s in SECTIONS)
    print(f"words before: {words(old_body):>6}")
    print(f"words after : {words(new_body):>6}  ({words(new_body) - 8000:+d} vs the 8,000 limit)")

    # Numbers that moved out of the running text into a display table are still
    # present in the submission, so the lookup corpus spans the body plus every
    # table sheet.
    extra = ""
    for name in ("MVP_KJP_table4.md",):
        p = os.path.join(ROOT, "reports", name)
        if os.path.exists(p):
            extra += " " + open(p, encoding="utf-8").read()
    corpus = new_body + extra

    # ---- number audit ------------------------------------------------------
    lost = sorted(numbers(old_body) - numbers(corpus))
    real_lost = [t for t in lost if t not in {k.replace(",", "") for k in EXPECTED_DROPS}]
    # single digits are too noisy to audit (list markers, "n = 6", footnote 1)
    real_lost = [t for t in real_lost if len(t) >= 2]
    print(f"\nnumeric tokens in old body: {len(numbers(old_body))}")
    print(f"tokens absent from new body: {len(lost)} (of which >=2 chars: {len(real_lost)})")
    if lost:
        small = [t for t in lost if len(t) < 2]
        if small:
            print(f"  single-digit tokens (not audited): {small}")
    if real_lost:
        print("  UNEXPLAINED DROPS:")
        for t in real_lost:
            print(f"    {t}")
    declared = [t for t in lost if t in {k.replace(',', '') for k in EXPECTED_DROPS}]
    if declared:
        print("  declared drops:")
        for t in declared:
            key = next(k for k in EXPECTED_DROPS if k.replace(",", "") == t)
            print(f"    {key}: {EXPECTED_DROPS[key]}")

    # ---- splice ------------------------------------------------------------
    out = ms
    for s in SECTIONS:
        pat = re.compile(r"(^## " + re.escape(s) + r"\s*$)(.*?)(?=^## )", re.M | re.S)
        body = new[s].rstrip() + "\n\n"
        # keep the section heading itself, replace what follows it
        out, n = pat.subn(lambda m: m.group(1) + "\n" + body, out, count=1)
        if n != 1:
            print(f"could not splice {s} - abort")
            return 1
    open(MS, "w", encoding="utf-8").write(out)
    print(f"\nwrote {MS}")

    return 1 if real_lost else 0


if __name__ == "__main__":
    sys.exit(main())
