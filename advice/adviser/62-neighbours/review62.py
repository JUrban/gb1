"""A masked page reading. Project away target references before selecting places."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

from audit62 import trace, words
from rank62 import rank, sites
from source62 import HERE, ROOT, load, word_edits

# Recreate the split by taking the pages of panel + extra in ../61-disputes/more61.py
SEEN = {
    1,
    2,
    3,
    4,
    8,
    17,
    18,
    24,
    26,
    27,
    28,
    29,
    37,
    41,
    42,
    43,
    44,
    46,
    47,
    51,
    60,
    79,
    82,
    84,
    87,
    88,
    92,
    94,
    96,
    104,
    112,
    114,
    122,
}
SKIP = {25, 45, 64, 85, 91, 113, 30, 53, 89, 118, 32, 33, 58, 59}


def split(rows):
    usable = {
        (r.page, r.line): r
        for r in rows
        if r.page not in SKIP and (r.page, r.line) != (22, 20)
    }
    train = [r for r in usable.values() if r.page in SEEN]
    test = {k: replace(r, ref="") for k, r in usable.items() if r.page not in SEEN}
    assert (
        len(usable) == 518
        and {r.page for r in train} == SEEN
        and len({p for p, _ in test}) == 33
    )
    return train, test


def cards(train, test):
    rng = random.Random(62100)
    assert all(r.ref == "" for r in test.values())
    pool = list(sites(train + list(test.values())))
    fit = [s for s in pool if s.page in SEEN]
    other = [s for s in pool if s.page not in SEEN]
    scores = rank(fit, other)["full"]
    links = {k: trace(words(r.final), words(r.initial)).fixed for k, r in test.items()}
    by_page = defaultdict(list)
    for s, value in zip(other, scores, strict=True):
        if s.pos in links[s.page, s.line]:
            by_page[s.page].append((-value, s.line, s.pos))
    out = []
    for p, entries in sorted(by_page.items()):
        _, line, pos = min(entries)
        rest = sorted((l, i) for _, l, i in entries if l != line)
        out.append(((p, line), pos, "priority" if rest else "alone"))
        if rest:
            l, i = rng.choice(rest)
            out.append(((p, l), i, "control"))
    rng.shuffle(out)
    return out


def rewrite(text, pos, word):
    from recovered import EDGE

    toks = text.split()
    j = [i for i, t in enumerate(toks) if words(t)][pos]
    core = toks[j].strip(EDGE)
    toks[j] = toks[j].replace(core, word or core, 1)
    return core, " ".join(toks)


def display(test, panel, reveal):
    marks = {k: (j, i) for j, (k, i, _) in enumerate(panel, 1)}
    assert len(marks) == len(panel)
    if reveal:
        for k, (j, i) in marks.items():
            yield f"{j:02} {rewrite(test[k].final, i, None)[0]}"
        return
    for p in dict.fromkeys(p for p, _ in marks):
        yield ""
        last = None
        for k in sorted(test):
            if k[0] != p:
                continue
            if last is not None and k[1] > last + 1:
                yield "..."
            last = k[1]
            text = test[k].final
            if k in marks:
                j, i = marks[k]
                text = rewrite(text, i, f"[{j:02}]")[1]
            yield text


def score(rows, panel):
    index = {(r.page, r.line): r for r in rows}
    stats = defaultdict(Counter)
    answers = {
        name: json.loads((HERE / (name + ".json")).read_text())
        for name in ("guesses", "decisions")
    }
    assert len(panel) == len({k for k, _, _ in panel}) and all(
        len(a) == len(panel) for a in answers.values()
    )
    for j, (k, i, group) in enumerate(panel):
        r = index[k]
        status = trace(words(r.final), words(r.ref))
        entry = Counter(n=1, bad=int(i in status.missed), mixed=int(i in status.mixed))
        for name, seq in answers.items():
            word = seq[j]
            if word is not None and (len(words(word)) != 1 or not word.isalpha()):
                raise ValueError("Expected one word")
            old, new = rewrite(r.final, i, word)
            entry[name + "_change"] = int(old != (word or old))
            entry[name + "_open"] = int(word is None)
            for label, fn in (("exact", str), ("lex", lambda s: " ".join(words(s)))):
                base, after = (
                    word_edits(fn(r.ref), fn(x))["errors"] for x in (r.final, new)
                )
                for measure, v in (
                    ("before", base),
                    ("after", after),
                    ("saved", max(0, base - after)),
                    ("lost", max(0, after - base)),
                    ("spoiled", int(base == 0 < after)),
                    ("cleaned", int(after == 0 < base)),
                ):
                    entry[f"{name}_{label}_{measure}"] = v
        for tag in (group, "total"):
            stats[tag].update(entry)
    return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--reveal", action="store_true")
    args = ap.parse_args()
    rows = load()
    train, test = split(rows)
    panel = cards(train, test)
    signature = hashlib.sha256(json.dumps(panel).encode()).hexdigest()
    if signature != "b28b4fa98053660ff48808cc3d80c90b78d5971a7ae9d7687ccfae68a669509d":
        raise ValueError("Panel or ordering changed")
    if args.sheet:
        if args.sheet.resolve().is_relative_to(ROOT):
            raise ValueError("Use a private directory outside the repository")
        with args.sheet.open("x", encoding="utf-8") as f:
            for s in display(test, panel, args.reveal):
                print(s, file=f)
    else:
        print(json.dumps(score(rows, panel), indent=2, sort_keys=True))
