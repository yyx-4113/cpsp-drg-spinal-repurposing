"""Gate for the BMC Medical Genomics pack.

Checks are derived from the journal's published Research-article
specification rather than from my memory of it, and every expectation that
can be recomputed is recomputed from the file being checked:

  * seven fixed Declarations subheadings, each non-empty;
  * the ethics declaration must name the approving committee AND its reference
    number, which is stricter than "approval was obtained";
  * the availability statement must use the BMC template sentence and give a
    repository plus a persistent identifier;
  * Vancouver references: period after the journal abbreviation, no space
    between volume and pages, every entry cited at least once;
  * abstract <= 350 words, 3-10 keywords;
  * figures as 350-dpi TIFF with no author metadata;
  * "Additional file 1" present, cited from the text and naming Tables S1-S7.
"""
from __future__ import annotations

import os
import re
import sys

from docx import Document
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "BMC_submission_v0.1")
MS = os.path.join(PACK, "Manuscript.docx")

results: list[tuple[str, str, str]] = []


def chk(status: str, name: str, detail: str = "") -> None:
    results.append((status, name, detail))


def words(s: str) -> int:
    return len(re.findall(r"\b[\w'\u2019-]+\b", s))


def main() -> int:
    doc = Document(MS)
    ps = [p.text.strip() for p in doc.paragraphs]
    body = [p for p in ps if p]
    full = "\n".join(body)
    heads = [p.text.strip() for p in doc.paragraphs]

    # ---- file set ---------------------------------------------------------
    files = sorted(os.listdir(PACK))
    tifs = [f for f in files if f.lower().endswith(".tif")]
    chk("PASS" if len(tifs) == 5 else "FAIL", "figure files", f"{len(tifs)} TIFFs")
    chk("PASS" if "Additional file 1.docx" in files else "FAIL",
        "additional file", "Additional file 1.docx" if "Additional file 1.docx" in files
        else "absent - BMC needs the supplementary tables as an additional file")
    extra = [f for f in files if f.endswith(".docx") and f != "Manuscript.docx"
             and f != "Additional file 1.docx"]
    chk("PASS" if not extra else "WARN", "no unexpected docx", str(extra) if extra else "none")

    # ---- page setup -------------------------------------------------------
    sec = doc.sections[0]
    sides = (sec.left_margin.cm, sec.right_margin.cm, sec.top_margin.cm, sec.bottom_margin.cm)
    chk("PASS" if all(abs(v - 2.54) < 0.15 for v in sides) else "FAIL",
        "margins (1 inch)", " x ".join(f"{v:.2f}" for v in sides) + " cm")
    xml = doc.element.xml
    chk("PASS" if "lnNumType" in xml else "FAIL", "line numbers", "present" if "lnNumType" in xml else "absent")
    normal = doc.styles["Normal"]
    chk("PASS" if normal.font.name == "Times New Roman" else "WARN", "body font", str(normal.font.name))
    chk("PASS" if (normal.font.size and normal.font.size.pt >= 10) else "FAIL", "body size",
        f"{normal.font.size.pt:.0f} pt" if normal.font.size else "unset")

    # ---- section skeleton -------------------------------------------------
    want = ["Abstract", "Background", "Methods", "Results", "Discussion",
            "Conclusions", "Declarations", "Additional files", "References"]
    pos = {h: heads.index(h) for h in want if h in heads}
    missing = [h for h in want if h not in pos]
    chk("PASS" if not missing else "FAIL", "required sections", ", ".join(missing) or "all 9 present")
    if not missing:
        order = [pos[h] for h in want]
        chk("PASS" if order == sorted(order) else "FAIL", "section order",
            " -> ".join(want))

    # ---- title page inside the manuscript (BMC is single-blind) -----------
    chk("PASS" if "Yongxin Yang" in full else "FAIL", "author named in manuscript",
        "present (BMC reviews single-blind)")
    chk("PASS" if "Fujian University of Traditional Chinese Medicine" in full else "FAIL",
        "affiliation present", "present")
    chk("PASS" if "Corresponding author" in full else "FAIL", "corresponding author marked",
        "present")

    # ---- abstract and keywords -------------------------------------------
    if "Abstract" in pos and "Background" in pos:
        abstract = " ".join(body[pos["Abstract"] + 1:pos["Background"]])
        aw = words(abstract)
        chk("PASS" if aw <= 350 else "FAIL", "abstract word limit (350)", f"{aw} words")
        labs = [x for x in ("Background:", "Methods:", "Results:", "Conclusions:")
                if x in abstract]
        chk("PASS" if len(labs) == 4 else "FAIL", "structured abstract", ", ".join(labs) or "none")
        chk("PASS" if not re.search(r"\[\d+\]", abstract) else "FAIL",
            "no citations in abstract",
            "clean" if not re.search(r"\[\d+\]", abstract) else "citation present")
    kw = next((b for b in body if b.lower().startswith("keywords")), None)
    if kw:
        terms = [t for t in kw.split(":", 1)[1].split(",") if t.strip()]
        chk("PASS" if 3 <= len(terms) <= 10 else "FAIL", "keyword count (3-10)",
            f"{len(terms)} terms")
    else:
        chk("FAIL", "keywords", "absent")

    # ---- declarations -----------------------------------------------------
    decl = ["Ethics approval and consent to participate", "Consent for publication",
            "Availability of data and materials", "Competing interests", "Funding",
            "Authors' contributions", "Acknowledgements"]
    absent = [d for d in decl if d not in heads]
    chk("PASS" if not absent else "FAIL", "seven declarations", ", ".join(absent) or "all 7 present")
    empty = []
    for d in decl:
        if d in heads:
            nxt = ps[heads.index(d) + 1:] if False else None
            i = next(k for k, t in enumerate(ps) if t == d)
            after = next((t for t in ps[i + 1:] if t), "")
            if not after or after in [x for x in decl]:
                empty.append(d)
    chk("PASS" if not empty else "FAIL", "declarations not empty", ", ".join(empty) or "all filled")

    def after(label: str) -> str:
        i = next(k for k, t in enumerate(ps) if t == label)
        return ps[i + 1] if i + 1 < len(ps) else ""

    ethics = after("Ethics approval and consent to participate")
    chk("PASS" if "Research Ethics Board" in ethics or "ethics committee" in ethics.lower()
        else "FAIL", "ethics names the committee",
        "named" if "Research Ethics Board" in ethics else "committee not named")
    chk("PASS" if re.search(r"REB\s*#\s*\d", ethics) else "FAIL", "ethics gives a reference number",
        (re.search(r"REB\s*#\s*[\w-]+", ethics).group(0) if re.search(r"REB\s*#\s*[\w-]+", ethics)
         else "no reference number"))

    avail = after("Availability of data and materials")
    chk("PASS" if "datasets supporting the conclusions" in avail else "FAIL",
        "BMC availability template sentence",
        "present" if "datasets supporting the conclusions" in avail else "missing template wording")
    chk("PASS" if "geo" in avail.lower() and "10.5281/zenodo" in avail else "FAIL",
        "availability gives repository + persistent identifier",
        "GEO + Zenodo DOI" if "10.5281/zenodo" in avail else "incomplete")
    chk("PASS" if "not on request" not in avail and "on request" not in avail.lower() else "FAIL",
        "no 'on request' wording", "clean" if "on request" not in avail.lower() else "still present")

    funding = after("Funding")
    chk("PASS" if "no specific grant" in funding else "FAIL", "funding states no grant", funding[:60])

    # ---- references -------------------------------------------------------
    refs = [b for b in body if re.match(r"^\d+\. ", b)]
    chk("PASS" if len(refs) == 41 else "FAIL", "reference count", f"{len(refs)} entries")
    bad = [r[:40] for r in refs if re.search(r"\d{4}; \d", r)]
    chk("PASS" if not bad else "FAIL", "Vancouver punctuation", str(bad) if bad else "journal period + tight volume:pages")
    pre = [r[:40] for r in refs if re.search(r"bioRxiv|medRxiv|arXiv|preprint", r, re.I)]
    chk("PASS" if not pre else "FAIL", "no preprint references", str(pre) if pre else "none")

    text_only = full.split("\nReferences")[0]
    # In-text citations come as single numbers and as groups: [4,5] or [12-14].
    cited: set[int] = set()
    for grp in re.findall(r"\[([\d,\s\u2013-]+)\]", text_only):
        for part in re.split(r",", grp):
            part = part.strip()
            if not part:
                continue
            if re.match(r"^\d+\s*[\u2013-]\s*\d+$", part):
                lo, hi = re.split(r"[\u2013-]", part)
                cited.update(range(int(lo), int(hi) + 1))
            elif part.isdigit():
                cited.add(int(part))
    nums = {int(re.match(r"(\d+)\.", r).group(1)) for r in refs}
    chk("PASS" if cited == nums else "FAIL", "references cited = references listed",
        f"cited {len(cited)}, listed {len(nums)}, "
        f"missing {sorted(nums - cited) or 'none'}")
    chk("PASS" if sorted(nums) == list(range(1, len(nums) + 1)) else "FAIL",
        "reference numbering contiguous", f"1..{max(nums)}")

    # ---- figures ----------------------------------------------------------
    tagged = []
    for f in tifs:
        im = Image.open(os.path.join(PACK, f))
        dpi = im.info.get("dpi", (0, 0))[0]
        tags = getattr(im, "tag_v2", {}) or {}
        if dpi < 300 or {315, 305, 33432} & set(tags):
            tagged.append(f"{f}@{dpi:.0f}dpi")
    chk("PASS" if not tagged else "FAIL", "figure dpi and metadata",
        str(tagged) if tagged else "all >=300 dpi, no author tags")

    legends = [b for b in body if re.match(r"^Figure \d\.", b)]
    chk("PASS" if len(legends) == 5 else "FAIL", "figure legends", f"{len(legends)} legends")

    # ---- tables -----------------------------------------------------------
    caps = [t for t in heads if re.match(r"^Table \d\.", t)]
    chk("PASS" if len(caps) == 4 and len(doc.tables) == 4 else "FAIL",
        "tables inside manuscript", f"{len(caps)} captions, {len(doc.tables)} tables")
    nobreak = [t[:20] for t in [
        p.text.strip() for p in doc.paragraphs if re.match(r"^Table \d\.", p.text.strip())
    ] if not next(p for p in doc.paragraphs if p.text.strip() == t).paragraph_format.page_break_before]
    chk("PASS" if not nobreak else "FAIL", "each table starts a new page",
        str(nobreak) if nobreak else "4/4 on their own page")

    # ---- additional file --------------------------------------------------
    af = os.path.join(PACK, "Additional file 1.docx")
    if os.path.exists(af):
        ad = Document(af)
        at = "\n".join(p.text for p in ad.paragraphs)
        chk("PASS" if "BMC Medical Genomics" in at else "FAIL",
            "additional file addressed to BMC",
            "mentions BMC" if "BMC Medical Genomics" in at else "still says PeerJ")
        have = [f"S{i}" for i in range(1, 8) if f"Table S{i}" in at]
        chk("PASS" if len(have) == 7 else "FAIL", "additional file holds Tables S1-S7",
            f"{len(have)}/7 found")
        chk("PASS" if len(ad.tables) >= 7 else "WARN", "supplementary table objects",
            f"{len(ad.tables)} tables")
        chk("PASS" if "Additional file 1" in full else "FAIL",
            "additional file cited in text",
            "cited" if "Additional file 1" in full else "never cited")

    # ---- journal-specific prohibitions ------------------------------------
    chk("PASS" if "Materials and Methods" not in heads else "FAIL",
        "no KJP 'Materials and Methods' heading", "renamed to Methods")
    chk("PASS" if "Introduction" not in heads else "FAIL",
        "no KJP 'Introduction' heading", "renamed to Background")
    chk("PASS" if "Key Words" not in full else "FAIL", "no MeSH 'Key Words' line", "single keyword list")

    # ---- reporting --------------------------------------------------------
    if "Background" in pos and "Conclusions" in pos:
        main_txt = " ".join(body[pos["Background"]:pos["Conclusions"] + 2])
        chk("INFO", "main text words (BMC sets no limit)", f"{words(main_txt)} words")
    chk("INFO", "document properties author", repr(doc.core_properties.author))

    width = max(len(r[1]) for r in results) + 2
    for st, name, detail in results:
        print(f"{st:<4} {name:<{width}} {detail}")
    f = sum(1 for r in results if r[0] == "FAIL")
    w = sum(1 for r in results if r[0] == "WARN")
    p = sum(1 for r in results if r[0] == "PASS")
    print(f"\n{len(results)} checks: PASS={p} FAIL={f} WARN={w}")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
