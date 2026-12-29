#!/usr/bin/env python3
"""A second, independent reading of the formulas, set beside the collator's.

The second reader gets the collator's packet without the collator's answers and the sheet `config/formula_reader.md`,
and writes `edits.tsv` with `formula`, `insert` and `delete` lines only.  This script applies that reading to the
run's own token lists (so a formula lands at the same mark as the collator's), pairs the formulas of the two readings
row by row, and writes the collated token lists again with one more field on every formula:

    second = {"text": the second reader's formula or null, "same": true | false}

`same` is true when the two are identical symbol for symbol after normalisation (`src/formulas.py`).  Formulas at
the same formula mark are compared with each other; only formulas without a mark are paired by likeness (the other
worker's review, advice/adviser/47-formula-marks).  `collate.py
edition` prints a formula of four or more symbols that the second reader typed differently, or not at all, as
doubtful.  Measured on eight pages of the 1929/30 manuscript (notebook, 25 Dec 2026, H12): where two readings of a
formula of four or more symbols agree, it is right as written at 54 of 57; where they differ, the collator's is
right at 1 of 14.

usage: formula_check.py RUN APPLIED DIRS --map MAP --out OUT --by MODEL
"""
from __future__ import annotations
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import collate as C                                      # noqa: E402
from formulas import fnorm, fprinted, dist               # noqa: E402

FORMULA = re.compile(r"^\$[^$]+\$$")


def symbols(text):
    return tuple(fnorm(text) or ())


GLYPH = {"\\triangle": "\\Delta", "\\bigtriangleup": "\\Delta"}      # two commands for one shape in handwriting


def one_glyph(signs):
    return tuple(GLYPH.get(x, x) for x in signs) if os.environ.get("GB_SAME_GLYPH", "1") != "0" else tuple(signs)


def same_formula(a, b):
    """Two typings of one piece of writing are the same formula: the same signs, also where one reader put braces
    that print nothing (`{A \\to B} \\vee C` beside `A \\to B \\vee C`; formulas.fprinted), or typed another command
    for a shape that handwriting does not tell apart (a triangle: `\\triangle` beside `\\Delta`; GB_SAME_GLYPH=0 for
    the comparison of before).  GB_SAME_AS_PRINTED=0: as until 28 Dec 2026, when a pair that differs in such braces
    counted as two readings and the formula was printed as doubtful."""
    return one_glyph(symbols(a)) == one_glyph(symbols(b)) or (os.environ.get("GB_SAME_AS_PRINTED", "1") != "0" and one_glyph(fprinted(a)) == one_glyph(fprinted(b)))


def group(forms, i):
    """The formula `i` of one row's list (`formulas_by_row`) with the formulas that follow it directly in the token
    list and have no mark of their own: a formula typed in pieces (an insertion after the mark, or several spans in
    one edit).  Nothing may stand between the pieces."""
    out = [i]
    while out[-1] + 1 < len(forms) and forms[out[-1] + 1][0] == forms[out[-1]][0] + 1 and forms[out[-1] + 1][3] is None:
        out.append(out[-1] + 1)
    return out


def divided(first, second, pairs):
    """Places of one row where the two readers typed the same signs in the same order and divided them differently:
    {index of the first reader's formula at a mark: (its pieces, the second reader's pieces)}.  Only formulas at one
    and the same mark are joined with what follows them, and only where the whole agrees sign for sign, letter
    styles included (the other worker's replay of the readers' edits, advice/adviser/112-boundaries: of 15 such
    rows of the 1927 notebook, 10 are the same signs).  GB_SAME_DIVIDED=0: as until 28 Dec 2026."""
    out = {}
    if os.environ.get("GB_SAME_DIVIDED", "1") == "0":
        return out
    for i, j in pairs:
        if i is None or j is None or first[i][3] is None or first[i][3] != second[j][3]:
            continue
        gi, gj = group(first, i), group(second, j)
        if len(gi) + len(gj) > 2 and not same_formula(first[i][2], second[j][2]):
            a = " ".join(first[x][2].strip()[1:-1] for x in gi); b = " ".join(second[x][2].strip()[1:-1] for x in gj)
            if same_formula(f"${a}$", f"${b}$"):
                out[i] = (gi, gj)
    return out


UNREAD = ("⟨", "¤", "◌")                                  # an unread place; a place that a mark of the page stands for


def joined(tokens, i, target, page, free, most=3):
    """The formula `tokens[i]` joined with up to `most` tokens directly next to it on either side of its row is, sign
    for sign, the formula `target` -> the indexes of the joined tokens in order (the fewest that do it), or None.
    Struck tokens are not there for this reader.  An unread place cannot be joined; a formula only if `free(index)`
    (the other reader typed no formula for it).  A free formula without a mark of its own that stands directly
    outside the joined run is a piece of the same group, and a run that leaves one out is not the whole
    (`f(a) = b`, `+ c`, `g` beside `f(a) = b + c`: the third piece may belong to the formula's end).
    Found 28 Dec 2026 (the other worker's note 126): a comma or a list label between two pieces made two typings
    of the same signs count as different, and two rounds of readers were asked to choose between them."""
    base = tokens[i]; row = lambda t: (t.get("pg") or page, t["row"])
    live = [j for j, t in enumerate(tokens) if not t["struck"] and row(t) == row(base)]; p = live.index(i)
    is_formula = lambda j: bool(FORMULA.match(str(tokens[j]["text"]).strip()))
    piece = lambda j: is_formula(j) and free(j) and tokens[j].get("k") is None
    ok = lambda j: (free(j) if is_formula(j) else tokens[j]["text"] and "$" not in tokens[j]["text"] and not any(u in tokens[j]["text"] for u in UNREAD))
    inner = lambda j: tokens[j]["text"].strip()[1:-1] if is_formula(j) else tokens[j]["text"]
    best = None
    for L in range(0, most + 1):
        for R in range(0, most + 1):
            if not L + R or p - L < 0 or p + R >= len(live) or (best and L + R >= len(best) - 1):
                continue
            idx = live[p - L:p + R + 1]
            if not all(ok(j) for j in idx if j != i):
                continue
            if (p - L - 1 >= 0 and piece(live[p - L - 1])) or (p + R + 1 < len(live) and piece(live[p + R + 1])):
                continue
            if same_formula("$" + " ".join(inner(j) for j in idx) + "$", target):
                best = idx
    return best


def reordered(first, second, pairs, taken=()):
    """Places of one row where the two readers typed the same formulas for one mark in another order (two formulas
    side by side or one above the other: which comes first is a matter of the layout, not of a sign):
    {index of the first reader's formula at the mark: {each of its formulas: its partner in the second reading}}.
    Only whole groups at one and the same mark, of two or more formulas and as many on both sides, every formula
    with a partner that is the same sign for sign.  GB_SAME_REORDERED=0: as until 28 Dec 2026."""
    out = {}
    if os.environ.get("GB_SAME_REORDERED", "1") == "0":
        return out
    for i, j in pairs:
        if i is None or j is None or i in taken or first[i][3] is None or first[i][3] != second[j][3]:
            continue
        gi, gj = group(first, i), group(second, j)
        if len(gi) != len(gj) or len(gi) < 2 or all(same_formula(first[x][2], second[y][2]) for x, y in zip(gi, gj)):
            continue
        left, to = list(gj), {}
        for x in gi:
            y = next((y for y in left if same_formula(first[x][2], second[y][2])), None)
            if y is None:
                break
            to[x] = y; left.remove(y)
        else:
            out[i] = to
    return out


def length_class(n):
    return "1-3" if n <= 3 else "4-10" if n <= 10 else "11+"


def formulas_by_row(tokens, page):
    """{(page the ink is on, row): [(index in tokens, symbols, text)]} of the formulas that are not struck out."""
    rows = collections.defaultdict(list)
    for i, t in enumerate(tokens):
        if not t["struck"] and FORMULA.match(t["text"]) and symbols(t["text"]):
            rows[(t.get("pg") or page, t["row"])].append((i, symbols(t["text"]), t["text"], t.get("k")))
    return rows


def pair_by_mark(first, second):
    """Pairs (i, j) of the formulas of one row.  Two formulas that stand at the same formula mark (the same word
    number of the reading both readers were shown) belong together whatever they say; a mark that the second reader
    deleted or left alone must not lend its formula's partner to a neighbour.  Formulas without a mark (inserted, or
    a later piece of a split formula) and those whose mark the other reader has no formula at are paired by what
    they share, in order (`pair`)."""
    at = {}
    for j, f in enumerate(second):
        if f[3] is not None:
            at.setdefault(f[3], j)
    out, used = [], set()
    for i, f in enumerate(first):
        j = at.get(f[3]) if f[3] is not None else None
        if j is not None and j not in used:
            out.append((i, j)); used.add(j)
    ri = [i for i in range(len(first)) if i not in {i for i, _ in out}]; rj = [j for j in range(len(second)) if j not in used]
    marks1 = {f[3] for f in first if f[3] is not None}; marks2 = {f[3] for f in second if f[3] is not None}
    for i, j in pair([first[i] for i in ri], [second[j] for j in rj]):
        a, b = (ri[i] if i is not None else None), (rj[j] if j is not None else None)
        if a is not None and b is not None and first[a][3] is not None and second[b][3] is not None:
            out += [(a, None), (None, b)]                   # two different marks: not the same formula
        else:
            out.append((a, b))
    return sorted(out, key=lambda x: (x[0] if x[0] is not None else len(first), x[1] if x[1] is not None else -1))


def pair(first, second):
    """Pairs (i, j) of two lists of formulas of one row, in order; a formula pairs with the one it shares most with."""
    n, m = len(first), len(second)
    cost = lambda a, b: dist(list(a), list(b)) / max(len(a), len(b), 1)
    D = [[float(j) for j in range(m + 1)]]
    for i in range(1, n + 1):
        row = [float(i)] + [0.0] * m
        for j in range(1, m + 1):
            row[j] = min(D[-1][j - 1] + cost(first[i - 1][1], second[j - 1][1]), D[-1][j] + 1, row[j - 1] + 1)
        D.append(row)
    i, j, out = n, m, []
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + cost(first[i - 1][1], second[j - 1][1]))) < 1e-9:
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and abs(D[i][j] - (D[i - 1][j] + 1)) < 1e-9:
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


def compare(tokens, other, page, read=None, neighbours=False):
    """Mark the formulas of `tokens` with the second reading `other`; returns counts and the formulas only `other` has.
    `read`: the pages the second reader had (rows of another page stand in a page's text where the writer's mark puts
    them; they are compared only if that page was read a second time too)."""
    A, B = formulas_by_row(tokens, page), formulas_by_row(other, page); cnt = collections.Counter(); extra = []
    for t in tokens:
        t.pop("second", None)
    for key in sorted(set(A) | set(B)):
        if read is not None and key[0] not in read:
            continue
        pairs = pair_by_mark(A.get(key, []), B.get(key, [])); dv = divided(A.get(key, []), B.get(key, []), pairs)
        mine = {x for gi, _ in dv.values() for x in gi}; theirs = {x for _, gj in dv.values() for x in gj}
        for i, (gi, gj) in dv.items():                      # the same signs, divided differently: no second reading
            text = " ".join(B[key][x][2] for x in gj)
            for x in gi:
                tokens[A[key][x][0]]["second"] = dict(text=text, same=True, divided=dict(first=len(gi), second=len(gj)))
                cnt[(length_class(len(A[key][x][1])), "same")] += 1
            cnt["same signs, divided differently"] += 1
        ro = reordered(A.get(key, []), B.get(key, []), pairs, taken=mine)
        for i, to in ro.items():                            # the same formulas at one mark, in another order
            for x, y in to.items():
                tokens[A[key][x][0]]["second"] = dict(text=B[key][y][2], same=True, reordered=True)
                cnt[(length_class(len(A[key][x][1])), "same")] += 1
            cnt["same formulas at one mark, in another order"] += 1
        mine |= {x for to in ro.values() for x in to}; theirs |= {y for to in ro.values() for y in to.values()}
        for i, j in pairs:
            if i in mine or j in theirs:
                if i is not None and i not in mine:         # a formula of the first reader that was paired with a piece
                    tokens[A[key][i][0]]["second"] = dict(text=None, same=False); cnt[(length_class(len(A[key][i][1])), "no formula there")] += 1
                elif j is not None and j not in theirs:
                    extra.append(dict(pg=key[0], row=key[1], text=B[key][j][2])); cnt["only the second reader"] += 1
                continue
            if i is None:
                extra.append(dict(pg=key[0], row=key[1], text=B[key][j][2])); cnt["only the second reader"] += 1
                continue
            idx, sym = A[key][i][:2]; k = length_class(len(sym))
            if j is None:
                tokens[idx]["second"] = dict(text=None, same=False); cnt[(k, "no formula there")] += 1
            else:
                same = same_formula(A[key][i][2], B[key][j][2])
                tokens[idx]["second"] = dict(text=B[key][j][2], same=same); cnt[(k, "same" if same else "different")] += 1
                cnt["same, but for braces that print nothing"] += same and sym != B[key][j][1]
        if os.environ.get("GB_SAME_JOINED", "1") != "0" and os.environ.get("GB_SAME_DIVIDED", "1") != "0":   # the same signs, divided differently, with a comma, a label or a formula of the reader's own between or beside
            lone = {B[key][y][0]: y for x, y in pairs if x is None and y is not None and y not in theirs}
            unpaired = lambda u: "second" in tokens[u] and tokens[u]["second"].get("text") is None and not tokens[u]["second"].get("same")
            props = []                                      # every join is proposed with the tokens as they stand before any of them (the other worker's note 130)
            for i, j in pairs:
                if i is None or j is None or i in mine or j in theirs or same_formula(A[key][i][2], B[key][j][2]):
                    continue
                got = joined(tokens, A[key][i][0], B[key][j][2], page, free=unpaired)
                if got:                                     # the first reader's pieces are the second reader's one formula
                    props.append(("first", i, j, got, A[key][i][0]))
                elif got := joined(other, B[key][j][0], A[key][i][2], page, free=lambda u: u in lone):
                    props.append(("second", i, j, got, B[key][j][0]))
            bears = lambda toks, u: bool(symbols(toks[u]["text"] if FORMULA.match(str(toks[u]["text"]).strip()) else "$" + str(toks[u]["text"]) + "$"))
            use = collections.Counter((side, u) for side, i, j, got, base in props for u in got if u != base and bears(tokens if side == "first" else other, u))
            for side, i, j, got, base in props:
                idx = A[key][i][0]; k = length_class(len(A[key][i][1]))
                if any(use[(side, u)] > 1 for u in got if u != base):
                    cnt["joins held: one written token would serve two formulas"] += 1      # one occurrence cannot supply two formulas
                    continue
                if side == "first":
                    parts = [u for u in got if FORMULA.match(tokens[u]["text"].strip())]
                    for u in parts:
                        if u != idx:
                            kk = length_class(len(symbols(tokens[u]["text"]))); cnt[(kk, "no formula there")] -= 1; cnt[(kk, "same")] += 1
                        tokens[u]["second"] = dict(text=B[key][j][2], same=True, divided=dict(first=len(parts), second=1, joined=len(got) - len(parts)))
                else:
                    parts = [u for u in got if u == base or u in lone]
                    for u in parts:
                        if u in lone:
                            e = next((e for e in extra if e["pg"] == key[0] and e["row"] == key[1] and e["text"] == B[key][lone[u]][2]), None)
                            if e is not None:
                                extra.remove(e); cnt["only the second reader"] -= 1
                    tokens[idx]["second"] = dict(text=" ".join(other[u]["text"] for u in got), same=True, divided=dict(first=1, second=len(parts), joined=len(got) - len(parts)))
                cnt[(k, "different")] -= 1; cnt[(k, "same")] += 1; cnt["same signs, divided differently"] += 1; cnt["of the divided: joined with what stands next to the formula"] += 1
    if all(os.environ.get(v, "1") != "0" for v in ("GB_SAME_ROW", "GB_SAME_JOINED", "GB_SAME_DIVIDED")):     # each older switch gives the comparison of its day
        same_over_rows(tokens, other, A, B, read, cnt, extra)
    # `neighbours`: writing between two rows is given to the one by one reader and to the other by the other: a
    # formula of four or more symbols for which the second reader has none in its row, and the same symbols, alone,
    # in the row above or below, is the same formula.  Shorter ones can agree by chance.  Not for a run whose
    # doubtful formulas have had a third reading (1929/30): that reading was made for the list as it stood.
    for idx, t in enumerate(tokens if neighbours else ()):
        if not (t.get("second") and t["second"]["text"] is None) or len(sym := symbols(t["text"])) < 4:
            continue
        near = [x for x in extra if x["pg"] == (t.get("pg") or page) and abs(x["row"] - t["row"]) == 1 and symbols(x["text"]) == sym]
        if len(near) == 1:
            x = near[0]; extra.remove(x); k = length_class(len(sym))
            t["second"] = dict(text=x["text"], same=True, row=x["row"])
            cnt[(k, "no formula there")] -= 1; cnt[(k, "same")] += 1; cnt["only the second reader"] -= 1; cnt["same, one row apart"] += 1
    return cnt, extra


def same_over_rows(tokens, other, A, B, read, cnt, extra, shortest=4):
    """The same signs in the same order over a whole row, or over two rows that follow each other, divided
    differently among the formulas (H111): one reader ends a formula where the other goes on to the next sign
    (`$A_1, A_2, \\dots$ , $A_n$` beside `$A_1$` `$A_2, \\dots, A_n$`), or puts the break of a formula written over
    two rows a few signs earlier.  The comparison of pairs calls each such formula a difference at an end.  Every
    formula of the row or rows that is not the same already becomes the same reading (`divided` with `rows`: 1
    or 2); the formulas only the second reader has there are no longer extra.  The first reader's division stays
    the printed one.  Only where nothing but punctuation stands between the first and the last formula of the
    stretch, in the text of either reader: a word or an unread place between two formulas is writing that a
    formula of the other reader would run across (the caution of H107).  Not under `shortest` signs in all (two
    short rows can agree by chance)."""
    seq = lambda F: one_glyph(tuple(s for f in F for s in f[1]))

    def clear(span, a, toks):
        idx = {f[0] for f in a}; lo, hi = min(idx), max(idx)
        for j in range(lo + 1, hi):
            t = toks[j]
            if j in idx or t["struck"] or not str(t["text"]).strip() or ((t.get("pg") or span[0][0]), t["row"]) not in span:
                continue
            if not re.fullmatch(r"[^\w$⟨¤◌]+", str(t["text"]).strip()):
                return False
        return True
    open_ = lambda key: any(not (tokens[f[0]].get("second") or {}).get("same") for f in A.get(key, [])) or any((e["pg"], e["row"]) == key for e in extra)
    keys = sorted(k for k in set(A) | set(B) if read is None or k[0] in read); done = set()
    spans = [(k,) for k in keys] + [(k, k2) for k, k2 in zip(keys, keys[1:]) if k2 == (k[0], k[1] + 1)]
    for span in spans:                                         # single rows first, then pairs of rows
        if any(k in done for k in span) or not any(open_(k) for k in span):
            continue
        a = [f for k in span for f in A.get(k, [])]; b = [f for k in span for f in B.get(k, [])]
        if not a or not b or len(seq(a)) < shortest or seq(a) != seq(b) or not clear(span, a, tokens) or not clear(span, b, other):
            continue
        if len(span) == 2 and (not all(A.get(k) and B.get(k) for k in span) or all(seq(A[k]) == seq(B[k]) for k in span)):
            continue                                           # two rows: both readers have formulas in both, and the rows differ singly
        text = " ".join(f[2] for f in b)
        for k in span:
            for f in A.get(k, []):
                t = tokens[f[0]]; sec = t.get("second") or {}
                if sec.get("same"):
                    continue
                c = length_class(len(f[1])); cnt[(c, "no formula there" if sec.get("text") is None else "different")] -= 1; cnt[(c, "same")] += 1
                t["second"] = dict(text=text, same=True, divided=dict(first=len(a), second=len(b), rows=len(span)))
            for e in [e for e in extra if (e["pg"], e["row"]) == k]:
                extra.remove(e); cnt["only the second reader"] -= 1
        done.update(span); cnt["same signs, divided differently"] += 1
        cnt["of the divided: the same signs over the whole row" if len(span) == 1 else "of the divided: the same signs over two rows"] += 1


def kept_below_cutoff(A, second_edits, name, minc=None):
    """Formulas the collator entered below the cutoff that the second reader has too.  A collator's `insert` whose
    certainty is under the cutoff is dropped whole, also when it holds a formula of which the collator is sure and
    a word of which it is not (p. 49 l19 of 1929/30: "und $\\overline{M}$" at 50, "the M-bar is certain"; the
    adviser's note 56-places).  Where the second reader, who did not see that list, inserts a formula with the same
    symbols behind the same word of the same row at or above the cutoff, the formula alone is put there, marked as
    read alike twice; the collator's words stay out.  Changes A["tokens"]; returns what was put in."""
    minc = A.get("min_certainty", 60) if minc is None else minc; put = []
    word = lambda e: int(m.group()) if (m := re.search(r"\d+", e["where"])) else None
    for e in A.get("edits", []):
        if e["op"] != "insert" or int(e["cert"]) >= minc:
            continue
        for f in re.findall(r"\$[^$]+\$", e["text"]):
            sym = symbols(f)
            other = [g for g in second_edits if g["op"] == "insert" and int(g["row"]) == int(e["row"]) and int(g["cert"]) >= minc and word(g) == word(e)
                     and sym and any(symbols(x) == sym for x in re.findall(r"\$[^$]+\$", g["text"]))]
            if not other or word(e) is None:
                continue
            g = other[0]; before = len(A["tokens"])
            T, skipped = C.apply(A["tokens"], [dict(row=int(e["row"]), op="insert", where=f"after {word(e)}", text=f, cert=int(g["cert"]), seen="", src=e.get("src", ""))], page=name)
            if skipped or len(T) != before + 1:
                continue
            for t in T:
                if t.get("new") and t["text"] == f and t.get("anchor") == (int(e["row"]), word(e)) and "second" not in t and not t.get("kept"):
                    t["kept"] = True; t["by"] = "kept: below the cutoff in the collator's list, the same from the second reader"
            A["tokens"] = [{k: v for k, v in t.items() if k not in ("anchor", "at", "dest", "kept")} | ({"new": True} if t.get("new") else {}) for t in T]
            put.append(dict(row=int(e["row"]), after=word(e), text=f, collator=int(e["cert"]), second=int(g["cert"]), src=e.get("src", "")))
    return put


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("run"); ap.add_argument("applied"); ap.add_argument("dirs"); ap.add_argument("--map", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--by", required=True, help="the second reader, e.g. the model's name")
    ap.add_argument("--neighbours", action="store_true", help="a formula the second reader typed alike in the row above or below is the same formula (see compare)")
    a = ap.parse_args()
    C.setup(a.run, a.map); ED = C.all_edits([d for d in a.dirs.split(",") if d])
    ED = {n: [e for e in es if e["op"] in ("formula", "insert", "delete", "new")] for n, es in ED.items()}       # nothing else is the second reader's to say
    second, _, _ = C.apply_pages(ED, 0); os.makedirs(a.out, exist_ok=True); tot = collections.Counter(); pages = 0
    for name in sorted(second):                            # the pages read a second time and the pages that hold rows of theirs
        ap_ = f"{a.applied}/{name}.json"
        if not os.path.exists(ap_):
            continue
        A = json.load(open(ap_, encoding="utf-8"))
        kept = kept_below_cutoff(A, ED.get(name, []), name) if os.environ.get("GB_KEEP_BELOW_CUTOFF", "1") != "0" else []      # 0: as before 26 Dec 2026
        cnt, extra = compare(A["tokens"], second[name], name, set(ED), a.neighbours); tot["kept"] += len(kept)
        if name not in ED and not sum(cnt.values()):
            continue
        A["second_formula_reading"] = dict(by=a.by, formulas_only_the_second_reader_has=extra)
        if kept:
            A["second_formula_reading"]["kept_from_below_the_cutoff"] = kept
        json.dump(A, open(f"{a.out}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); tot.update(cnt); pages += 1
    print(f"{pages} pages with a second reading of the formulas by {a.by}")
    for k in ("1-3", "4-10", "11+"):
        s, d, n = tot[(k, "same")], tot[(k, "different")], tot[(k, "no formula there")]
        print(f"   {k:5s} symbols: {s + d + n:4d} formulas of the collator; the second reader has the same {s}, another {d}, none {n}")
    print(f"   formulas only the second reader has: {tot['only the second reader']}")
    print(f"   of the same: typed by the second reader in the row above or below: {tot['same, one row apart']}")
    print(f"   of the same: typed with braces that print nothing by one of the two: {tot['same, but for braces that print nothing']}")
    print(f"   of the same: the same signs in the same order, divided into formulas differently by the two: {tot['same signs, divided differently']} places")
    print(f"   of the same: the same formulas at one mark, typed in another order by the two: {tot['same formulas at one mark, in another order']} places")
    print(f"   of the divided: one reader's formula is the other's joined with a comma, a label or a formula next to it: {tot['of the divided: joined with what stands next to the formula']} places")
    print(f"   joins not made because one written token would have served two formulas: {tot['joins held: one written token would serve two formulas']}")
    print(f"   of the divided: the same signs over the whole row {tot['of the divided: the same signs over the whole row']}, over two rows that follow each other {tot['of the divided: the same signs over two rows']} (stretches)")
    print(f"   formulas the collator had below the cutoff, kept because the second reader has the same at the same word: {tot['kept']}")


if __name__ == "__main__":
    main()
