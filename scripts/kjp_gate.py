# -*- coding: utf-8 -*-
"""Pre-submission gate for the Korean Journal of Pain pack.

Each check prints PASS / FAIL / WARN.  Expectations are derived from the
artefacts (the .docx, the .md, the .tif files) rather than hard-coded, so a
rebuild cannot be "passed" by a stale expected string.

A FAIL here is not a build error - the pack builds fine.  It means the pack
does not yet satisfy a documented KJP requirement, and the fix is an author
decision (e.g. cutting 4,000 words), not a script change.
"""
from __future__ import annotations

import os
import re
import sys

from docx import Document
from docx.shared import Cm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "KJP_submission_v0.1")
MS = os.path.join(PACK, "Manuscript.docx")
MD = os.path.join(ROOT, "reports", "MVP_KJP_submission.md")

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

results: list[tuple[str, str, str]] = []


def chk(status: str, name: str, detail: str = "") -> None:
    results.append((status, name, detail))


def words(s: str) -> int:
    return len(re.findall(r"\b[\w'’\-]+\b", s))


def main() -> int:
    doc = Document(MS)
    sec = doc.sections[0]
    md = open(MD, encoding="utf-8").read()

    # ---- page geometry ----------------------------------------------------
    w, h = sec.page_width.cm, sec.page_height.cm
    letter = abs(w - 21.59) < 0.1 and abs(h - 27.94) < 0.1
    a4 = abs(w - 21.0) < 0.1 and abs(h - 29.7) < 0.1
    chk("PASS" if (letter or a4) else "FAIL", "page size",
        f"{w:.2f} x {h:.2f} cm ({'US Letter' if letter else 'A4' if a4 else 'other'})")

    for side, val, target in (("left", sec.left_margin.cm, 2.0), ("right", sec.right_margin.cm, 2.0),
                              ("top", sec.top_margin.cm, 3.0), ("bottom", sec.bottom_margin.cm, 3.0)):
        chk("PASS" if abs(val - target) < 0.15 else "FAIL", f"margin {side}",
            f"{val:.2f} cm (target {target})")

    # ---- typography -------------------------------------------------------
    normal = doc.styles["Normal"]
    chk("PASS" if normal.font.name == "Times New Roman" else "WARN", "body font",
        str(normal.font.name))
    size = normal.font.size.pt
    chk("PASS" if size >= 10 else "FAIL", "font size", f"{size} pt (KJP: >=10)")
    ls = normal.paragraph_format.line_spacing
    chk("PASS" if ls and abs(float(ls) - 2.0) < 0.01 else "FAIL", "double spacing", str(ls))

    # ---- line numbers / page numbers -------------------------------------
    ln = sec._sectPr.findall(f"{W}lnNumType")
    chk("PASS" if ln else "FAIL", "line numbers", f"{len(ln)} lnNumType element(s)")
    footer_xml = sec.footer.paragraphs[0]._p.xml if sec.footer.paragraphs else ""
    chk("PASS" if "PAGE" in footer_xml else "FAIL", "page number field",
        "PAGE field in footer" if "PAGE" in footer_xml else "absent")

    # The title and the abstract share page 1 (KJP template), so the abstract is
    # required to exist but is not required to start a new page.
    want = ["Introduction", "Materials and Methods", "Results",
            "Discussion", "Acknowledgments", "References", "Figure legends"]
    found = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if t in want and p.paragraph_format.page_break_before:
            found.append(t)
    chk("PASS" if found == want else "FAIL", "section order (Title+Abstract on page 1)",
        " -> ".join(found) if found else "none with page break")
    missing = [x for x in want if x not in found]
    if missing:
        chk("FAIL", "missing sections", ", ".join(missing))
    order = [p.text.strip() for p in doc.paragraphs
             if p.text.strip() in ("Abstract", "Introduction")]
    chk("PASS" if order[:2] == ["Abstract", "Introduction"] else "FAIL",
        "abstract precedes introduction", " -> ".join(order[:2]) or "absent")

    # The KJP template puts these after the acknowledgments; they run on
    # continuously, so they carry no page break of their own.
    back = ["Conflict of interest", "Funding", "Declaration of generative AI use",
            "Data availability", "Author contributions"]
    heads = [p.text.strip() for p in doc.paragraphs]
    absent = [b for b in back if b not in heads]
    chk("PASS" if not absent else "FAIL", "back-matter sections", ", ".join(absent) or "all 5 present")
    chk("PASS" if "Conclusion" not in heads else "FAIL",
        "no standalone Conclusion heading",
        "merged into the Discussion" if "Conclusion" not in heads else "still a separate section")

    # ---- blinding (KJP reviews double-blind) ------------------------------
    body = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    full = "\n".join(body)
    leaks = [k for k in ("Yongxin", "960856791", "0009-0004-9698-6552",
                         "Fujian", "Wusi Road", "Corresponding author", "Running title")
             if k in full]
    chk("PASS" if not leaks else "FAIL", "manuscript is blinded", str(leaks or "no author identifiers"))
    chk("PASS" if "Yongxin" not in (doc.core_properties.author or "") else "FAIL",
        "document properties anonymised", repr(doc.core_properties.author))

    # ---- title page (separate file) ---------------------------------------
    tp_path = os.path.join(PACK, "Title Page.docx")
    if os.path.exists(tp_path):
        tp = Document(tp_path)
        tp_text = "\n".join(p.text for p in tp.paragraphs)
        fields = {"name": "Yongxin Yang", "affiliation": "Fujian University",
                  "zip": "350003", "email": "@", "tel": "+86", "fax": "Fax",
                  "orcid": "0009-0004-9698-6552"}
        absent_f = [k for k, v in fields.items() if v not in tp_text]
        chk("PASS" if not absent_f else "FAIL", "title page fields", ", ".join(absent_f) or
            "name/affiliation/zip/email/tel/fax/ORCID all present")
        m = re.search(r"Running Title:\s*(.+)", tp_text)
        if m:
            rt = m.group(1).strip()
            chk("PASS" if len(rt) <= 45 else "FAIL", "running title length",
                f"{len(rt)} chars (limit 45)")
        else:
            chk("FAIL", "running title", "absent from title page")
        chk("PASS" if "<<TODO" not in tp_text else "FAIL", "no unfilled placeholder",
            "clean" if "<<TODO" not in tp_text else "placeholder left")
    else:
        chk("FAIL", "title page file", "Title Page.docx missing")

    # ---- abstract ---------------------------------------------------------
    try:
        a_i = next(i for i, b in enumerate(body) if b == "Abstract")
        i_i = next(i for i, b in enumerate(body) if b == "Introduction")
    except StopIteration:
        a_i = i_i = 0
    abstract = " ".join(body[a_i + 1:i_i])
    aw = words(abstract)
    chk("PASS" if aw <= 250 else "FAIL", "abstract word count", f"{aw} (limit 250)")
    subs = [s for s in ("Background:", "Methods:", "Results:", "Conclusions:")
            if s in abstract]
    chk("PASS" if len(subs) == 4 else "FAIL", "abstract subtitles",
        f"{len(subs)}/4: {', '.join(s.rstrip(':') for s in subs)}")
    chk("PASS" if "[" not in abstract else "FAIL", "abstract has no citations",
        "no brackets" if "[" not in abstract else "contains a citation marker")

    kw = [b for b in body if b.startswith("Key Words:")]
    if kw:
        terms = [t.strip() for t in kw[0].split(":", 1)[1].split(";") if t.strip()]
        chk("PASS" if len(terms) >= 6 else "FAIL", "key word count",
            f"{len(terms)} terms (KJP: >=6)")
        chk("PASS" if terms[-1].endswith(".") else "FAIL", "key words end with period",
            repr(terms[-1][-1]))
    else:
        chk("FAIL", "key words", "absent")

    # ---- references and citations ----------------------------------------
    ref_sec = md.split("## References", 1)[1] if "## References" in md else ""
    nums = [int(m.group(1)) for m in re.finditer(r"^(\d+)\.\s", ref_sec, re.M)]
    chk("PASS" if nums == list(range(1, len(nums) + 1)) else "FAIL",
        "reference numbering", f"{len(nums)} refs, consecutive={nums == list(range(1, len(nums)+1))}")
    chk("PASS" if len(nums) <= 150 else "FAIL", "reference count (meta-analysis limit 150)",
        str(len(nums)))

    cited = set()
    for m in re.finditer(r"\[(\d+(?:,\d+)*)\]", md.split("## References")[0]):
        cited.update(int(x) for x in m.group(1).split(","))
    chk("PASS" if cited and max(cited) <= len(nums) else "FAIL", "citation numbers in range",
        f"max cited {max(cited) if cited else 0} vs {len(nums)} refs")
    uncited = sorted(set(nums) - cited)
    chk("PASS" if not uncited else "FAIL", "every reference cited", str(uncited[:10]))

    ref_style = sum(1 for line in ref_sec.split("\n")
                    if re.match(r"^\d+\.\s", line.strip()) and re.search(r"\d{4}; \d+:", line))
    chk("PASS" if ref_style == len(nums) else "WARN", "reference style (year; volume: pages)",
        f"{ref_style}/{len(nums)} in KJP form")

    # ---- residue of the previous venue -----------------------------------
    residue = {k: md.count(k) for k in
               ("Supporting Information", "Supplementary", "PLOS", "PeerJ", "Fig. S", "Data S1")
               if md.count(k)}
    chk("PASS" if not residue else "FAIL", "no previous-venue residue", str(residue or "none"))

    # ---- word limit -------------------------------------------------------
    main_txt = []
    grab = False
    for b in body:
        if b == "Introduction":
            grab = True
            continue
        if b in ("Acknowledgments", "References", "Figure legends"):
            grab = False
        if grab:
            main_txt.append(b)
    mw = words(" ".join(main_txt))
    chk("PASS" if mw <= 8000 else "FAIL", "main text word limit (meta-analysis 8000)",
        f"{mw} words ({8000 - mw} under limit)" if mw <= 8000
        else f"{mw} words ({mw - 8000} over limit)")

    # ---- display items ----------------------------------------------------
    figs = sorted(f for f in os.listdir(PACK) if f.lower().endswith((".tif", ".tiff", ".jpg")))
    chk("PASS" if len(figs) == 5 else "FAIL", "figure files", f"{len(figs)} files")
    from PIL import Image
    bad = []
    for f in figs:
        im = Image.open(os.path.join(PACK, f))
        dpi = im.info.get("dpi", (0, 0))[0]
        if min(im.size) < 900 or max(im.size) > 3000 or dpi < 300:
            bad.append(f"{f}:{im.size}@{dpi:.0f}dpi")
    chk("PASS" if not bad else "FAIL", "figure resolution/size", str(bad or "all >=300 dpi, 900-3000 px"))

    # KJP wants the tables inside the article, one per sheet - not as separate
    # files.  An earlier version of this gate asserted the opposite, which was a
    # misreading of "separate sheet" as "separate file".
    standalone = sorted(f for f in os.listdir(PACK) if re.match(r"^Table \d\.docx$", f))
    chk("PASS" if not standalone else "FAIL", "no standalone table files",
        str(standalone) if standalone else "tables live in the manuscript")

    caps = [p for p in doc.paragraphs if re.match(r"^Table \d\.", p.text.strip())]
    chk("PASS" if len(caps) == 4 else "FAIL", "tables embedded in manuscript",
        f"{len(caps)} caption(s) found, expected 4")
    nobreak = [p.text.strip()[:24] for p in caps if not p.paragraph_format.page_break_before]
    chk("PASS" if caps and not nobreak else "FAIL", "each table starts a new sheet",
        str(nobreak) if nobreak else f"{len(caps)}/{len(caps)} on their own page")

    total = len(figs) + len(caps)
    chk("PASS" if total <= 10 else "FAIL", "display item count (limit 10)", str(total))

    # KJP wants the author names hidden in the figures too, not only in the
    # text; a TIFF written by an imaging or plotting tool can carry them in its
    # tags while looking anonymous on screen.
    metatags = {315: "Artist", 305: "Software", 33432: "Copyright"}
    tagged = []
    for f in figs:
        im = Image.open(os.path.join(PACK, f))
        tags = getattr(im, "tag_v2", {}) or {}
        leaked = [n for k, n in metatags.items() if k in tags]
        if leaked:
            tagged.append(f"{f}:{','.join(leaked)}")
    chk("PASS" if not tagged else "FAIL", "figure metadata carries no author",
        str(tagged) if tagged else "no Artist/Software/Copyright tags")

    # ---- copyright transfer agreement ------------------------------------
    cta = os.path.join(PACK, "Copyright Transfer Agreement.docx")
    if os.path.exists(cta):
        cd = Document(cta)
        ct = [p.text.strip() for p in cd.paragraphs]
        cfull = "\n".join(ct)
        title_text = next((p.text.strip() for p in doc.paragraphs if p.text.strip()), "")
        title_ok = title_text in cfull
        author_ok = "Yongxin Yang" in cfull
        blank_sig = True
        for i, t in enumerate(ct):
            if t == "Signature:" and i + 1 < len(ct) and ct[i + 1].strip():
                blank_sig = False
        chk("PASS" if title_ok and author_ok else "FAIL", "copyright form pre-filled",
            f"title={title_ok} author={author_ok}")
        chk("PASS" if blank_sig else "WARN", "copyright signature left for hand signing",
            "blank" if blank_sig else "already filled - verify it is the author's own")
    else:
        chk("FAIL", "copyright form", "absent - KJP requires a signed transfer agreement")

    # ---- archived supplement ---------------------------------------------
    # KJP has no "supplemental file" category, so the supporting tables live in
    # the Zenodo archive and are cited by DOI.  A pointer to "Table Sx" is only
    # legitimate if the DOI is in the text and Sx is a table that archive holds.
    s_ptrs = sorted(set(re.findall(r"Table S(\d+b?)", md)), key=lambda x: (len(x), x))
    has_doi = "10.5281/zenodo.23031998" in md
    archive = {"1", "2", "3", "4", "5", "5b", "6", "7"}
    unknown = [p for p in s_ptrs if p not in archive]
    chk("PASS" if has_doi and s_ptrs and not unknown else "FAIL",
        "supplement archived and resolved",
        f"pointers {s_ptrs}, Zenodo DOI={has_doi}, outside archive={unknown}")
    n_app = len(re.findall(r"Appendix", md))
    chk("PASS" if n_app == 0 else "WARN", "no dangling Appendix pointers",
        f"{n_app} occurrence(s)" if n_app else "none")

    # ---- report -----------------------------------------------------------
    n_fail = sum(1 for s, _, _ in results if s == "FAIL")
    n_warn = sum(1 for s, _, _ in results if s == "WARN")
    for status, name, detail in results:
        print(f"{status:<4} {name:<46} {detail}")
    print(f"\n{len(results)} checks: PASS={len(results)-n_fail-n_warn} FAIL={n_fail} WARN={n_warn}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
