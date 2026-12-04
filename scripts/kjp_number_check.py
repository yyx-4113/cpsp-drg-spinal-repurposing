# -*- coding: utf-8 -*-
"""Re-derive the manuscript's headline numbers from the result files.

The pre-submission gates check internal consistency (does the .md agree with the
.docx, does every reference get cited).  They cannot catch a number that is
self-consistent but wrong, which is how `10⁻¹³` became `10⁻¹⁵` when the
citation converter rewrote an exponent, and how a stale LPL effect survived
several venue conversions.

This script does the opposite: for a short list of claims that a reviewer is
most likely to check, it reads the value out of the artifact and requires the
manuscript to contain that value.  Expectations are derived, never hard-coded.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS = os.path.join(ROOT, "reports", "MVP_KJP_submission.md")
T = os.path.join(ROOT, "results", "tables")

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")


def read_symbol(path: str, symbol: str) -> dict | None:
    with open(path, newline="", encoding="utf-8") as fh:
        r = csv.DictReader(fh)
        key = "symbol" if "symbol" in (r.fieldnames or []) else r.fieldnames[0]
        for row in r:
            if row.get(key) == symbol:
                return row
    return None


def sci(x: float, digits: int = 2) -> str:
    """2.32e-10 -> '2.32e-10' so it can be matched literally in the text."""
    return f"{x:.{digits}e}"


NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?")


def manuscript_numbers(text: str) -> list[float]:
    """All numbers in the manuscript, in a form comparable to the artifacts.

    Handles the three spellings the paper mixes: 1.38×10⁻¹³, 2.32e-10 and
    16,552, plus the Unicode minus sign.
    """
    t = text.translate(SUP).replace("−", "-").replace("\u2212", "-")
    t = re.sub(r"([\d.]+)\s*×\s*10\s*-?\s*(\d+)", r"\1e-\2", t)
    out = []
    for m in NUM.finditer(t):
        try:
            out.append(float(m.group(0).replace(",", "")))
        except ValueError:
            pass
    return out


def matches(value: float, pool: list[float], rel: float = 0.02) -> bool:
    """Counts must be exact; effects and p-values allow rounding.

    A 2% window around a four-digit count would accept the neighbouring count
    (4,242 passes when the paper says 4,234), so integers of 100 or more are
    matched exactly.
    """
    if value == 0:
        return any(abs(x) < 1e-12 for x in pool)
    if abs(value) >= 100 and abs(value - round(value)) < 1e-9:
        return any(x == value for x in pool)
    return any(abs(x - value) <= rel * abs(value) for x in pool)


def main() -> int:
    # A second path can be passed to re-derive the same numbers from another
    # edition of the manuscript (the BMC conversion), so the check proves the
    # conversion preserved every value rather than just re-reading its own copy.
    src = sys.argv[1] if len(sys.argv) > 1 else MS
    md = open(src, encoding="utf-8").read()
    pool = manuscript_numbers(md)
    checks: list[tuple[str, bool, str]] = []

    def need(label: str, value: float, shown: str) -> None:
        checks.append((label, matches(value, pool), shown))

    # ---- meta-analysis totals ---------------------------------------------
    rows = sum(1 for _ in open(os.path.join(T, "META_DRG_axis_stouffer.csv"),
                               encoding="utf-8")) - 1
    core = sum(1 for _ in open(os.path.join(T, "META_DRG_axis_CORE_signature.csv"),
                               encoding="utf-8")) - 1
    need("genes tested", rows, f"{rows:,}")
    need("core signature size", core, f"{core:,}")

    # ---- single-gene values ------------------------------------------------
    primary = os.path.join(T, "META_DRG_axis_stouffer.csv")
    ni = os.path.join(T, "_R4_nerveinjury_only_meta.csv")

    r = read_symbol(primary, "ATF3")
    need("ATF3 meta_Z", float(r["meta_Z"]), f"{float(r['meta_Z']):.2f}")
    need("ATF3 FDR", float(r["meta_FDR"]), f"{float(r['meta_FDR']):.1e}")

    r = read_symbol(primary, "REG3B")
    need("REG3B FDR", float(r["meta_FDR"]), f"{float(r['meta_FDR']):.2e}")
    need("REG3B consistency", float(r["consistency"]), f"{float(r['consistency']):.2f}")
    rni = read_symbol(ni, "REG3B")
    need("REG3B nerve-injury-only FDR", float(rni["FDR_NI"]), f"{float(rni['FDR_NI']):.2e}")

    r = read_symbol(primary, "CACNA2D1")
    need("CACNA2D1 meta_Z", float(r["meta_Z"]), f"{float(r['meta_Z']):.2f}")
    need("CACNA2D1 FDR", float(r["meta_FDR"]), f"{float(r['meta_FDR']):.2e}")

    r = read_symbol(primary, "LPL")
    need("LPL meta_Z", float(r["meta_Z"]), f"{float(r['meta_Z']):.2f}")
    need("LPL p", float(r["meta_p"]), f"{float(r['meta_p']):.3f}")
    need("LPL FDR", float(r["meta_FDR"]), f"{float(r['meta_FDR']):.3f}")

    # ---- bulk-only sensitivity --------------------------------------------
    j = json.load(open(os.path.join(T, "META_bulkonly_sensitivity_summary.json"),
                       encoding="utf-8"))
    need("bulk-only core", j["bulk_only_core_size"], f"{j['bulk_only_core_size']:,}")
    need("bulk-only overlap", j["overlap"], f"{j['overlap']:,}")
    need("bulk-only overlap %", j["overlap_pct_primary"], f"{j['overlap_pct_primary']:.1f}")

    # ---- report ------------------------------------------------------------
    bad = [c for c in checks if not c[1]]
    for label, ok, shown in checks:
        print(f"{'PASS' if ok else 'FAIL':<4} {label:<34} {shown}")
    print(f"\n{len(checks)} derived numbers: PASS={len(checks)-len(bad)} FAIL={len(bad)}")
    if bad:
        print("\nThese values are in the result files but not in the manuscript.")
        print("Either the manuscript is stale or the number was mis-transcribed.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
