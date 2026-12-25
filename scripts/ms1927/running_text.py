"""One file with the running text of every published page, in the order of the folder's page list.

    python scripts/ms1927/running_text.py edition/ms1927 [--title T]

Reads DIR/pages.json and the last section of each page file ("Running German text": the writer's order,
insertions at their place) and writes DIR/text.md: a head with the folder's note, then for each page a
heading with the writer's page number, a link to the page file and the text as it stands there, without the
passages struck out on the paper (`~~…~~` in the page files).  Nothing is read again and no word is changed;
a page whose file has no such section is named and left out.  The confidence marks of the page files are kept (`[Wort?]`, `⟨…⟩`, `¤` for a formula).
"""
from __future__ import annotations

import argparse, json, os, re

MARK = "## Running German text"


def running(path: str):
    t = open(path, encoding="utf-8").read()
    if MARK not in t:
        return None
    parts = t[t.index(MARK):].split("\n\n", 2)          # heading, the sentence that explains the order, the text
    if len(parts) != 3:
        return ""
    text = re.sub(r"~~.*?~~", " ", parts[2])                # struck-out passages stay in the page files
    text = re.sub(r"\s+([,.;:!?)“])", r"\1", re.sub(r"[ \t]+", " ", text.strip()))
    return re.sub(r"⟨…⟩(?: ⟨…⟩)+", "⟨…⟩", text)            # gaps that only a struck passage kept apart


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir"); ap.add_argument("--title", default="The 1927 notebook: running text of the pages read by the chain")
    a = ap.parse_args()
    pages = json.load(open(f"{a.dir}/pages.json"))
    note = open(f"{a.dir}/note.txt", encoding="utf-8").read().strip() if os.path.exists(f"{a.dir}/note.txt") else ""
    out = [f"# {a.title}", "", "[The pages one by one, with the rows, the layout record and the photographs](README.md)", ""]
    out += ["> " + ln if ln.strip() else ">" for ln in note.split("\n")] + [""]
    out += ["The text of each page is the last section of its page file: the writer's order by the layout record, "
            "text struck out on the paper left out (the page files have it at its place as ~~struck~~), `¤` where a formula stands that was not read, `[Wort?]` for a doubtful word, `⟨…⟩` for an unread one.  "
            "On pages that were collated against the photograph (marked in the heading) formulas are typed as read, `$…$` in LaTeX.  "
            "Page breaks are the manuscript's; a sentence often runs on across them.", ""]
    n = words = 0
    for e in pages:
        text = running(f"{a.dir}/{e['file']}")
        if text is None:
            print(f"page {e['page']}: no running text in {e['file']}")
            continue
        no = e.get("number")
        out += [f"## {'Page ' + str(no) if no is not None else 'Leaf outside the page sequence (cancelled; see the table of pages)'} ([page image {e['page']}]({e['file']}), {e['photo']}"
                + (", collated" if e.get("collated") else "") + ")", "", text or "(nothing read)", ""]
        n += 1; words += len(text.split())
    open(f"{a.dir}/text.md", "w", encoding="utf-8").write("\n".join(out))
    print(f"{n} pages, {words} tokens -> {a.dir}/text.md")


if __name__ == "__main__":
    main()
