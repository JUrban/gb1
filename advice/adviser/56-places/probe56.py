"""Local counterfactuals only. No text written, no new reader calls."""

import csv
import io
import json
from collections import Counter
from unittest.mock import patch

from published56 import (
    DIR,
    GAP,
    MARK,
    NEW,
    align_input,
    alternatives,
    bare,
    c,
    g,
    machine,
    proposals,
    published,
    publisher,
    recover,
    source,
    split,
)


def core_formula(tok):
    # Projection onto positions. Rendering would have to remember both outer fragments.
    if bare(tok):
        return MARK
    parts = c.INLINE_MATH.findall(tok)
    if len(parts) == 1 and not any(ch.isalnum() for ch in tok.replace(parts[0], "")):
        return parts[0]
    return tok


def project(words, toks):
    left = [dict(w, tok=core_formula(w["tok"])) for w in words]
    right = [dict(t, text=core_formula(t["text"])) for t in toks]
    # This comparison ignores punctuation, capitalisation and confidence markup.
    with patch.dict(machine._CACHE, {"tc": {}}):
        text, st, _, _ = g.merge_row(left, right)
    return text, st


def layout(text):
    return split(c.INLINE_MATH.sub(" ¤ ", text.replace(MARK, " ")), 1)


def add_bar(words, toks, rev=GAP):
    # The second reader places the barred letter after original position 4.
    # Use that part alone. The conjunction remains whatever the edition suggested.
    edits = source(rev, f"{DIR}/answers/wave1/f05/page049.edits.tsv")
    fields = [
        l.split("\t") for l in edits.splitlines() if l.startswith("r19\tinsert\t")
    ]
    (entry,) = fields
    if entry[2:5] != ["after 4", r"$\overline{M}$", "85"]:
        raise ValueError("changed witness")
    at = next(i for i, t in enumerate(toks) if t["k"] == 4 and t["text"] == "$M$")
    plus = toks[: at + 1] + c.new_toks(entry[3], 19, 85) + toks[at + 1 :]

    def destinations(t):
        E, Q, live = align_input(words, t, rev)
        opts = alternatives(E, Q)
        return {
            live[j]["text"]: sorted([i + 1 for _, i in points if i is not None])
            for j, points in opts.items()
        }

    with patch.dict(machine._CACHE, {"tc": {}}):
        _, _, _, assign = publisher(rev).merge_row(words, plus)
    if assign != ["$M$", entry[3], "$e i o$"]:
        raise ValueError("unexpected assignment")
    return {"before": destinations(toks), "added": destinations(plus), "placed": assign}


def passage(rev=GAP):
    k = (102, 13)
    old = proposals(NEW)[k]
    row = published(rev)[k]
    stem = source(rev, "edition/pages/p102.md")
    de, en = [ln[7:] for ln in stem.splitlines() if ln.startswith("- l13: ")]
    old_en = next(
        v["english"]
        for v in csv.DictReader(
            io.StringIO(source(NEW, "transcription/machine_readings.tsv")),
            delimiter="\t",
        )
        if (int(v["page"]), int(v["line"])) == k
    )
    pred = machine.second_pass_english(row, old_en)
    if de != row["text"] or pred != en or row["words_changed"]:
        raise ValueError("published lines")
    open_part = published(rev)[102, 12]["text"]

    def balance(s):
        return s.count("(") - s.count(")")

    # Test where the expression closes relative to the question.
    return {
        "before": old,
        "before_en": old_en,
        "after": de,
        "English": en,
        "balance": [
            balance(open_part),
            balance(open_part + de),
            balance(open_part + en.split("?")[0]),
        ],
    }


def run():
    counts = Counter(other_position_change=0)
    changed = []
    for k, state, item in recover():
        if not item:
            continue
        words, toks = item
        text = published()[k]["text"]
        if "$" in c.INLINE_MATH.sub("", text):
            counts["excluded_dollars"] += 1
            continue
        test, st = project(words, toks)
        a, b = c.INLINE_MATH.findall(text), c.INLINE_MATH.findall(test)
        if len(a) == len(b) and a != b:
            raise ValueError("changed formula")
        if len(b) < len(a) or any(t not in b for t in a):
            raise ValueError("lost formula")
        if b != [
            t for d in toks if not d["struck"] for t in c.INLINE_MATH.findall(d["text"])
        ]:
            raise ValueError("missing or changed formula")
        if test.count(MARK) != st["marks left"]:
            raise ValueError("mismatch")
        counts.update(
            rows=1,
            marks_before=text.count(MARK),
            marks_after=test.count(MARK),
            formulas_before=len(a),
            formulas_after=len(b),
        )
        counts["changed"] += int(
            layout(text) != layout(test) or text.count(MARK) != test.count(MARK)
        )
        if len(a) == len(b) and layout(text) != layout(test):
            counts["other_position_change"] += 1
        if (
            len(a) != len(b)
            or text.count(MARK) != test.count(MARK)
            or layout(text) != layout(test)
        ):
            changed.append(
                [
                    *k,
                    text.count(MARK),
                    test.count(MARK),
                    len(b) - len(a),
                    layout(text) != layout(test),
                ]
            )
        if k == (49, 19):
            witness = add_bar(words, toks)
    return {"totals": counts, "changed": changed, "49.19": witness, "102.13": passage()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True, ensure_ascii=False))
