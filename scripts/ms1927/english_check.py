#!/usr/bin/env python
"""Structural check of english.md against german.md.

    python check.py            in a folder with german.md and english.md

Both files hold the same sections, each under a heading `## NAME`.  A section passes when it has the
same paragraphs as the German, every formula `$…$` of a paragraph stands in the English paragraph
character for character, the numbers of `¤`, `⟨…⟩`, `[…?]` and `~~…~~` are the same, the English is
English and is not far longer or shorter than the German.  Nothing here judges the wording.
Standard library only; the same file is the reader's `check.py` and the project's checker.
"""
import os, re, sys
from collections import Counter

MATH = re.compile(r"(?<!\\)\$(?:\\.|[^\\$])*\$")
HEAD = re.compile(r"^## (\S+)[ \t]*$", re.M)
NOTE = re.compile(r"\{Tr\.:[^}]*\}")
DOUBT = re.compile(r"\[[^\]\[]*\?\]")
STRUCK = re.compile(r"~~.+?~~", re.S)
EDNOTE = re.compile(r"\{Ed\.:[^}]*\}")
GERMAN = set("der die das und ist nicht ein eine einer einem wir für von mit den dem des auch sich wenn dass wird werden durch auf zu als oder man bei aus nach wie nur noch kann haben hat sind es im".split())
ENGLISH = set("the of and is not a an we for with to that this by are be as or one if it on which from can has have then also there each every two".split())
MAX_NOTES, MAX_NOTE = 3, 240          # translator's notes a section, characters a note


def sections(text):
    """{name: body} in the order of the file; text before the first heading is dropped."""
    parts = HEAD.split(text)
    out = {}
    for name, body in zip(parts[1::2], parts[2::2]):
        if name in out:
            raise ValueError(f"heading ## {name} occurs twice")
        out[name] = body.strip()
    return out


def paragraphs(body):
    return [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]


def protect(text):
    """(prose with every formula replaced by a token, the formulas in order)."""
    forms = []

    def store(m):
        forms.append(m[0])
        return f"\0{len(forms) - 1}\0"

    return MATH.sub(store, text), forms


def feats(par):
    prose, forms = protect(NOTE.sub(" ", par))
    return dict(formulas=Counter(forms), dollars=prose.count("$"), unread=prose.count("¤"), gaps=prose.count("⟨…⟩"),
                doubtful=len(DOUBT.findall(prose)), struck=len(STRUCK.findall(prose)), ednotes=Counter(EDNOTE.findall(prose)))


def order(de, en):
    """Share of the German paragraph's formulas that keep their order in the English one (1.0 when fewer than four)."""
    a, b = protect(de)[1], protect(en)[1]
    if len(a) < 4 or Counter(a) != Counter(b):
        return 1.0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1] / len(a)


def words(par):
    return re.findall(r"[A-Za-zÄÖÜäöüß]+", re.sub(r"\0\d+\0|\{[^}]*\}", " ", protect(par)[0]).lower())


def problems(de, en):
    """[(kind, detail)] for one paragraph; kinds: formulas, marks, length, language, notes."""
    out = []
    fd, fe = feats(de), feats(en)
    if fd["formulas"] != fe["formulas"]:
        miss, extra = list((fd["formulas"] - fe["formulas"]).elements()), list((fe["formulas"] - fd["formulas"]).elements())
        out.append(("formulas", f"{len(miss)} of the German not in the English as they stand, {len(extra)} in the English that the German has not"
                    + (f"; first missing: {miss[0]}" if miss else "") + (f"; first extra: {extra[0]}" if extra else "")))
    for k, what in (("dollars", "a `$` outside a formula"), ("unread", "`¤`"), ("gaps", "`⟨…⟩`"), ("doubtful", "`[…?]`"), ("struck", "`~~…~~`")):
        if fd[k] != fe[k]:
            out.append(("marks", f"{what}: German {fd[k]}, English {fe[k]}"))
    if fd["ednotes"] != fe["ednotes"]:
        out.append(("marks", "`{Ed.: …}` notes are not copied unchanged"))
    strip = lambda s: re.sub(r"\s+", " ", re.sub(r"\0\d+\0", "", protect(NOTE.sub(" ", s))[0])).strip()
    ls, lo = len(strip(de)), len(strip(en))
    if lo > 2.2 * ls + 25 or lo < 0.35 * ls - 8:
        out.append(("length", f"German {ls} characters outside the formulas, English {lo}"))
    w = words(NOTE.sub(" ", en))
    g, e = sum(x in GERMAN for x in w), sum(x in ENGLISH for x in w)
    if len(w) >= 5 and g > e:
        out.append(("language", f"{g} German function words, {e} English ones"))
    notes = NOTE.findall(en)
    if len(notes) > MAX_NOTES or any(len(n) > MAX_NOTE for n in notes):
        out.append(("notes", f"{len(notes)} translator's notes (at most {MAX_NOTES} a page, {MAX_NOTE} characters each)"))
    return out


ABBR = re.compile(r"\b(?:e\.g\.|i\.e\.|resp\.|etc\.|cf\.|viz\.|no\.|z\.B\.|d\.h\.|u\.s\.w\.|bzw\.|usw\.|vgl\.|Nr\.|[A-Za-zÄÖÜäöü]\.|\d+\.)")   # not every short word: "ist." ends a sentence


def stops(par):
    """Full stops that end something: outside formulas, abbreviations and numbers apart."""
    return len(re.findall(r"\.(?=\s|$|[)\]~”\"])", ABBR.sub(" ", protect(NOTE.sub(" ", par))[0])))


def stops_added(german, english):
    """{name: (German, English)} for the sections whose English has more full stops than the German.  Not a failure: a remark."""
    G, E = sections(german), sections(english)
    return {n: (stops(G[n]), stops(E[n])) for n in G if n in E and stops(E[n]) > stops(G[n])}


def check(german, english):
    """{name: [(kind, detail)]} for every section of the German; an empty list is a section that passes."""
    G, E = sections(german), sections(english)
    res = {}
    for name, body in G.items():
        if name not in E:
            res[name] = [("missing", "no section of this name in english.md")]
            continue
        pd, pe = paragraphs(body), paragraphs(E[name])
        if len(pd) != len(pe):
            res[name] = [("paragraphs", f"German {len(pd)}, English {len(pe)}")]
            continue
        res[name] = [(k, (f"paragraph {i + 1}: " if len(pd) > 1 else "") + d) for i, (a, b) in enumerate(zip(pd, pe)) for k, d in problems(a, b)]
    for name in E:
        if name not in G:
            res[name] = [("extra", "german.md has no section of this name")]
    return res


def main():
    here = os.path.dirname(os.path.abspath(__file__)) if len(sys.argv) < 2 else sys.argv[1]
    g, e = os.path.join(here, "german.md"), os.path.join(here, "english.md")
    if not os.path.exists(e):
        print("english.md is not there yet"); return 1
    res = check(open(g, encoding="utf-8").read(), open(e, encoding="utf-8").read())
    bad = {k: v for k, v in res.items() if v}
    for name, ps in bad.items():
        for kind, detail in ps:
            print(f"{name}: {kind}: {detail}")
    for name, (x, y) in stops_added(open(g, encoding="utf-8").read(), open(e, encoding="utf-8").read()).items():
        print(f"{name}: remark, not a problem: {y} full stops where the German has {x}; if you ended a sentence the German does not end, take the stop out")
    print(f"{len(res)} sections, {len(bad)} with a problem")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
