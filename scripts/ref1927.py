#!/usr/bin/env python
"""Reference text of the 1927 lecture by manuscript page, from the transcription source.

    scripts/ref1927.py            writes data/ms1927/reference.json and prints the page table

The transcription marks a new manuscript page by "\\Npar", a line with the page number ("2.", "(17)") and
"\\npar".  The text before the first marker is page 1.  Text is turned into tokens exactly as for the language
model (src/lmtext.py): formulas become the symbol ¤, editorial additions are dropped, gaps break the line.
This file is the answer key of the read of the 1927 photographs: nothing that reads those photographs may open it."""
import json, os, re, sys

ROOT = "/project"
sys.path.insert(0, f"{ROOT}/src")
from lmtext import toks_to_text            # noqa: E402
from texparse import tokenize_block        # noqa: E402

MARK = re.compile(r"\\Npar\s*\n\s*\(?(\d{1,3})\.?\)?\s*\n")


def pages():
    src = open(f"{ROOT}/PB-MathLog27-30.tex", encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1927?}"))
    b = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1929/30}"))
    body = "\n".join(src[a + 1:b])
    out, pos, page = [], 0, 1
    for m in MARK.finditer(body):
        out.append((page, body[pos:m.start()])); page, pos = int(m.group(1)), m.end()
    out.append((page, body[pos:]))
    res = []
    for page, chunk in out:
        paras = [toks_to_text(tokenize_block(p)) for p in re.split(r"\\[nN]par\b", chunk)]
        text = "\n".join(t for t in paras if t)
        res.append(dict(page=page, text=text, words=len(text.split()), formulas=text.count("¤"),
                        letters=len([w for w in text.split() if re.search(r"[a-zäöü]", w)])))
    return res


if __name__ == "__main__":
    P = pages()
    os.makedirs(f"{ROOT}/data/ms1927", exist_ok=True)
    json.dump(P, open(f"{ROOT}/data/ms1927/reference.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    nums = [p["page"] for p in P]
    print(len(P), "page blocks; page numbers", nums)
    print("words", sum(p["words"] for p in P), "of them with letters", sum(p["letters"] for p in P), "formula marks", sum(p["formulas"] for p in P))
    print("words per page:", [(p["page"], p["words"]) for p in P])
    assert len(set(nums)) == len(nums), "a page number occurs twice"
