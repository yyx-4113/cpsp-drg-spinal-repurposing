"""Fill the KJP copyright transfer agreement from the journal's own template.

The journal supplies `Copyright_form.docx` as a blank form with one label
paragraph followed by one empty paragraph per field. We keep the template's
formatting byte-for-byte and only write into those empty paragraphs, so the
result is the journal's document rather than a re-typeset lookalike.

The signature line is deliberately left blank: it has to be signed by hand.
"""
import os
import shutil

import docx

SRC = os.path.join("tmp_kjp", "copyright.docx")
OUT = os.path.join("KJP_submission_v0.1", "Copyright Transfer Agreement.docx")

TITLE = ("Conserved nerve-injury-associated transcriptional response of the "
         "dorsal root ganglion: spinal-cord localisation and an honest "
         "repurposing null")
AUTHOR = "Yongxin Yang"


def fill(par, value):
    """Write `value` into the empty paragraph that follows a form label."""
    if par.runs:
        par.runs[0].text = value
        for extra in par.runs[1:]:
            extra.text = ""
    else:
        par.add_run(value)


def main():
    shutil.copyfile(SRC, OUT)
    d = docx.Document(OUT)

    # Locate the labels rather than trusting fixed indices: the journal may
    # reissue the template with a different paragraph count.
    labels = {}
    for i, p in enumerate(d.paragraphs):
        key = p.text.strip().rstrip(":")
        if key in ("Title of Manuscript", "Author(s)",
                   "Corresponding Author\u2019s Printed Name"):
            labels[key] = i
    missing = {"Title of Manuscript", "Author(s)",
               "Corresponding Author\u2019s Printed Name"} - set(labels)
    assert not missing, f"template changed, missing labels: {missing}"

    fill(d.paragraphs[labels["Title of Manuscript"] + 1], TITLE)
    fill(d.paragraphs[labels["Author(s)"] + 1], AUTHOR)
    fill(d.paragraphs[labels["Corresponding Author\u2019s Printed Name"] + 1], AUTHOR)
    # Signature and Date stay blank on purpose.

    d.core_properties.author = "Yongxin Yang"
    d.save(OUT)

    txt = "\n".join(p.text for p in d.paragraphs)
    assert TITLE in txt and AUTHOR in txt
    print(f"filled: {OUT}")
    print(f"  title   : {TITLE[:60]}...")
    print(f"  author  : {AUTHOR}")
    print("  signature: left blank (hand sign) | date: left blank")


if __name__ == "__main__":
    main()
