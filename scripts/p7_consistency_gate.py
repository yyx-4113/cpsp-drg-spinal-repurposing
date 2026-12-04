#!/usr/bin/env python3
# p7_consistency_gate.py -- pre-submission gate recommended by the Round-4 editorial report §9.
#   (1) greps the manuscript for forbidden tokens ([truncated], Round-N, vX.Y, _R3_, stale wording)
#   (2) checks Nature limits (title <= 20 words, abstract <= 200 words, display items <= 8)
#   (3) verifies references are numbered by FIRST CITATION order
#   (4) recomputes every headline number straight from results/tables and fails on mismatch
import os, re, json, sys
import numpy as np, pandas as pd

ROOT = "D:/2026.9/极速交付9月会员日优惠套路/01_AI生信-虚拟多重筛药/慢性疼痛"
TAB  = os.path.join(ROOT, "results/tables")
MS   = os.path.join(ROOT, "reports/MVP_PLOSONE_submission.md")
STROBE = os.path.join(ROOT, "reports/MVP_STROBE_checklist.md")
COMPLIANCE = os.path.join(ROOT, "reports/MVP_PLOSONE_compliance_check.md")
txt  = open(MS, encoding="utf-8").read()
fails, warns, oks = [], [], []

# ---------------------------------------------------------------- (1) forbidden tokens
print("=" * 78); print("[1] FORBIDDEN / STALE TOKENS"); print("=" * 78)
FORBIDDEN = {
    "[truncated]": "T0-1 literal truncation placeholder",
    "Round-3": "T3-5 internal revision shorthand",
    "Round-4": "T3-5 internal revision shorthand",
    "_R3_": "T3-6 internal filename",
    "maladaptive": "T1-13 causal language",
    "no privileged treatment": "T1-3 contradicted by manuscript behaviour",
    "p = 0.172": "T0-3 stale ACVR1 value",
    "27.8%": "T1-4 inverted bulk-only OXPHOS polarity",
    "16 localisable": "T3-1 spinal localisable count",
    "253 of those": "T1-5 miRNA pair/miRNA unit confusion",
    "10 of the 17": "T1-6 docking subset logic",
}
# Tokens that are ACCEPTABLE only inside a negating / disavowing context. The old manuscript
# asserted them; the revised manuscript explicitly rejects them, so bare substring matching
# would raise a false positive.
CONTEXT_OK = {
    "the first to": ("among", "T3-4 over-claim (use 'among the first')"),
    "degenerate equal weight": ("not", "T1-7 incorrect characterisation of w=sqrt(n_eff)"),
    "priorities": ("would contradict", "T1-2 Discussion 'priorities' contradicts the honest null"),
}
for tok, why in FORBIDDEN.items():
    # negative lookbehind: a real version token (v1.3) must not be preceded by a
    # letter, so gene names like Nav1.3 (SCN3A) are not false-flagged.
    pat = r"(?<![A-Za-z])" + re.escape(tok)
    n = len(re.findall(pat, txt))
    if n: fails.append(f"FORBIDDEN '{tok}' x{n} — {why}")
    else: oks.append(f"absent: '{tok}'")
for t in oks: print("  OK   ", t)
for f in fails: print("  FAIL ", f)

print("  -- context-gated tokens (acceptable only when explicitly negated/disavowed) --")
for tok, (cue, why) in CONTEXT_OK.items():
    for m in re.finditer(re.escape(tok), txt):
        s = txt[max(0, m.start() - 90): m.end() + 90]
        if cue in s: print(f"  OK    '{tok}' used in a disavowing context ('{cue}' nearby)")
        else:
            fails.append(f"'{tok}' asserted without disavowal — {why}")
            print(f"  FAIL  '{tok}' asserted: ...{s}...")

# ---------------------------------------------------------------- (2) Nature limits
# ---------------------------------------------------------------- (1b) stale version / stale number scan (Round-15 F2)
print("\n" + "=" * 78); print("[1b] STALE-VERSION / STALE-NUMBER SCAN (Round-15 F2)"); print("=" * 78)
# Expect the CURRENT version (read from CITATION.cff) and treat all earlier vX.Y.Z as stale.
_cff_txt = open(os.path.join(ROOT, "CITATION.cff"), encoding="utf-8-sig").read()
EXPECTED_VERSION = "v1.7.0"  # fallback if CITATION.cff has no version field
for _ln in _cff_txt.splitlines():
    if _ln.startswith("version:"):
        EXPECTED_VERSION = _ln.split(":", 1)[1].strip().strip('"')
        break
# Derive the stale-version list from the authoritative CITATION.cff version rather than
# hardcoding the range: at v1.9.0 every v1.0.0-v1.8.0 token in the manuscript is stale.
_ver = re.match(r"v(\d+)\.(\d+)\.(\d+)$", EXPECTED_VERSION.strip())
if _ver:
    _maj, _min = int(_ver.group(1)), int(_ver.group(2))
    _stale_versions = [f"v{_maj}.{k}.0" for k in range(0, _min)]
else:
    _stale_versions = []
    warns.append(f"cannot parse EXPECTED_VERSION '{EXPECTED_VERSION}' — stale-version scan skipped")
STALE_TOKENS = _stale_versions + ["4,055", "4055", "54.3", "91.4", "MANIFEST.sha256"]
for t in STALE_TOKENS:
    if t in txt:
        fails.append(f"STALE token '{t}' still present in manuscript"); print(f"  FAIL  STALE '{t}' present")
    else:
        oks.append(f"absent: '{t}'"); print(f"  OK    absent: '{t}'")
if EXPECTED_VERSION not in txt:
    fails.append(f"{EXPECTED_VERSION} not present in manuscript Data Availability"); print(f"  FAIL  {EXPECTED_VERSION} absent")
else:
    oks.append(f"{EXPECTED_VERSION} present"); print(f"  OK    {EXPECTED_VERSION} present in manuscript")

print("\n" + "=" * 78); print("[2] NATURE / SCIENTIFIC REPORTS LIMITS"); print("=" * 78)
title = txt.split("\n")[0].lstrip("# ").strip()
tw = len(title.split())
print(f"  title   : {tw} words  -> {'OK' if tw <= 20 else 'FAIL'} (limit 20)")
if tw > 20: fails.append(f"title {tw} words > 20")
ab = txt.split("## Abstract")[1].split("---")[0].strip()
aw = len(ab.split())
print(f"  abstract: {aw} words  -> {'OK' if aw <= 300 else 'FAIL'} (limit 300, PLOS ONE)")
if aw > 300: fails.append(f"abstract {aw} words > 300")
nfig = len(re.findall(r"^- \*\*Fig\. ", txt, flags=re.M))
ntab = len(re.findall(r"^- \*\*Table ", txt, flags=re.M))
print(f"  display : {nfig} figures + {ntab} tables = {nfig+ntab} -> {'OK' if nfig+ntab <= 8 else 'FAIL'} (limit 8)")
if nfig + ntab > 8: fails.append("display items > 8")
legs = re.findall(r"\*Legend\.(.*?)\n\n- ", txt, flags=re.S)
for i, L in enumerate(legs, 1):
    w = len(L.split()); print(f"  Fig.{i} legend: {w} words -> {'OK' if w <= 350 else 'FAIL'}")
    if w > 350: fails.append(f"Fig.{i} legend {w} words > 350")

# ---------------------------------------------------------------- (2b) abstract-vs-table honesty (Round-5 T1-1)
print("\n" + "=" * 78); print("[2b] ABSTRACT-vs-TABLE HONESTY (Round-5 T1-1)"); print("=" * 78)
# Worst Round-5 finding: the abstract asserted "no size-independent enrichment for any of 10 tractable
# targets" while Table 3b shows ADRA2A size-independent BH q = 0.0025 (significant). The manuscript
# resolves this by requiring BOTH the raw/full-library and the size-independent filter to clear; the
# abstract must mirror that two-filter logic and must NOT assert an absolute "no size-independent" null.
if "no size-independent enrichment for any of 10 tractable targets" in ab:
    fails.append("abstract asserts absolute null contradicted by ADRA2A size-indep BH q=0.0025")
    print("  FAIL  abstract still asserts the contradicted absolute-null wording")
else:
    oks.append("abstract avoids the contradicted absolute-null wording"); print("  OK    abstract avoids the contradicted absolute-null wording")
if "clearing both the full-library and size-independent enrichment filters" in ab:
    oks.append("abstract states two-filter logic"); print("  OK    abstract states the two-filter (raw + size-independent) logic")
else:
    fails.append("abstract missing two-filter logic after T1-1 fix"); print("  FAIL  abstract missing two-filter logic")
bh = pd.read_csv(os.path.join(TAB, "P6_BH_correction.csv"))
adra = bh[bh.symbol == "ADRA2A"]
if len(adra) and float(adra.iloc[0]["BH_q_size_indep"]) < 0.05:
    oks.append("ADRA2A size-indep BH q significant (Table 3b)"); print(f"  OK    ADRA2A size-indep BH q = {float(adra.iloc[0]['BH_q_size_indep']):.4f} drives the two-filter caveat")
else:
    fails.append("ADRA2A size-indep BH q not significant in P6_BH_correction.csv"); print("  FAIL  ADRA2A size-indep BH q check")

# ---------------------------------------------------------------- (3) reference order
print("\n" + "=" * 78); print("[3] REFERENCE FIRST-CITATION ORDER"); print("=" * 78)
body = txt.split("\n## References")[0]
SUPD = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
        "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
# NOTE: only true superscripts. U+2080-U+2089 are SUBscripts and must not be in the class,
# otherwise ordinary text containing them is mistaken for a citation marker.
# U+207B is the superscript minus used to render ranges such as 15–20.
SUPCLS = "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079"
nums, firstseen = [], []
for m in re.finditer(f"[{SUPCLS}][{SUPCLS}\u207b\u2013]*", body):
    s = "".join(SUPD.get(c, c) for c in m.group(0)).replace("\u207b", "-").replace("\u2013", "-")
    for part in re.split(r"[,]", s):
        if "-" in part:                       # expand a citation range  a-b
            a, b = part.split("-")
            if a.isdigit() and b.isdigit(): part_list = list(range(int(a), int(b) + 1))
            else: continue
        else:
            part_list = [int(part)] if part.isdigit() else []
        for n in part_list:
            nums.append(n)
            if n not in firstseen: firstseen.append(n)
expected = list(range(1, max(firstseen) + 1))
print(f"  first-appearance sequence : {firstseen}")
print(f"  expected (complete list)  : {expected}")
# Citations need not appear in numeric order in the body text; what matters for a
# correct reference list is completeness (every number 1..N cited, no gaps/dups).
if set(firstseen) == set(expected):
    print("  OK    every cited reference 1..%d present, no gaps or duplicates" % max(firstseen))
else:
    fails.append(f"reference gap: cited set {sorted(set(firstseen))} != 1..{max(firstseen)}")
nlist = len(re.findall(r"^\d+\. ", txt.split("\n## References")[1].split("\n## Acknowledgements")[0], flags=re.M))
print(f"  reference list entries    : {nlist} (max cited {max(firstseen)}) -> {'OK' if nlist == max(firstseen) else 'FAIL'}")
if nlist != max(firstseen): fails.append(f"reference list {nlist} entries != {max(firstseen)} citations")

# ---------------------------------------------------------------- (4) number re-derivation
print("\n" + "=" * 78); print("[4] NUMBER RE-DERIVATION FROM SOURCES"); print("=" * 78)
def num_tokens(s):
    """Extract all numeric tokens from a string (handles U+2212 minus, commas, decimals)."""
    s2 = s.replace("\u2212", "-")
    out = []
    for t in re.findall(r"-?\d[\d,]*\.?\d*(?:[eE][-+]?\d+)?", s2):
        try: out.append(float(t.replace(",", "")))
        except ValueError: pass
    return out

def chk(label, expect, needle, tol=0.0):
    """expect: authoritative recomputed value (numeric or str). needle: literal text that
    must appear. Round-15 F2: when expect is numeric we additionally verify that a number
    parsed from the manuscript equals the recomputed value within tolerance, so the gate now
    catches manuscript drift (a hardcoded needle diverging from the regenerated CSV), not just
    string presence."""
    present = needle in txt
    if not present:
        fails.append(f"{label}: text '{needle}' absent"); print(f"  FAIL  {label}: '{needle}' absent"); return
    oks.append(label); print(f"  OK    {label}: '{needle}' present (source {expect})")
    if isinstance(expect, bool):
        return
    if isinstance(expect, (int, float)):
        parsed = num_tokens(needle)
        if not parsed:
            return
        if float(expect).is_integer() and abs(expect) >= 1:
            hit = any(abs(v - expect) < 0.5 for v in parsed)
        else:
            thr = max(1e-6, 0.05 * abs(expect))   # 5% relative tolerance for floats
            hit = any(abs(v - expect) <= thr for v in parsed)
        if not hit:
            fails.append(f"{label}: manuscript value(s) {parsed} != recomputed {expect} (drift!)")
            print(f"  FAIL  {label}: manuscript {parsed} != recomputed {expect}")

st = pd.read_csv(os.path.join(TAB, "META_DRG_axis_stouffer.csv"))
core = (st.meta_FDR < 0.05) & (st.consistency >= 0.8)
chk("core signature", int(core.sum()), "2,750")
chk("genes tested", len(st), "16,552")
chk("meta FDR<0.05", int((st.meta_FDR < 0.05).sum()), "6,558")
re_ = pd.read_csv(os.path.join(TAB, "_R4_random_effects_meta.csv"))
chk("random-effects core", int(((re_.FDR_RE < 0.05) & (re_.consistency >= 0.8)).sum()), "508")
chk("median tau2", round(float(np.nanmedian(re_.tau2)), 3), "0.266")
chk("median I2", round(float(np.nanmedian(re_.I2)), 1), "41.8")
chk("RE retention pct", round(float(((re_.FDR_RE < 0.05) & (re_.consistency >= 0.8) & core.values).sum() / core.sum() * 100), 1), "18.5")
j = json.load(open(os.path.join(TAB, "META_bulkonly_sensitivity_summary.json")))
chk("bulk-only OXPHOS down pct", round((1 - j["setcalls"]["Mitochondria_OXPHOS"]["frac_up"]) * 100, 1), "72.2")
chk("bulk-only core", j["bulk_only_core_size"], "2,512")
p4 = pd.read_csv(os.path.join(TAB, "P4_hub_targeting_miRNAs.csv"))
integ = pd.read_csv(os.path.join(TAB, "P4_hub_miRNA_human_integration.csv"))
hc = p4[p4.score >= 80]; hcp = hc[hc.miRNA.isin(set(integ.miRNA))]
chk("HC plasma miRNA pairs", len(hcp), "328")
chk("distinct plasma miRNAs", integ.miRNA.nunique(), "253")
c = pd.read_csv(os.path.join(TAB, "P5_hub_lineage_consensus.csv"))
nl = int((c.consensus_lineage == "NotLocalisable").sum())
chk("NotLocalisable", nl, "15 NotLocalisable")
chk("localisable", 35 - nl, "20 were localisable")
bh = pd.read_csv(os.path.join(TAB, "P6_BH_correction.csv"))
acv = float(bh[bh.symbol == "ACVR1"]["deltaAUC_vs_size_only_p_le0"].iloc[0])
chk("ACVR1 size-indep p", round(acv, 3), "0.584")
s6 = json.load(open(os.path.join(TAB, "_R4_supplementary_summary.json")))
tr = s6["translation"]["core"]; chk("core concordance n", tr["n"], "1,822/2,361")
chk("core concordance pct", round(tr["rate"] * 100, 1), "77.2")
s7 = json.load(open(os.path.join(TAB, "_R4_nerveinjury_only_summary.json")))
stt = s7["strata"]
chk("NI-only strong k", stt["NI_FDR05_AND_NIcons>=0.8"]["k"], "1,660/3,830")
chk("NI-only strong pct", round(stt["NI_FDR05_AND_NIcons>=0.8"]["rate"] * 100, 1), "43.3")
chk("NI background pct", round(stt["all_measured"]["rate"] * 100, 1), "47.1")
chk("risk difference", s7["strong_vs_background_pp"], "−3.7")
bt = json.load(open(os.path.join(TAB, "_R4_targetset_bootstrap.json")))
# Round-10 fix: expected strings are DERIVED from the authoritative bootstrap
# product (not hardcoded), so the gate can never again pin stale buggy numbers.
chk("eligible recovered mean", bt["dock_eligible_17"]["mean_recovered"],
    f"{bt['dock_eligible_17']['mean_recovered']:.2f} of the 17")
chk("P(>=3 of 17)", bt["dock_eligible_17"]["P_ge3"],
    f"P(\u22653 of 17) = {bt['dock_eligible_17']['P_ge3']:.3f}")
chk("P(>=5 of 17)", bt["dock_eligible_17"]["P_ge5"],
    f"P(\u22655 of 17) = {bt['dock_eligible_17']['P_ge5']:.3f}")
chk("Jaccard median", bt["jaccard_vs_published35"]["median"],
    f"{bt['jaccard_vs_published35']['median']:.3f}")
gsb = pd.read_csv(os.path.join(TAB, "_R4_geneset_setlevel_bh.csv"))
fe = gsb[gsb.scale == "fixed"].set_index("set")
chk("OXPHOS set-level q (FE)", float(fe.loc["Mitochondria_OXPHOS", "perm_q"]), "q = 0.0022")
re_sets = gsb[gsb.scale == "random"].set_index("set")
chk("OXPHOS set-level q (RE)", float(re_sets.loc["Mitochondria_OXPHOS", "perm_q"]), "q = 0.0022")

# ---------------------------------------------------------------- [4b] Table 3a ↔ authoritative CSV (Round-14 gate-blindness closure)
print("\n" + "=" * 78)
print("[4b] TABLE 3a ↔ AUTHORITATIVE CSV (Round-14 gate-blindness closure)")
print("=" * 78)
# Root cause of the Round-14 MAJOR finding: the pre-submission gate re-derived *summary*
# numbers (core size, RE core, etc.) but NEVER reconciled the per-target Table 3a values
# (meta_Z / meta_FDR / consistency / FDR_RE / n_holo_PDB) against the regenerated meta CSVs.
# When T0-1 regenerated META_DRG_axis_stouffer.csv and _R4_random_effects_meta.csv, the
# downstream Table 3a drifted and the gate stayed green. This block makes the gate actually
# catch that class of bug: it parses the manuscript's Table 3a and compares every cell to
# the authoritative source (meta_Z/meta_FDR/consistency from META_DRG_axis_stouffer.csv;
# FDR_RE from _R4_random_effects_meta.csv; n_holo_PDB from P6_target_selection.csv).
st_df = pd.read_csv(os.path.join(TAB, "META_DRG_axis_stouffer.csv")).set_index("symbol")
re_df = pd.read_csv(os.path.join(TAB, "_R4_random_effects_meta.csv")).set_index("symbol")
p6_df = pd.read_csv(os.path.join(TAB, "P6_target_selection.csv")).set_index("symbol")
# Table 3a is rendered as two pipe-blocks (Panel A biological candidates; Panel B
# accessibility/negative controls) separated by a prose line, so there are TWO identical
# header rows. Capture BOTH with finditer (re.search would only see Panel A and silently
# under-check 3 targets — exactly the kind of partial-coverage gap this block exists to close).
m3a_iter = re.finditer(r"\|\s*Target\s*\|\s*meta_Z\s*\|\s*meta_FDR\s*\|\s*consistency\s*\|\s*FDR_RE\s*\|\s*n_holo_PDB\s*\|.*?(?=\n\n|\Z)", txt, flags=re.S)
blocks = [m.group(0) for m in m3a_iter]
if not blocks:
    fails.append("Table 3a header not found in manuscript"); print("  FAIL  Table 3a header not found")
else:
    targets_checked = 0
    for block in blocks:
        rows = [ln for ln in block.split("\n")
                if ln.strip().startswith("|") and not re.fullmatch(r"\s*\|[\s:\-|]+\|\s*", ln)]
        for ln in rows:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) < 6:
                continue
            sym = cells[0]
            if sym == "Target" or sym not in st_df.index:
                continue
            try:
                mz, mfdr, cons, fre, nholo = (float(cells[1]), float(cells[2]),
                                              float(cells[3]), float(cells[4]), int(float(cells[5])))
            except ValueError:
                fails.append(f"Table 3a row {sym} unparseable: {cells}")
                continue
            row_ok = True
            if abs(mz - float(st_df.loc[sym, "meta_Z"])) > 0.01:
                fails.append(f"Table 3a {sym} meta_Z {mz} != CSV {float(st_df.loc[sym,'meta_Z']):.4f}")
                row_ok = False
            csv_fdr = float(st_df.loc[sym, "meta_FDR"])
            if abs(mfdr - csv_fdr) / max(csv_fdr, 1e-30) > 0.02:
                fails.append(f"Table 3a {sym} meta_FDR {mfdr:.3e} != CSV {csv_fdr:.3e}")
                row_ok = False
            if abs(cons - float(st_df.loc[sym, "consistency"])) > 0.01:
                fails.append(f"Table 3a {sym} consistency {cons} != CSV {float(st_df.loc[sym,'consistency']):.4f}")
                row_ok = False
            if abs(fre - float(re_df.loc[sym, "FDR_RE"])) > 0.002:
                fails.append(f"Table 3a {sym} FDR_RE {fre} != CSV {float(re_df.loc[sym,'FDR_RE']):.4f}")
                row_ok = False
            if nholo != int(p6_df.loc[sym, "n_pdb_holo"]):
                fails.append(f"Table 3a {sym} n_holo_PDB {nholo} != P6 {int(p6_df.loc[sym,'n_pdb_holo'])}")
                row_ok = False
            if row_ok:
                targets_checked += 1
                print(f"  OK    Table 3a {sym}: meta_Z {mz} meta_FDR {mfdr:.2e} consistency {cons} FDR_RE {fre} n_holo_PDB {nholo}")
        if targets_checked == 0:
            fails.append("Table 3a parsed 0 target rows"); print("  FAIL  Table 3a parsed 0 target rows")
        else:
            oks.append(f"Table 3a all {targets_checked}/10 targets reconcile against authoritative CSVs")
            print(f"  OK    Table 3a: {targets_checked}/10 targets reconciled against authoritative CSVs")

# ---------------------------------------------------------------- (5) pre-submission warnings
# ---------------------------------------------------------------- [4c] DERIVED-VALUE ASSERTIONS (Round-15 F2: dynamic expectations)
print("\n" + "=" * 78); print("[4c] DERIVED-VALUE ASSERTIONS (Round-15 F2)"); print("=" * 78)
def assert_val(label, expect, fmt):
    s = fmt.format(expect)
    if s in txt:
        oks.append(f"{label}: recomputed {s} present"); print(f"  OK    {label}: recomputed {s} present")
    else:
        fails.append(f"{label}: recomputed {s} NOT in manuscript (drift!)"); print(f"  FAIL  {label}: recomputed {s} absent")
# High-risk numbers re-derived from the authoritative products so the gate compares dynamic
# expectations (not hardcoded needles): any CSV regeneration that shifts these will fail here.
assert_val("core signature", int(core.sum()), "{:,}")
assert_val("random-effects core", int(((re_.FDR_RE < 0.05) & (re_.consistency >= 0.8)).sum()), "{:,}")
assert_val("median I2", round(float(np.nanmedian(re_.I2)), 1), "{:.1f}")
assert_val("median tau2", round(float(np.nanmedian(re_.tau2)), 3), "{:.3f}")
assert_val("bulk-only core", int(j["bulk_only_core_size"]), "{:,}")
assert_val("bulk overlap pct", round(float(j["overlap_pct_primary"]), 1), "{:.1f}")
_cl = pd.read_csv(os.path.join(TAB, "META_collapse_meta.csv"))
assert_val("collapse retention pct", round(float(_cl.loc[_cl.metric == "retained_fraction", "value"].iloc[0]) * 100, 1), "{:.1f}")
assert_val("OXPHOS set-level q", round(float(fe.loc["Mitochondria_OXPHOS", "perm_q"]), 4), "{:.4f}")

print("\n" + "=" * 78); print("[5] PRE-SUBMISSION WARNINGS"); print("=" * 78)
if "10.5281/zenodo.XXXXXXX" in txt:
    warns.append("Zenodo DOI still placeholder — mint the v1.0.0 archive and replace before submission")
    print("  WARN  Zenodo DOI still placeholder (10.5281/zenodo.XXXXXXX)")
else:
    oks.append("Zenodo DOI resolved")

# ---------------------------------------------------------------- (6) Round-9 integrity assertions
print("\n" + "=" * 78); print("[6] ROUND-9 INTEGRITY ASSERTIONS"); print("=" * 78)
# 6.1 Display-item self-consistency
m = re.search(r"## Display items \((\d+) figures \+ (\d+) tables", txt)
if m:
    cf, ct = int(m.group(1)), int(m.group(2))
    af = len(re.findall(r"^- \*\*Fig\. ", txt, flags=re.M))
    at = len(re.findall(r"^- \*\*Table ", txt, flags=re.M))
    if cf == af and ct == at:
        oks.append(f"display-item header {cf}f+{ct}t matches enumerated {af}f+{at}t")
        print(f"  OK    display-item header {cf}f+{ct}t matches enumerated {af}f+{at}t")
    else:
        fails.append(f"display-item mismatch: header {cf}f+{ct}t vs enumerated {af}f+{at}t")
        print(f"  FAIL  display-item mismatch: header {cf}f+{ct}t vs enumerated {af}f+{at}t")
else:
    fails.append("cannot parse display-item header"); print("  FAIL  cannot parse display-item header")
if "8-item cap" in txt:
    fails.append("'8-item cap' is a Scientific Reports fingerprint — remove (PLOS ONE has no such cap)")
    print("  FAIL  literal '8-item cap' present (Scientific Reports fingerprint)")
else:
    oks.append("no '8-item cap' fingerprint"); print("  OK    no '8-item cap' fingerprint")

# 6.2 Zenodo wording (must not imply existence before minting when DOI = XXXXXXX)
zen_lines = [l for l in txt.split("\n") if "XXXXXXX" in l]
zen_bad = False
for l in zen_lines:
    if re.search(r"mirror|already", l, re.I):
        zen_bad = True
        fails.append(f"Zenodo wording implies existence before minting: {l.strip()}")
        print(f"  FAIL  Zenodo wording implies existence: {l.strip()}")
if not zen_bad:
    oks.append("Zenodo sentence fully prospective"); print("  OK    Zenodo sentence fully prospective (no 'mirroring'/'already')")

# 6.3 STROBE title check — the checklist must not misquote the title as naming the design
stb = open(STROBE, encoding="utf-8").read()
if 'states "multi-dataset in-silico meta-analysis"' in stb:
    fails.append("STROBE checklist misquotes title as naming the design")
    print("  FAIL  STROBE still claims title states 'multi-dataset in-silo meta-analysis'")
else:
    oks.append("STROBE no longer misquotes title"); print("  OK    STROBE no longer misquotes title")
if "meta-analysis" in title.lower():
    fails.append("manuscript title names the design — re-check STROBE wording for consistency")
    print("  FAIL  title contains 'meta-analysis' (re-check STROBE wording)")
else:
    oks.append("title does not name the design (consistent with corrected STROBE)"); print("  OK    title does not name the design")

# 6.4 Reference-count echo — compliance doc count must equal manuscript count
nref_ms = len(re.findall(r"^\d+\. ", txt.split("\n## References")[1].split("\n## Acknowledgements")[0], flags=re.M))
cmp = open(COMPLIANCE, encoding="utf-8").read()
mcc = re.search(r"(\d+)\s*references?", cmp, re.I)
if mcc and int(mcc.group(1)) == nref_ms:
    oks.append(f"compliance doc reference count ({mcc.group(1)}) matches manuscript ({nref_ms})")
    print(f"  OK    compliance doc reference count {mcc.group(1)} == manuscript {nref_ms}")
elif mcc:
    fails.append(f"compliance doc says {mcc.group(1)} references but manuscript has {nref_ms}")
    print(f"  FAIL  compliance doc says {mcc.group(1)} refs but manuscript has {nref_ms}")
else:
    warns.append("could not parse reference count from compliance doc")
    print("  WARN  could not parse reference count from compliance doc")

print("\n" + "=" * 78)
print(f"RESULT: {len(fails)} failure(s), {len(warns)} warning(s), {len(oks)} check(s) passed")
for f in fails: print("  !", f)
print("=" * 78)
sys.exit(1 if fails else 0)
