#!/usr/bin/env python
"""The running text of the whole notebook in one file, in the writer's order.

    python scripts/ms1927/whole_notebook.py edition/ms1927

Joins DIR/text.md (the 92 pages of the frozen run) and DIR/earlier_pages/text.md (the eighteen pages read while
the chain was developed and tested) into DIR/notebook.md: the sections of both files as they stand, the earlier
pages put where the writer's page numbers place them.  No word is changed and nothing is read but the two files.
"""
import os, re, sys

HEAD = re.compile(r"^## Page (\d+) ", re.M)


def sections(path):
    doc = open(path, encoding="utf-8").read()
    ms = list(HEAD.finditer(doc))
    return [(int(m.group(1)), doc[m.start():(ms[k + 1].start() if k + 1 < len(ms) else len(doc))].rstrip() + "\n") for k, m in enumerate(ms)]


def main():
    d = sys.argv[1]
    main_s = sections(f"{d}/text.md")
    early = [(n, s.replace("](p", "](earlier_pages/p").replace("## Page %d (" % n, "## Page %d (development or test page, " % n, 1)) for n, s in sections(f"{d}/earlier_pages/text.md")]
    out, e = [], 0
    for n, s in main_s:
        while e < len(early) and early[e][0] < n:
            out.append(early[e][1]); e += 1
        out.append(s)
    out += [s for _, s in early[e:]]
    head = ("# The 1927 notebook: running text of the whole notebook\n\n"
            "**Machine reading, not a transcription.  Nobody has checked it against the manuscript.**  "
            f"{len(main_s)} pages are those of the frozen run ([`text.md`](text.md), page files and how far to trust them in [README.md](README.md)); "
            f"{len(early)} pages, marked in their headings, are the pages read while the chain was developed and tested "
            "([`earlier_pages/`](earlier_pages/README.md): not one frozen run, no second reading of their formulas).  "
            "The sections are those of the two files, unchanged, in the order of the writer's page numbers; loose leaves stand where the frozen run put them.  "
            "Text struck out on the paper is left out; `¤` is a formula not read, `[Wort?]` a doubtful word, `⟨…⟩` an unread one.\n\n")
    open(f"{d}/notebook.md", "w", encoding="utf-8").write(head + "\n".join(out))
    print(len(main_s), "+", len(early), "sections ->", f"{d}/notebook.md", "| words", sum(len(s.split()) for s in out))


if __name__ == "__main__":
    main()
