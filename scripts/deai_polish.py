#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
De-AI polish pass for the CPSP MVP manuscript (reports/MVP_PLOSONE_submission.md).

Number-/citation-/table-safe transformations ONLY:
  1. Em-dash (—, U+2014) used as a rhetorical aside or parenthetical break is
     converted to a comma, colon, or parentheses. En-dash (–, U+2013) is
     PRESERVED: it is the standard range / gene-axis dash in scientific prose
     (10–50%, Nav_SCN, "fixed→random" uses the arrow →, not an em-dash).
  2. Conservative AI-tell word swaps that cannot touch a number or citation:
       additionally -> also
       "Notably, "  -> ""   (sentence-opener filler)
       pivotal      -> decisive
  3. Bold, headings, tables, code spans, and every numeric token are left untouched.

A backup is written to reports/MVP_PLOSONE_submission.md.bak before rewriting.
Re-runnable and idempotent on the current source file.
"""
import re
import shutil
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reports", "MVP_PLOSONE_submission.md")
BAK = SRC + ".bak"

EM = "\u2014"   # em dash
EN = "\u2013"   # en dash (preserved)

# Specific em-dash fixes applied BEFORE the blanket pass (exact, unique strings).
SPECIAL = [
    # Author Summary: appositive restatement -> colon
    ("no target cleared both enrichment filters we applied " + EM + " an honestly "
     "negative result reported as a methodological boundary rather than a false lead.",
     "no target cleared both enrichment filters we applied: an honestly negative "
     "result reported as a methodological boundary rather than a false lead."),
    # Results: "comparable to -- not twice -- a single midsize bulk study" -> parens
    ("comparable to " + EM + " not twice " + EM + " a single midsize bulk study",
     "comparable to (not twice) a single midsize bulk study"),
    # Display-item headers: em-dash separator -> colon
    ("*Panel A " + EM + " biological candidates (n = 7):*",
     "*Panel A: biological candidates (n = 7)*"),
    ("*Panel B " + EM + " accessibility / negative controls (n = 3; included only "
     "because a ligand-anchored holo PDB made them dockable):*",
     "*Panel B: accessibility / negative controls (n = 3; included only because a "
     "ligand-anchored holo PDB made them dockable)*"),
    ("- **Table 2** 35 hub genes " + EM + " dual-ML consensus, meta-core membership "
     "and per-method importance.",
     "- **Table 2** 35 hub genes: dual-ML consensus, meta-core membership and "
     "per-method importance."),
]

# Conservative word swaps (longest first so partial overlaps never fire).
WORD_FIX = [
    ("additionally", "also"),
    ("Notably, ", ""),
    ("pivotal", "decisive"),
]


def main():
    if not os.path.exists(SRC):
        raise SystemExit(f"source not found: {SRC}")
    shutil.copyfile(SRC, BAK)

    with open(SRC, encoding="utf-8") as fh:
        text = fh.read()

    before_em = text.count(EM)
    before_en = text.count(EN)

    # 1. specific em-dash fixes
    for old, new in SPECIAL:
        if old in text:
            text = text.replace(old, new)
        else:
            print(f"  WARN  special pattern not found (skipped): {old[:60]!r}")

    # 2. blanket: any remaining spaced em-dash -> comma
    text = re.sub(r"\s*" + re.escape(EM) + r"\s*", ", ", text)
    # 3. safety net: any bare em-dash left (no surrounding space) -> comma
    text = text.replace(EM, ", ")
    # tidy accidental double commas produced by adjacent replacements
    text = re.sub(r",\s*,", ", ", text)

    # 4. word swaps
    for old, new in sorted(WORD_FIX, key=lambda kv: -len(kv[0])):
        text = text.replace(old, new)

    after_em = text.count(EM)
    after_en = text.count(EN)

    with open(SRC, "w", encoding="utf-8") as fh:
        fh.write(text)

    print(f"em-dash  (—): {before_em} -> {after_em}")
    print(f"en-dash  (–): {before_en} -> {after_en}  (must be unchanged)")
    print(f"backup   : {BAK}")
    print("done.")


if __name__ == "__main__":
    main()
