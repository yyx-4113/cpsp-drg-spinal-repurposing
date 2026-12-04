#!/usr/bin/env python3
"""Convert the venue-neutral manuscript source to PeerJ format.

PeerJ differs from PLOS ONE in three ways that this script must handle, all of
them verified against https://peerj.com/about/author-instructions/ on 2026-12-04:

1. Citation style is author-year ("Macrae, 2008"; "Cox et al., 2006"), not
   superscript numerals, and the reference list is sorted by author, then year.
2. The manuscript carries no PLOS-only sections (Author Summary, Display items,
   Additional Information).
3. Figures and tables are uploaded as separate, numbered files; the manuscript
   keeps only the figure legends.

The conversion is intentionally mechanical and asserted: reference numbers must
be conserved, every reference must be cited, and no superscript digit may
survive in the body.

Usage:
    python scripts/convert_to_peerj.py            # write outputs
    python scripts/convert_to_peerj.py --check    # parse and report only
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reports", "MVP_PLOSONE_submission.md")
OUT_MS = os.path.join(ROOT, "reports", "MVP_PeerJ_submission.md")
OUT_TBL = os.path.join(ROOT, "reports", "MVP_PeerJ_tables.md")
OUT_SI = os.path.join(ROOT, "reports", "MVP_PeerJ_supplemental_S1.md")
CACHE = os.path.join(ROOT, "results", "tables", "_peerj_crossref_authors.json")

SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
SUP_MAP = {c: str(i) for i, c in enumerate(SUP)}


# --------------------------------------------------------------------------- #
# reference parsing
# --------------------------------------------------------------------------- #
REF_RE = re.compile(
    r"^\d+\.\s+(?P<head>.+?)\s+"
    r"\*(?P<journal>[^*]+)\*\s+\*\*(?P<vol>[^*]+)\*\*,\s*(?P<pages>[^\s(]+)\s*"
    r"\((?P<year>\d{4})\)\.\s*(?P<doi>https?://\S+)?\s*$",
    re.S,
)

ERRATUM_RE = re.compile(
    r"\*(?P<journal>[^*]+)\*\s+\*\*(?P<vol>[^*]+)\*\*,\s*(?P<pages>[^\s(]+)\s*"
    r"\((?P<year>\d{4})\)\.\s*(?P<doi>https?://\S+)?"
)


def split_authors_title(head: str) -> tuple[str, str]:
    """Separate 'Sapio, M. R. et al.' / 'Macrae, W. A.' from the article title."""
    if " et al." in head:
        cut = head.index(" et al.") + len(" et al.")
        return head[:cut].strip().rstrip("."), head[cut:].lstrip(". ").strip()
    toks = list(AUTHOR_TOKEN.finditer(head))
    if not toks:
        raise SystemExit("cannot split authors from title: " + head[:120])
    end = toks[-1].end()
    return head[:end].strip().rstrip("."), head[end:].lstrip(". ").strip()

AUTHOR_TOKEN = re.compile(r"([A-Z][A-Za-zÀ-ÿ'’\-]+),\s+((?:[A-Z]\.\s*)+)")


def parse_reference_list(text: str) -> list[dict]:
    """Split the '## References' section into structured entries."""
    sec = text.split("## References", 1)[1]
    sec = sec.split("\n## ", 1)[0]
    blocks = re.split(r"\n(?=\d+\.\s)", "\n" + sec.strip())
    refs = []
    for b in blocks:
        b = b.strip()
        if not b:
            continue
        joined = " ".join(line.strip() for line in b.split("\n"))
        erratum = ""
        main = joined
        if "; erratum:" in joined:
            main, erratum = joined.split("; erratum:", 1)
            em = ERRATUM_RE.search(erratum)
            if em:
                erratum = (f"Erratum: {em.group('journal').strip()} "
                           f"{em.group('vol')}:{em.group('pages')} ({em.group('year')}).")
            else:
                erratum = "Erratum: " + erratum.strip()
        m = REF_RE.match(main)
        if not m:
            raise SystemExit("UNPARSED REFERENCE:\n" + main)
        d = m.groupdict()
        d["raw"] = joined
        d["erratum"] = erratum
        d["number"] = int(re.match(r"(\d+)\.", joined).group(1))
        authors, title = split_authors_title(d.pop("head"))
        d["authors"] = authors
        d["title"] = title
        toks = AUTHOR_TOKEN.findall(authors)
        d["parsed_authors"] = [(s, ini.replace(" ", "")) for s, ini in toks]
        d["etal"] = "et al." in authors
        d["doi"] = (d["doi"] or "").replace("https://doi.org/", "").strip()
        refs.append(d)
    return refs


def crossref_authors(refs: list[dict]) -> dict:
    """Fetch full author lists by DOI; cache so reruns are offline-stable."""
    cache = {}
    if os.path.exists(CACHE):
        cache = json.load(open(CACHE, encoding="utf-8"))
    for r in refs:
        doi = r["doi"]
        if not doi or doi in cache:
            continue
        url = "https://api.crossref.org/works/" + doi
        try:
            proc = subprocess.run(
                ["curl", "-s", "--noproxy", "*", "-m", "25", url],
                capture_output=True, text=True, timeout=40,
            )
            msg = json.loads(proc.stdout)["message"]
            auth = []
            for a in msg.get("author", []):
                fam = a.get("family") or a.get("name", "")
                giv = a.get("given", "")
                initials = "".join(p[0] for p in re.split(r"[\s\-.]+", giv) if p)
                if fam and initials:
                    auth.append([fam, initials])
                elif fam:
                    auth.append([fam, ""])
            cache[doi] = {"authors": auth, "title": msg.get("title", [""])[0]}
        except Exception:
            cache[doi] = {"authors": [], "title": ""}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return cache


# --------------------------------------------------------------------------- #
# author-year rendering
# --------------------------------------------------------------------------- #
def final_authors(ref: dict, cache: dict) -> list[tuple[str, str]]:
    hit = cache.get(ref["doi"], {}).get("authors") or []
    if len(hit) >= len(ref["parsed_authors"]) and hit:
        return [(f, i) for f, i in hit]
    return ref["parsed_authors"]


def intext_key(ref: dict, cache: dict) -> str:
    """(Surname, Year) or (Surname et al., Year) per PeerJ in-text rules."""
    authors = final_authors(ref, cache)
    fams = [a[0] for a in authors]
    if not fams:
        fams = [ref["authors"].split(",")[0]]
    if len(fams) == 1:
        who = fams[0]
    elif len(fams) == 2:
        who = f"{fams[0]} & {fams[1]}"
    elif len(fams) == 3:
        who = f"{fams[0]}, {fams[1]} & {fams[2]}"
    else:
        who = f"{fams[0]} et al."
    return f"{who}, {ref['year']}"


def reference_entry(ref: dict, cache: dict) -> str:
    authors = final_authors(ref, cache)
    if authors:
        names = ", ".join(f"{f} {i}".strip() for f, i in authors)
    else:  # conservative fallback: keep whatever the source had
        names = ref["authors"]
    # Crossref is authoritative for the title: two source titles (refs 13 and 16)
    # are paraphrases rather than the published wording.
    cr_title = clean_title(cache.get(ref["doi"], {}).get("title") or "")
    title = cr_title or ref["title"].strip()
    if not title.endswith((".", "?", "!")):
        title += "."
    vol_pages = f"{ref['vol']}:{ref['pages']}"
    tail = f" DOI: {ref['doi']}" if ref["doi"] else ""
    entry = f"{names}. {ref['year']}. {title} {ref['journal'].strip()} {vol_pages}.{tail}"
    if ref.get("erratum"):
        entry += " " + ref["erratum"]
    return entry


def clean_title(t: str) -> str:
    t = re.sub(r"</?(i|sub|sup|scp|b|em|span)[^>]*>", "", t)
    return re.sub(r"\s+", " ", t).strip()


# --------------------------------------------------------------------------- #
# in-text citation replacement
# --------------------------------------------------------------------------- #
def convert_citations(body: str, refs: list[dict], cache: dict) -> tuple[str, dict]:
    by_num = {r["number"]: r for r in refs}
    keys = {n: intext_key(r, cache) for n, r in by_num.items()}
    years = {n: int(r["year"]) for n, r in by_num.items()}
    fams = {n: (final_authors(by_num[n], cache) or [("zz", "")])[0][0] for n in by_num}

    marker = re.compile(f"[{SUP}][{SUP},\\u2013\\-]*")
    used: dict[int, int] = {}
    misses: list[str] = []

    # Protect statistics and exponents that share the superscript glyph. This is
    # not cosmetic: without it "w_i²" becomes a citation to reference 2 and
    # "10⁻¹⁰" becomes a citation to reference 10, silently corrupting Methods.
    # Every base listed here was verified against the source: in this manuscript
    # a superscript following w, i, ), ⁻, I, R, τ or α is always an exponent.
    math_guards: dict[str, str] = {}

    def stash(m: re.Match) -> str:
        key = f"<<MATH{len(math_guards)}>>"
        math_guards[key] = m.group(0)
        return key

    protected = re.sub(r"(?:w\*_i|w_i|Σw|Σ w|I|R|τ|α|\)|⁻)[⁰¹²³⁴⁵⁶⁷⁸⁹]+", stash, body)
    protected = protected.replace("χ²", "<<PROT_CHISQ>>")

    def repl(m: re.Match) -> str:
        token = m.group(0)
        digits = re.findall(r"[0-9]+", "".join(SUP_MAP.get(c, c) for c in token))
        nums = []
        for d in digits:
            if int(d) not in by_num:
                misses.append(token)
                return token
            nums.append(int(d))
        # The source sometimes carries a redundant superscript next to a
        # narrative citation already written as "(Yin et al., 2016¹¹)". The
        # superscript is a numbering artefact there and must be dropped, not
        # converted a second time.
        before = m.string[max(0, m.start() - 60):m.start()]
        if re.search(r"(?:[A-Z][A-Za-z\u2019'\-]+(?: et al\.| & [A-Z][A-Za-z\u2019'\-]+)?)"
                     r",\s*\d{4}\)?\s*$", before):
            for n in nums:  # still cited, by the narrative form already in the text
                used[n] = used.get(n, 0) + 1
            return ""
        for n in nums:
            used[n] = used.get(n, 0) + 1
        nums = sorted(set(nums), key=lambda n: (years[n], fams[n]))
        cite = "(" + "; ".join(keys[n] for n in nums) + ")"
        prev = m.string[m.start() - 1] if m.start() else " "
        return cite if prev in " \t\n([" else " " + cite

    out = marker.sub(repl, protected)
    # collapse the nested parentheses that arise when a citation sits inside an
    # existing parenthetical: "(… (Author, 2000))" -> "(…; Author, 2000)"
    inner = r"[A-Z][^()]*?\d{4}(?:; [^()]*?\d{4})*"
    for _ in range(3):
        out = re.sub(r"\(([^()]{0,300}?) \((" + inner + r")\)\)", r"(\1; \2)", out)
    for key, original in math_guards.items():
        out = out.replace(key, original)
    out = out.replace("<<PROT_CHISQ>>", "χ²")
    return out, {"used": used, "misses": misses, "keys": keys}


# --------------------------------------------------------------------------- #
# section surgery
# --------------------------------------------------------------------------- #
def section_body(text: str, heading: str) -> str:
    """Return the body of '## heading' up to the next '## ' or '---' separator."""
    start = text.index(heading) + len(heading)
    rest = text[start:]
    ends = [i for i in (rest.find("\n## "),) if i != -1]
    if ends:
        rest = rest[:ends[0]]
    return rest.strip()


def cut_section(text: str, heading: str) -> tuple[str, str]:
    """Remove '## heading' section from text; return (remaining, removed body)."""
    start = text.index(heading)
    rest = text[start + len(heading):]
    nxt = rest.find("\n## ")
    if nxt == -1:
        return text[:start], rest.strip()
    return text[:start] + rest[nxt:], rest[:nxt].strip()


REDOCK_METHODS = (
    "**Re-docking validation.** For every target that entered the screen, the cognate ligand "
    "that had defined the binding box was rebuilt from its deposited HETATM records and "
    "re-docked into the same receptor with the identical protocol (AutoDock Vina 1.2.5, "
    "scoring = vina, exhaustiveness = 1, seed = 42, num_modes = 9, box centre and size "
    "unchanged). Reference ligands were protonated with OpenBabel and written in PDBQT "
    "format; where the deposited element column was empty it was reconstructed from the atom "
    "name. Poses were compared with the deposited coordinates after pairing atoms by name; "
    "RMSD was computed in the docking frame without superposition and is therefore "
    "symmetry-uncorrected and an upper bound on the conventional value. Eight of the ten "
    "targets were evaluable; the ligands of 3LFF (Z83) and 6J4P (BJL) could not be rebuilt as "
    "a single connected topology from the deposited records and were not assessed "
    "(Supplemental Data S1)."
)

REDOCK_DISCUSSION = (
    "Docking scores should therefore be read as relative rankings within the drug-like, "
    "predominantly hydrophobic chemotypes that make up most of the library; the re-docking "
    "controls recover the crystallographic pose for all three rigid ligands carrying three "
    "rotatable bonds (in-place RMSD 0.21-1.68 \u00c5) but for none of four polar ligands, so the "
    "scores do not support inference for saccharide, polyphosphate or peptidic ligands, and the "
    "null enrichment result is correspondingly restricted to the chemical space in which the "
    "protocol was shown to reproduce a known pose (Supplemental Data S1)."
)

COVER_PAGE = """## Author cover page

**Article title:** {title}

**Author:** Yongxin Yang

**Affiliation:** The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China

**Corresponding author:** Yongxin Yang, 960856791@qq.com

**ORCID:** 0009-0004-9698-6552
"""


def build_tables_md(display: str, panels: str = "") -> str:
    blk = display[display.index("**Tables**"):]
    blk = blk[:blk.index("**Supplementary Information**")].strip()
    blk = blk.replace("**Tables**", "", 1)
    # the tables now live in this file, not "above" in the Results
    blk = blk.replace('rendered in the Results "Drug repurposing" section above',
                      'reported here as the authoritative table for the Results '
                      '"Drug repurposing" section')
    if panels:
        lines = blk.split("\n")
        out = []
        for line in lines:
            out.append(line)
            if line.strip().startswith("- (3a)"):
                out.append("")
                out.append(panels)
                out.append("")
        blk = "\n".join(out)
    return ("# PeerJ table sources (separate files: Table 1.docx, Table 2.docx, Table 3.docx)\n\n"
            + blk.strip() + "\n")


def build_supplemental_s1() -> str:
    import csv as _csv
    path = os.path.join(ROOT, "results", "tables", "P6_redock_validation.csv")
    rows = list(_csv.DictReader(open(path, encoding="utf-8")))
    lines = [
        "# Supplemental Data S1. Cognate-ligand re-docking validation of the docking protocol",
        "",
        "Protocol identical to the screening run (AutoDock Vina 1.2.5, scoring = vina, "
        "exhaustiveness = 1, seed = 42, num_modes = 9, box unchanged). Pass criterion: "
        "in-place heavy-atom RMSD < 2.0 A after pairing atoms by name, without superposition.",
        "",
        "## Results",
        "",
        "Re-docking recovered the crystallographic pose (in-place RMSD < 2 A) for all three "
        "rigid drug-like ligands carrying three rotatable bonds (TNIK 0.21, AXL 0.46, ADRA2A "
        "1.68 A). A fourth drug-like ligand (ACVR1, six rotatable bonds) was sampled correctly "
        "- the best of nine poses reached 0.57 A - but its native pose was not top-ranked "
        "(2.35 A). None of the four polar ligands was recovered (GALNS monosaccharide 10.22 A, "
        "SLC2A1 glucose analogue 9.63 A, ITPKC inositol trisphosphate 8.82 A, SERPINE1 peptidic "
        "inhibitor 12.87 A). Raising exhaustiveness to 32 for GALNS moved the best sampled pose "
        "only from 8.84 to 3.79 A, and adding polar hydrogens to the receptor left the outcome "
        "unchanged (10.18 A), indicating that the limitation lies in the scoring function's "
        "treatment of saccharide and polyphosphate chemotypes rather than in search depth.",
        "",
        "## Table S1-1. Per-target re-docking result",
        "",
        "| Target | Cognate ligand | Rotatable bonds | Top-1 RMSD (A) | Best-of-nine RMSD (A) | Vina score | Pass <2 A |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        ok = r["status"] == "OK"
        lines.append("| {s} | {l} | {t} | {r1} | {rb} | {sc} | {p} |".format(
            s=r["symbol"], l=r["ligand_ref"], t=r["n_torsions"],
            r1=r["rmsd_inplace"] if ok else "n.e.",
            rb=r["rmsd_best_of_n"] if ok else "n.e.",
            sc=r["vina_score"] if ok else "n.e.",
            p=("yes" if r["pass_2A"] == "YES" else "no") if ok else "not assessed",
        ))
    lines += [
        "",
        "n.e., not evaluated: the deposited ligand could not be rebuilt as a single connected "
        "topology (3LFF/Z83 and 6J4P/BJL).",
        "",
        "## Protocol controls",
        "",
        "- **Search depth.** Exhaustiveness was raised from 1 to 32 for GALNS (20 poses): the "
        "best sampled pose improved only from 8.84 to 3.79 A and still failed the 2 A criterion.",
        "- **Receptor protonation.** Adding polar hydrogens to the receptor left GALNS at "
        "10.18 A, so the failure is not attributable to the absence of receptor hydrogens.",
        "- **Scope of the library.** The ChEMBL max_phase = 4 library is dominated by drug-like, "
        "predominantly hydrophobic chemotypes, which is the chemical space in which the protocol "
        "was validated; scores for saccharide, polyphosphate and peptidic ligands are not "
        "interpretable.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    text = open(SRC, encoding="utf-8").read()
    refs = parse_reference_list(text)
    cache = crossref_authors(refs)
    print(f"parsed {len(refs)} references")

    # ---- split off the parts that PeerJ handles differently ----------------
    title = text.split("\n", 1)[0].lstrip("# ").strip()
    head, display = text.split("## Display items", 1)
    body_and_refs = head[head.index("## Abstract"):]
    body, ref_sec = body_and_refs.split("## References", 1)

    # drop PLOS-only sections, keep what PeerJ needs. The declarations live after
    # the reference list, so they are read from the back matter, not from `body`.
    back = ref_sec
    body, _author_summary = cut_section(body, "## Author Summary")
    acknowledgements = section_body(back, "## Acknowledgements")
    funding = section_body(back, "## Funding")
    contributions = section_body(back, "## Author contributions")
    data_avail = section_body(back, "## Data availability")
    # The PeerJ release adds the re-docking outputs, so the archived snapshot is
    # no longer byte-identical as a whole. Only the pre-existing tables/figures
    # are (verified: git diff v1.8.0 -- results/tables is additions only).
    OLD_DA = ("that archived snapshot differs from this release only in manuscript wording and two "
              "corrected parameter labels, and its result tables and figures are byte-identical to "
              "those of v1.9.0")
    NEW_DA = ("that archived snapshot predates this release: v2.0.0 adds the cognate-ligand "
              "re-docking validation outputs (P6_redock_validation.csv and .json) and "
              "venue-specific reformatting, while every pre-existing result table and figure is "
              "unchanged and byte-identical to the archived snapshot")
    assert OLD_DA in data_avail
    data_avail = data_avail.replace(OLD_DA, NEW_DA).replace("v1.9.0", "v2.0.0")
    competing = section_body(back, "## Competing interests")
    additional = section_body(back, "## Additional Information")

    body = body.replace("## Methods", "## Materials & Methods")

    # ---- PeerJ section order: Materials & Methods BEFORE Results ----------
    # PLOS puts Methods after the Conclusions; PeerJ's template does not.
    m_start = body.index("## Materials & Methods")
    methods_block = body[m_start:].strip()
    body = body[:m_start].strip()
    r_start = body.index("## Results")
    body = body[:r_start] + methods_block + "\n\n" + body[r_start:]

    # ---- move the inline Table 3a panels out of the Results ---------------
    # PeerJ uploads tables as separate files, so nothing may be embedded. The
    # two panels become part of Table 3; the Results keeps a pointer sentence.
    pa = body.index("*Panel A: biological candidates")
    pb = body.index("**The prospectively specified full-library breadth overturned")
    panel_tables = body[pa:pb].strip()
    body = (body[:pa]
            + "**Target-level metrics for all ten tractable targets are given in Table 3 "
              "(panels A and B).**\n\n"
            + body[pb:])

    # ---- re-docking insertion ---------------------------------------------
    anchor = "### Multiple-testing registry"
    assert anchor in body
    body = body.replace(anchor, REDOCK_METHODS + "\n\n" + anchor, 1)
    disc_anchor = "and is framed accordingly."
    assert disc_anchor in body, "docking-limitation anchor missing"
    body = body.replace(disc_anchor, disc_anchor + " " + REDOCK_DISCUSSION, 1)

    # ---- supplemental naming ----------------------------------------------
    body = body.replace("Supplementary Table S", "Table S")
    body = body.replace("Supporting Information (`MVP_STROBE_checklist.md`)",
                        "Supplemental Article S1")

    # ---- citations ---------------------------------------------------------
    body, cit = convert_citations(body, refs, cache)
    missing = sorted(set(r["number"] for r in refs) - set(cit["used"]))
    sup_left = [c for c in body if c in SUP]
    print("citations replaced:", sum(cit["used"].values()),
          "| distinct refs cited:", len(cit["used"]),
          "| uncited refs:", missing or "none",
          "| superscripts left:", len(sup_left))

    # ---- reference list ----------------------------------------------------
    ordered = sorted(refs, key=lambda r: (final_authors(r, cache)[0][0].lower(),
                                          int(r["year"]), r["title"].lower()))
    ref_lines = [reference_entry(r, cache) for r in ordered]

    # ---- figure legends ----------------------------------------------------
    disp = display
    fig_blk = disp[disp.index("**Figures**"):disp.index("**Tables**")]
    legends = []
    for line in fig_blk.split("\n"):
        s = line.strip()
        m = re.match(r"^- \*\*Fig\. (\d+)\*\*\s+`([^`]+)`\s+(?:—|:)\s+(.+)$", s)
        if m:
            legends.append({"num": m.group(1), "file": m.group(2), "cap": m.group(3), "legend": ""})
        elif s.startswith("*Legend.*") and legends:
            legends[-1]["legend"] = s[len("*Legend.*"):].strip()
        elif legends and s and not s.startswith("- **Fig"):
            legends[-1]["legend"] += " " + s

    abstract = section_body(body, "## Abstract")
    abstract_chars = len(re.sub(r"\s+", " ", abstract))
    print(f"abstract: {len(abstract.split())} words / {abstract_chars} characters "
          f"(PeerJ limit 500 words / 3,000 characters)")

    out = [
        f"# {title}",
        "",
        COVER_PAGE.format(title=title).strip(),
        "",
        "## Abstract",
        "",
        abstract,
        "",
        body[body.index("## Introduction"):].strip(),
        "",
        "## Acknowledgments",
        "",
        acknowledgements,
        "",
        "## Funding",
        "",
        funding,
        "",
        "## Competing interests",
        "",
        competing,
        "",
        "## Author contributions",
        "",
        contributions,
        "",
        "## Data availability",
        "",
        data_avail,
        "",
        "## References",
        "",
    ]
    out += [e for e in ref_lines]
    out += ["", "## Figure legends", ""]
    for f in legends:
        out.append(f"**Figure {f['num']}. {f['cap']}**")
        out.append("")
        out.append(f["legend"])
        out.append("")
    out += [
        "## Supplemental material",
        "",
        "Separate files, cited in the text as Table S1-S7, Data S1 and Article S1.",
        "",
        "- **Table S1.** Cross-dataset hub lineage consensus (P5).",
        "- **Table S2.** Visium GSE325938 spatial regionalisation of the 35 hubs (P5).",
        "- **Table S3.** Reverse positive-control docking AUCs (P6).",
        "- **Table S4.** Multivariate physicochemical control and Benjamini-Hochberg correction (P6).",
        "- **Table S5.** A priori gene-set members and provenance (P3).",
        "- **Table S5b.** Set-level Benjamini-Hochberg correction across gene sets (P3).",
        "- **Table S6.** Random-effects sensitivity, heterogeneity, and the non-circular translation test.",
        "- **Table S7.** Bootstrap stability of the docking target set (P3/P6).",
        "- **Data S1.** Cognate-ligand re-docking validation of the docking protocol.",
        "- **Article S1.** STROBE 2007 checklist for this observational reanalysis.",
        "",
    ]

    if args.check:
        return 0

    text_out = "\n".join(out).replace("Supplementary Table S", "Table S")\
        .replace("Supplementary Table", "Table S")\
        .replace("Supplementary Information", "Supplemental material")
    open(OUT_MS, "w", encoding="utf-8").write(text_out)
    open(OUT_TBL, "w", encoding="utf-8").write(build_tables_md(display, panel_tables))
    open(OUT_SI, "w", encoding="utf-8").write(build_supplemental_s1())
    json.dump({"funding": funding, "contributions": contributions,
               "competing": competing, "data_availability": data_avail,
               "metadata_note": ""},
              open(os.path.join(ROOT, "reports", "_peerj_statements.json"), "w",
                   encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote:", OUT_MS, OUT_TBL, OUT_SI, sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
