#!/usr/bin/env python
"""A reader's notes on a recogniser, made from pages of a notebook whose text is known.

    scripts/ms1927/notes_sheet.py ARM OUT.md [--lexicon models/lm_best_all_no27]

Compares ARM's first reading of the 1927 pages that carry the manuscript pages 1 to 10 with the transcription of
those pages and writes, for a reader who corrects the same recogniser on *other* pages of the notebook:
(1) words the recogniser wrote where the page has another word, with how often its word was right,
(2) words of those pages that its word list lacks, with what it wrote and its letters before the dictionary,
(3) words the list has and the recogniser still missed twice or more.
Everything is counted by a fixed rule (word alignment of each page block, one-to-one replacements only); nothing is
edited by hand.  The sheet holds text of pages 1 to 10 and must not be given to anything tested on those pages."""
import argparse, collections, difflib, json, re, sys
sys.path[:0] = ["/project/scripts"]
from score1927 import words

P = "/project/data/ms1927"
BP = {1: ["IMG_1090_S"], 2: ["IMG_1091_L"], 3: ["IMG_1091_R"], 4: ["IMG_1092_L", "IMG_1092_R"], 6: ["IMG_1093_L"], 7: ["IMG_1093_R"],
      8: ["IMG_1094_L"], 9: ["IMG_1094_R"], 10: ["IMG_1095_L", "IMG_1095_R"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arm"); ap.add_argument("out"); ap.add_argument("--lexicon", default="/project/models/lm_best_all_no27")
    a = ap.parse_args()
    lex = set(json.load(open(f"{a.lexicon}/lexicon.json", encoding="utf-8")))
    ref = {b["page"]: words(b["text"]) for b in json.load(open(f"{P}/reference.json", encoding="utf-8"))}
    right = collections.Counter(); wrong = collections.defaultdict(collections.Counter)
    seen = collections.Counter(); missed = collections.defaultdict(collections.Counter); letters = collections.defaultdict(collections.Counter)
    for b, names in BP.items():
        r = [w for w in ref[b] if w != "center"]
        h, g = [], []
        for n in names:
            for l in json.load(open(f"{P}/{a.arm}/readings/{n}.json", encoding="utf-8"))["lines"]:
                h += words(l.get("lm_text") or ""); g += words(l.get("greedy") or "")
        seen.update(r)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=h, b=r, autojunk=False).get_opcodes():
            if tag == "equal":
                right.update(h[i1:i2])
            elif tag == "replace" and i2 - i1 == j2 - j1:
                for x, y in zip(h[i1:i2], r[j1:j2]):
                    wrong[x][y] += 1; missed[y][x] += 1
            elif tag in ("replace", "insert"):                         # unequal replacement, or reference words with nothing read
                for y in r[j1:j2]: missed[y]["(other)"] += 1
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=g, b=r, autojunk=False).get_opcodes():
            if tag == "replace" and i2 - i1 == j2 - j1:
                for x, y in zip(g[i1:i2], r[j1:j2]): letters[y][x] += 1
    out = ["# Notes on the network, from eleven other pages of this notebook", "",
           "Made by counting, on eleven pages of the same notebook whose text is known (they are not among your pages).",
           "\"wrote\" is the network's `first`, \"letters\" its `raw`.", "",
           "## 1. Words the network wrote where the page has another word", "",
           "Its word, how often that word was right on those pages, and what stood on the page instead.  Listed: words that were wrong twice or more and in a third of their uses or more.", ""]
    rows = sorted(((sum(c.values()), x) for x, c in wrong.items()                     # wrong twice or more and in a third of its uses or more
                   if sum(c.values()) >= 2 and len(x) >= 2 and 3 * sum(c.values()) >= right[x] + sum(c.values())), reverse=True)
    for n, x in rows[:60]:
        out.append(f"- **{x}**: right {right[x]} times, wrong {n} times: " + ", ".join(f"{y}" + (f" ({k})" if k > 1 else "") for y, k in wrong[x].most_common(6)))
    new = sorted((w for w in seen if w not in lex and len(w) >= 4 and re.fullmatch(r"[a-zäöü]+", w)), key=lambda w: (-seen[w], w))
    out += ["", "## 2. Words of those pages that the network's word list does not contain", "",
            "It cannot write these; it writes a word it knows instead.  Word (times on the eleven pages): what it wrote; its letters.", ""]
    for w in new[:90]:
        wr = ", ".join(x for x, _ in missed[w].most_common(3) if x != "(other)") or "-"
        le = ", ".join(x for x, _ in letters[w].most_common(3)) or "-"
        if wr != "-" or le != "-":
            out.append(f"- **{w}** ({seen[w]}): wrote {wr}; letters {le}")
    out += ["", "## 3. Words the list contains and the network still missed twice or more", "",
            "Word (missed / times on the page): what it wrote; its letters.", ""]
    rows = sorted(((sum(c.values()), w) for w, c in missed.items() if w in lex and sum(c.values()) >= 2 and len(w) >= 4), reverse=True)
    for n, w in rows[:50]:
        wr = ", ".join(f"{x}" + (f" ({k})" if k > 1 else "") for x, k in missed[w].most_common(4) if x != "(other)") or "-"
        le = ", ".join(x for x, _ in letters[w].most_common(3)) or "-"
        out.append(f"- **{w}** ({n} / {seen[w]}): wrote {wr}; letters {le}")
    open(a.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{a.out}: {sum(1 for l in out if l.startswith('- '))} notes; {len(new)} new words on the eleven pages (shown {min(len(new), 90)})")


if __name__ == "__main__":
    main()
