#!/usr/bin/env python3
"""A second witness: a reader who reads the rows from their images, with a gallery of this hand's known
outlines as the key, and who sees neither the recogniser's reading nor a transcription of the row.

The recogniser and this reader make different mistakes (notes/NOTEBOOK.md, 25 Dec 2026), so the text pass gets
both readings (config/corrector_eye.md) instead of the recogniser's alone.

  eye.py make READINGS OUT --pages 3,4,5 --gallery DIR [--known]
        A folder for the reader: sheets of five rows, the single rows, the gallery, INSTRUCTIONS.md
        (config/eye.md).  READINGS is only used for the list of rows and their kind; no reading is copied.
        With --known (never for a blind reading) pages/pNNN.txt lists the rows in order with the text of the
        rows the editors transcribed, the sheets show only the text rows still to be read, and the instructions
        say how to use the known rows (examples of the hand on the same page, and context).
  eye.py answers OUT EYE_ANSWERS...
        The reader's answers as answer files in the layout of correct.py, to score the eye alone with
        `correct.py score` / `score-pages`.  An unread outline stays in the text as ⟨?⟩ and counts as an error.
  eye.py pages PAGE_FILES OUT EYE_ANSWERS...
        The text pass's page files (correct.py make / pages) with one more line per row, `eye   : ...`.
"""
import argparse, glob, json, os, re, shutil, sys, types

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from correct import CONTEXT_ONLY, load_answers

KNOWN = """
## Rows that are already transcribed
`pages/pNNN.txt` lists the rows of each page in order.  A row marked `known :` was transcribed by the editors of
the notes: its text is given and it is certain.  A row marked `READ` is one of yours; `formula` and `other` rows
hold no text.  Use the known rows in two ways.  They are the context: your rows stand between them and continue
their sentences.  And their images (in `rows/`, not on the sheets) show how this writer writes exactly these
words on this very page: they are the best gallery you have.  Do not list known rows in your answer.
"""


def eye_text(v):
    return (v.get("reading") or "").strip() if isinstance(v, dict) else ""


def make(a):
    import look_again
    pages = [int(x) for x in a.pages.split(",")]
    args = types.SimpleNamespace(stage1=[], out=a.out, per_sheet=a.per_sheet, gallery=a.gallery, crops=getattr(a, "crops", None))
    look_again.build(args, pages, a.readings, a.known)
    shutil.rmtree(f"{a.out}/pages")                 # they hold the recogniser's readings: not for this reader
    text = open(f"{ROOT}/config/eye.md", encoding="utf-8").read()
    if a.gallery:
        n = len(json.load(open(f"{a.gallery}/index.json", encoding="utf-8")))
        text = re.sub(r"\d+ spellings", f"{n} spellings", text)
    else:                                           # no labelled outline of this hand at all
        i, j = text.index("- `gallery/`:"), text.index("\n## How the script works")
        text = text[:i] + ("There are **no labelled examples of this hand**: you have the rules of the script below and what the pages\n"
                           "themselves teach you (a word that returns, a sentence that settles a word).\n") + text[j:]
        for old, new in (("are worth learning first from\n   the gallery: they are most", "are worth settling first:\n   they are most"),
                         ("So a gallery outline with the same beginning is useful evidence", "So an outline you have already read with the same beginning is useful evidence")):
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        assert "gallery" not in text
    if a.known:
        os.makedirs(f"{a.out}/pages")
        for p in pages:
            d = json.load(open(f"{a.readings}/p{p:03d}.json", encoding="utf-8"))
            out = [f"PAGE {p:03d}", ""]
            for l in d["lines"]:
                li, spec = int(l["line"]), l.get("spec")
                if spec == "T" and (l.get("text") or "").strip():
                    out.append(f"row {li:02d}  known : {l['text']}")
                elif spec in CONTEXT_ONLY:
                    out.append(f"row {li:02d}  {CONTEXT_ONLY[spec].strip()}")
                else:
                    out.append(f"row {li:02d}  READ")
            open(f"{a.out}/pages/p{p:03d}.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
        text = text.replace("\n## How the script works", KNOWN + "\n## How the script works")
        text = text.replace("Every row on the sheets gets an entry.", "Every row on the sheets (the rows marked `READ`) gets an entry.")
    open(f"{a.out}/INSTRUCTIONS.md", "w", encoding="utf-8").write(text)
    print("no reading of the recogniser is in the folder:", not os.path.exists(f"{a.out}/pages") or a.known)


def answers(a):
    os.makedirs(a.out, exist_ok=True)
    n = gaps = 0
    for d in a.eye:
        for f in sorted(glob.glob(f"{d}/p*.json")):
            j = json.load(open(f, encoding="utf-8")); p = int(j["page"])
            rows = {}
            for k, v in j["rows"].items():
                t = re.sub(r"⟨[^⟩]*⟩", "⟨?⟩", eye_text(v)) or "⟨?⟩"
                gaps += t.count("⟨?⟩"); n += 1
                rows[f"{int(k):02d}"] = {"strict": t, "best": t, "changes": []}
            json.dump({"page": p, "rows": rows}, open(f"{a.out}/p{p:03d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{n} rows, {gaps} outlines left open ->", a.out)


def with_eye(page_text, eye_rows):
    """A page file of the text pass with the line `eye   : ...` after `raw` in every row the eye reader read.
    eye_rows: {row number: reading}.  Returns (text, rows with a reading of the recogniser, rows with an eye line)."""
    out, row, n, m = [], None, 0, 0
    for line in page_text.split("\n"):
        mm = re.match(r"row (\d+)", line)
        if mm:
            row = int(mm.group(1))
        out.append(line)
        if line.startswith("  raw   :"):
            n += 1
            if eye_rows.get(row):
                out.append(f"  eye   : {eye_rows[row]}"); m += 1
    return "\n".join(out), n, m


def pages(a):
    ans, bad = load_answers(a.eye)
    assert not bad, "unreadable eye answer files"
    os.makedirs(a.out, exist_ok=True)
    n = m = 0
    files = sorted(glob.glob(f"{a.page_files}/p*.txt"))
    for f in files:
        p = int(re.search(r"p(\d+)\.txt$", f).group(1))
        if a.pages != "all" and p not in {int(x) for x in a.pages.split(",")}:
            continue
        text, dn, dm = with_eye(open(f, encoding="utf-8").read(), {r: eye_text(v) for (pg, r), v in ans.items() if pg == p})
        open(f"{a.out}/p{p:03d}.txt", "w", encoding="utf-8").write(text)
        n += dn; m += dm
    print(f"{n} rows with a reading of the recogniser, {m} of them with an eye line ->", a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("make"); s.add_argument("readings"); s.add_argument("out"); s.add_argument("--pages", required=True)
    s.add_argument("--gallery"); s.add_argument("--per-sheet", type=int, default=5); s.add_argument("--known", action="store_true")
    s.add_argument("--crops", help="folder with the row crops pNNN/lLL.jpg (default: data/linecrops); for pages read by pipeline.py: OUT/passes/linecrops")
    s = sub.add_parser("answers"); s.add_argument("out"); s.add_argument("eye", nargs="+")
    s = sub.add_parser("pages"); s.add_argument("page_files"); s.add_argument("out"); s.add_argument("eye", nargs="+"); s.add_argument("--pages", default="all")
    a = ap.parse_args()
    {"make": make, "answers": answers, "pages": pages}[a.cmd](a)
