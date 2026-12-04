# -*- coding: utf-8 -*-
"""Convert the PLOS-line manuscript into Korean Journal of Pain (KJP) form.

Why this source
---------------
The PLOS manuscript already uses numeric citations and a numbered reference
list in citation order, which is closer to KJP than the PeerJ author-year
build.  Going PLOS -> KJP avoids re-deriving author-year pairs.

What this script changes (mechanical only; no scientific content is edited
except the abstract, which has a hard 250-word limit):
  * Unicode superscript citation markers -> square brackets at the end of the
    word, renumbered by first appearance        ("cost¹"  -> "cost[1]")
  * Reference list -> KJP/NLM style            ("Macrae, W. A. ... *Br J
    Anaesth* **101**, 77-86 (2008). doi" -> "Macrae WA. ... Br J Anaesth
    2008; 101: 77-86.")
  * Section order -> Title, Abstract, Introduction, Materials and Methods,
    Results, Discussion, Acknowledgments, References, Figure legends
    (KJP puts Methods before Results, and folds the conclusion into the
    Discussion)
  * Author Summary and the PLOS metadata block are dropped (KJP has neither)
  * Abstract rewritten to <=250 words with Background/Methods/Results/
    Conclusions subtitles, as KJP requires

What it does NOT change: any number, claim, table or figure.
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "reports", "MVP_PLOSONE_submission.md")
OUT = os.path.join(ROOT, "reports", "MVP_KJP_submission.md")

SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
       "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
SUP_CHARS = "".join(SUP)

AFFILIATION = ("The Second Affiliated Hospital of Fujian University of Traditional Chinese "
               "Medicine, No. 282 Wusi Road, Gulou District, Fuzhou, Fujian 350003, China")
PHONE = "+86-186-5036-8183"

# Superscripts that are exponents, not citations.  Protected before scanning.
POWERS = ["I²", "R²", "χ²", "τ²", "w²", "w_i²", "w_i⁴", "w_i²"]

# A superscript digit immediately after one of these characters is an exponent
# or a chemical label, never a citation: 10⁻⁴, Φ⁻¹, α²A, Σw_i⁴.  Without this
# the converter rewrites them as "[4]", "[1]" and "[2]" (observed in v0.1).
EXPONENT_PREFIX = "⁻^αβγδΣτΦχ"

JOURNAL_ABBREV = {
    "Acta Pharmacologica Sinica": "Acta Pharmacol Sin",
    "Anesthesiology": "Anesthesiology",
    "Biology Methods and Protocols": "Biol Methods Protoc",
    "British Journal of Anaesthesia": "Br J Anaesth",
    "British Journal of Pharmacology": "Br J Pharmacol",
    "Cell": "Cell",
    "Cell Reports": "Cell Rep",
    "Cleveland Clinic Journal of Medicine": "Cleve Clin J Med",
    "Communications Biology": "Commun Biol",
    "EClinicalMedicine": "EClinicalMedicine",
    "Heliyon": "Heliyon",
    "International Journal of Neuroscience": "Int J Neurosci",
    "Journal of Cellular and Molecular Medicine": "J Cell Mol Med",
    "Journal of Medical Genetics": "J Med Genet",
    "Journal of Medicinal Chemistry": "J Med Chem",
    "Journal of Neuroinflammation": "J Neuroinflammation",
    "Journal of Pain": "J Pain",
    "Journal of Pain Research": "J Pain Res",
    "Molecular Pain": "Mol Pain",
    "Nature": "Nature",
    "Nature Communications": "Nat Commun",
    "Nature Neuroscience": "Nat Neurosci",
    "Nature Reviews Drug Discovery": "Nat Rev Drug Discov",
    "Nature Reviews Neuroscience": "Nat Rev Neurosci",
    "Neuron": "Neuron",
    "Neuroscience Letters": "Neurosci Lett",
    "Pain": "Pain",
    "Proceedings of the National Academy of Sciences of the United States of America":
        "Proc Natl Acad Sci U S A",
    "Science Advances": "Sci Adv",
    "Scientific Data": "Sci Data",
}

ABSTRACT = """**Background:** Chronic postsurgical pain affects 10-50% of surgical patients, yet dorsal root ganglion (DRG)-centred nerve-injury targets and their spinal-cord localisation remain incompletely defined.

**Methods:** We reanalysed 12 GEO accessions (five transcriptomic studies across six contrasts, plus seven single-cell, spatial, miRNA and human-plasma layers) and treated the incision arm as a held-out translation test. Analyses comprised Stouffer meta-analysis with real-sample-size weighting, set-level Benjamini-Hochberg gene-set tests, leakage-controlled dual-machine-learning hub identification (leave-one-dataset-out), and a prospectively specified 3,085-drug docking screen with reverse positive controls.

**Results:** Under fixed effects we identified a 2,750-gene core, of which 508 (18.5%) persisted under random effects (core median I² 48.0%; whole-gene 41.8%). Gene-set tests recapitulated a neuroimmune-complement and DAM-like programme with mitochondrial OXPHOS downregulation, surviving set-level correction under both models (q = 0.0022 each). The nerve-injury signature did not predict the incision arm (43.3% vs 47.1% background; permutation p <= 0.0002). Spatial mapping placed 17 of 33 hubs in the dorsal horn; the human blood miRNA layer was negative (p = 0.51). Full-library docking found no drug clearing both enrichment filters (ADRA2A 0.618 to 0.532, p = 0.118); ion channels were undockable.

**Conclusions:** The axis is a nerve-injury-associated, heterogeneity-sensitive response that this meta-analysis does not establish as CPSP-specific. We report the negative human layer and docking screen as a methodological boundary rather than a false lead."""

KEYWORDS = ("Chronic Pain; Neuropathic Pain; Ganglia, Spinal; Transcriptome; "
            "Drug Repositioning; Single-Cell Gene Expression Analysis.")


def wc(s: str) -> int:
    s = re.sub(r"[*_`#]", "", s)
    return len(re.findall(r"\b[\w'’\-]+\b", s))


# --------------------------------------------------------------------------- #
# references
# --------------------------------------------------------------------------- #
def split_authors(prefix: str) -> tuple[str, str]:
    """Return (author_string, title) from 'Surname, I. I., Surname, I. I. Title'."""
    m = re.search(r"\bet al\.", prefix)
    if m:
        return prefix[:m.end()].strip(), prefix[m.end():].strip()
    # Otherwise the author list ends at the first '. ' whose next token is not
    # a bare initial ("W. A." keeps going, "A. Chronic" stops).
    for m in re.finditer(r"\.\s+", prefix):
        nxt = prefix[m.end():].split(" ")[0]
        if re.fullmatch(r"[A-Z]\.?", nxt) or nxt in {"&", "and"}:
            continue
        return prefix[:m.start() + 1].strip(), prefix[m.end():].strip()
    raise ValueError(f"cannot split authors/title: {prefix[:80]!r}")


def norm_authors(raw: str) -> str:
    """'Pokhilko, A., Nash, A. & Cader, M. Z.' -> 'Pokhilko A, Nash A, Cader MZ'."""
    had_etal = "et al" in raw
    raw = raw.replace("&", ",").replace(" et al.", "").replace(" et al", "")
    pairs = re.findall(r"([A-Z][A-Za-z'’\-]+(?:\s[A-Z][A-Za-z'’\-]+)?),\s*((?:[A-Z]\.\s*)+)", raw)
    if not pairs:
        raise ValueError(f"no author pairs parsed from {raw!r}")
    names = [f"{sur} {init.replace('.', '').replace(' ', '')}" for sur, init in pairs]
    if len(names) > 6:
        return ", ".join(names[:6]) + ", et al"
    if had_etal:
        return ", ".join(names) + ", et al"
    return ", ".join(names)


UNMAPPED: list[str] = []

REF_RE = re.compile(
    r"\*(?P<journal>[^*]+)\*\s*\*\*(?P<vol>[^*]+)\*\*,\s*(?P<pages>[^()]+?)\s*\((?P<year>\d{4})\)"
)


def convert_reference(line: str) -> str:
    m = REF_RE.search(line)
    if not m:
        raise ValueError(f"unparsed reference: {line[:120]!r}")
    prefix = re.sub(r"^\d+\.\s*", "", line[:m.start()].strip())
    authors, title = split_authors(prefix)
    raw_journal = m.group("journal").strip()
    jour = JOURNAL_ABBREV.get(raw_journal)
    if jour is None:  # keep the full title rather than guess an abbreviation
        jour = raw_journal
        UNMAPPED.append(raw_journal)
    title = title.rstrip(".")
    pages = m.group("pages").strip().replace("–", "-").replace(" ", "")
    vol = m.group("vol").strip()
    return (f"{norm_authors(authors)}. {title}. {jour} {m.group('year')}; "
            f"{vol}: {pages}.")


# --------------------------------------------------------------------------- #
# main conversion
# --------------------------------------------------------------------------- #
def sections(md: str) -> dict[str, str]:
    """Split on level-2 headings; keys are heading text."""
    out, cur, buf = {}, None, []
    for line in md.split("\n"):
        if line.startswith("## "):
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            cur, buf = line[3:].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out


def main() -> int:
    md = open(SRC, encoding="utf-8").read()
    sec = sections(md)

    # --- protect exponents so they are not read as citation markers ----------
    body_keys = ["Introduction", "Materials and Methods", "Methods", "Results",
                 "Discussion", "Conclusions"]
    text = "\n\n".join(f"## {k}\n{sec[k]}" for k in body_keys if k in sec)
    guards = {}
    for i, tok in enumerate(sorted(set(POWERS), key=len, reverse=True)):
        if tok in text:
            ph = f"<<POW{i}>>"
            guards[ph] = tok
            text = text.replace(tok, ph)

    # --- renumber citations by first appearance ------------------------------
    run_re = re.compile(f"[{SUP_CHARS}]+(?:[,–\\-][{SUP_CHARS}]+)*")
    mapping: dict[str, str] = {}
    order: list[str] = []

    def convert_run(m):
        # exponent or chemical label, not a citation: leave the glyphs alone
        if m.start() > 0 and text[m.start() - 1] in EXPONENT_PREFIX:
            return m.group(0)
        digits = "".join(SUP.get(c, "") for c in m.group(0))
        parts = re.split(r"[,–\-]", "".join(SUP.get(c, c) if c in SUP else c
                                            for c in m.group(0)))
        nums = [p for p in parts if p]
        out = []
        for n in nums:
            if n not in mapping:
                mapping[n] = str(len(mapping) + 1)
                order.append(n)
            out.append(mapping[n])
        return "[" + ",".join(out) + "]"

    text = run_re.sub(convert_run, text)
    for ph, tok in guards.items():
        text = text.replace(ph, tok)

    if not mapping:
        print("no citations found - abort")
        return 1
    if len(mapping) != 40:
        print(f"expected 40 distinct citations, got {len(mapping)}: {sorted(mapping, key=int)}")

    # --- references, renumbered into first-appearance order ------------------
    ref_lines = [l.strip() for l in sec["References"].split("\n") if re.match(r"^\d+\.\s", l.strip())]
    old = {}
    for line in ref_lines:
        n = re.match(r"^(\d+)\.", line).group(1)
        old[n] = line
    new_refs = []
    for i, old_n in enumerate(order, start=1):
        new_refs.append(f"{i}. {convert_reference(old[old_n])}")

    # --- assemble in KJP order (from the CONVERTED body, not the original) ---
    new_sec = sections(text)
    title = re.search(r"^# (.+)$", md, re.M).group(1).strip()
    title_block = (
        f"# {title}\n\n"
        "**Yongxin Yang**¹\n\n"
        f"¹ {AFFILIATION}\n\n"
        "**Corresponding author:** Yongxin Yang, "
        f"{AFFILIATION}. Tel: {PHONE}. ORCID 0009-0004-9698-6552. "
        "Email: 960856791@qq.com"
    )

    out = [title_block, "", "## Abstract", "", ABSTRACT, "",
           f"**Key Words:** {KEYWORDS}", "",
           "## Introduction", new_sec["Introduction"], "",
           "## Materials and Methods",
           new_sec.get("Materials and Methods", new_sec.get("Methods", "")), "",
           "## Results", new_sec["Results"], "",
           "## Discussion", new_sec["Discussion"], ""]
    if "Conclusions" in new_sec:
        out += ["### Conclusion", new_sec["Conclusions"], ""]
    out += ["## Acknowledgments", sec.get("Acknowledgements", "").strip(), ""]
    for extra in ("Funding", "Conflict of interest", "Data availability",
                  "Author contributions"):
        if extra in sec:
            out += [f"### {extra}", sec[extra], ""]
    out += ["## References", "", "\n\n".join(new_refs), ""]

    text_out = "\n".join(out)
    # KJP: no author summary, no metadata block, no PLOS wording
    # PLOS vocabulary -> KJP vocabulary (KJP lists "Appendices", never
    # "Supporting/Supplementary Information")
    text_out = (text_out.replace("Supporting Information", "Appendix")
                         .replace("Supplementary Table", "Appendix Table")
                         .replace("Supplementary Fig", "Appendix Fig"))

    open(OUT, "w", encoding="utf-8").write(text_out)

    print(f"wrote {OUT}")
    print(f"citations: {len(mapping)} distinct, max number {max(int(v) for v in mapping.values())}")
    print(f"references: {len(new_refs)}")
    if UNMAPPED:
        print("journals left unabbreviated:", sorted(set(UNMAPPED)))
    print(f"abstract words: {wc(ABSTRACT)} (limit 250)")

    # --- editorial compression, applied last and audited --------------------
    # Conversion preserves every sentence, which leaves the body at ~12,000
    # words against an 8,000-word limit.  The compression pass is a separate,
    # number-audited step so that prose can be cut without losing evidence.
    if os.environ.get("KJP_SKIP_COMPRESS"):
        print("[skip] compression disabled by KJP_SKIP_COMPRESS")
        return 0
    import compress_kjp_body
    rc = compress_kjp_body.main()
    return rc


if __name__ == "__main__":
    sys.exit(main())
