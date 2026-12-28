#!/usr/bin/env python
"""A second reading of a formula that differs from the first only in the style of letters (German or Latin) is no
doubt about the formula: the rule of notebook entry H95 for the 1927 notebook, and the stage that applies it.

    style_rule.py outcome SUMS.json OUT.json       the registered rule, decided from the sums of keyed.py
    style_rule.py apply OUT.json LISTS [LISTS ...]  mark such formulas in the collated token lists (rule met only)

Nothing here opens a transcription: `outcome` reads numbers that `keyed.py` (the evaluator) wrote, `apply` reads
the two typings in the lists.  The rule: at least 20 keyed places where two typings differ in letter style alone;
of the letters the draft has at such a place, 85 % or more in the first reader's style and 10 % or fewer in the
second reader's.  `apply` sets `second.style_only` on a formula of four or more signs whose second reading has the
same signs in another style of letters; `collate.settled` then prints it plain, and the page says so.
"""
from __future__ import annotations
import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import collate as C                                      # noqa: E402
from formulas import fnorm, differ_in, from_group                    # noqa: E402

BY = "the notebook's draft on the held-back blocks, letter by letter (H95)"
MIN_PLACES, MIN_FIRST, MAX_SECOND = 20, 0.85, 0.10


def decide(style):
    """The sums of keyed.py for places that differ in letter style alone -> the outcome of the registered rule."""
    letters = {k: style.get("letter: " + k, 0) for k in ("first", "second", "another", "not there")}
    found = letters["first"] + letters["second"] + letters["another"]; places = style.get("places", 0)
    first = letters["first"] / found if found else 0.0; second = letters["second"] / found if found else 0.0
    met = places >= MIN_PLACES and first >= MIN_FIRST and second <= MAX_SECOND
    return dict(places=places, letters=letters, letters_the_draft_has=found, share_first=round(first, 3), share_second=round(second, 3),
                german_in_the_first_only=style.get("letters German in the first only", 0), german_in_the_second_only=style.get("letters German in the second only", 0),
                rule=dict(min_places=MIN_PLACES, min_share_first=MIN_FIRST, max_share_second=MAX_SECOND), met=met,
                collator_unsafe=bool(found) and second >= 0.30)


def style_only(t):
    """A formula of four or more signs whose second reading has the same signs in another style of letters."""
    sec = t.get("second") or {}
    if t.get("struck") or sec.get("same") is not False or not sec.get("text"):
        return False
    first = C.first_reading(t)
    return len(fnorm(first) or ()) >= C.SECOND_FROM and differ_in(first, sec["text"])[0] == "style" and not group_name(first, sec["text"])


def group_name(first, second):
    """Do the two typings differ in the style of a name that one of them typed as a single command over two or more
    letters (`\\mathfrak{Abc}` against `Abc`)?  The rule was decided letter by letter on single letters; a name of
    several letters repeated down a page is one decision about one name, so such a formula keeps its mark until a
    reader has looked at the name in the ink (notebook entry H98; the other worker's note 117)."""
    a, b = fnorm(first) or [], fnorm(second) or []
    return len(a) == len(b) and any(x != y and (p or q) for x, y, p, q in zip(a, b, from_group(first), from_group(second)))


def apply_rule(tokens, by=BY):
    """Marks the formulas the rule covers -> how many (and how many of them another stage had settled already)."""
    n = before = 0
    for t in tokens:
        t.get("second", {}).pop("style_only", None) if t.get("second") else None
        if style_only(t):
            before += C.settled(t); t["second"]["style_only"] = True; n += 1
    return n, before


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("outcome"); o.add_argument("sums"); o.add_argument("out"); o.add_argument("--set", default="together")
    p = sub.add_parser("apply"); p.add_argument("outcome"); p.add_argument("lists", nargs="+")
    a = ap.parse_args()
    if a.cmd == "outcome":
        S = json.load(open(a.sums, encoding="utf-8")); d = decide(S[a.set]["sums"]["all"]["differ in: style"])
        d.update(by=BY, blocks=S[a.set]["blocks"], alphabet={k: v["alphabet"] for k, v in S.items()}, applied_to_the_edition=d["met"],
                 by_blocks={k: decide(v["sums"]["all"]["differ in: style"]) for k, v in S.items() if k != a.set})
        json.dump(d, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"places {d['places']}; letters the draft has there: {d['letters_the_draft_has']}, in the first reader's style {d['letters']['first']} ({d['share_first']:.0%}), "
              f"in the second reader's {d['letters']['second']} ({d['share_second']:.0%}), another {d['letters']['another']}; not found in the draft {d['letters']['not there']}; "
              f"rule met: {d['met']}")
        return
    d = json.load(open(a.outcome, encoding="utf-8"))
    if not (d.get("met") and d.get("applied_to_the_edition")):
        print("the rule is not met or not applied: nothing marked"); return
    pages = total = already = 0
    for folder in a.lists:
        for f in sorted(glob.glob(f"{folder}/*.json")):
            A = json.load(open(f, encoding="utf-8")); n, b = apply_rule(A["tokens"], d.get("by", BY))
            A.pop("style_rule", None)
            if n:
                A["style_rule"] = dict(by=d.get("by", BY), places=n, letters=d["letters_the_draft_has"], first=d["letters"]["first"]); pages += 1
            total += n; already += b
            json.dump(A, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{total} formulas on {pages} pages differ from their second reading in the style of letters alone and are marked; {already} of them were printed plain already")


if __name__ == "__main__":
    main()
