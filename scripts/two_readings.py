#!/usr/bin/env python
"""Two readings of the same photographs, put side by side: what the differences are made of, and a key of
the disputed words for the outline judge.

    two_readings.py count FIRST SECOND [--names A,B] [--per-page] [--keep-struck] [--json OUT]
    two_readings.py key   FIRST SECOND --run RUN --out KEY.json [--per-judge 20] [--seed 34]
                          [--planted N] [--forms] [--names A,B] [--keep-struck]

FIRST is a folder of token lists as `scripts/ms1927/collate.py apply` writes them (NAME.json with `tokens`:
text, struck, pg, row, k).  SECOND is such a folder too, or a folder of plain text NAME.txt (the words of the
page in reading order; a formula stands between dollar signs and counts as one position; ¤ is a mark for
something not read).  Pages are paired by NAME; a page only one side has is reported and left out.

`count` aligns the two sequences of a page in one monotone alignment (least edits; two or three words that are,
written together, the one word of the other side are one step) and puts every position of both sides into
exactly one class:

    same word | same stem by the suffix rule (ending or umlaut) | written together or apart
    | another word (a part of it / different) | one-letter words
    | formula typed on both sides | formula typed against a mark ¤ | mark ¤ on both sides
    | formula or mark against a word | formula or mark only one side has
    | only the first has it / only the second has it (single words, and runs of three or more counted apart:
      a run is a passage that one reading lacks or has at another place, not a misreading)

and prints the counts, the share of same words, and the word edit distance over the longer sequence, by
whitespace tokens and by letter-or-digit runs (the unit of the second worker's comparison).  Punctuation, case
and ß/ss are not compared.  Struck words of FIRST are left out unless --keep-struck.  ¤ stands for a formula
that was not typed and for ink that was not read: the readings do not tell the two apart, and neither does this.
"Same stem by the suffix rule" means only that the two differ in one of a list of endings or in an umlaut (so
also ab / aber, ist / isst): it does not say they are forms of one word, nor that the ink cannot tell them
apart; both stay visible.  Nothing here says which reading is right.

`key` writes the places of class "another word" (with --forms also "same stem") whose word in FIRST has a row
address, as items for `scripts/outline_sheets.py run KEY.json OUT`: the row, the place in it, the two words on
sides A and B drawn at random, and `role` saying which side is whose (the key is for the evaluator; the
sheets carry no names).  Only pairs that stand in every alignment of least cost are written: where two
alignments are equally good, which word faces which is the program's choice, and such pairs are counted and
withheld.  --planted N adds N places where both readings have the same word, shown against the
other word of a real dispute, for both kinds of word in turn, no place of the paper twice.  Such a place is an
agreement control: without a reference the agreed word is not known to be right.

No transcription is opened.  The words of both readings stand in the key file: keep it where the readings are.
"""
from __future__ import annotations

import argparse, collections, glob, json, os, random, re, sys, unicodedata

FORMULA, MARK = "$", "¤"
END = ["", "e", "en", "er", "es", "em", "n", "s", "r", "m", "t", "te", "ten", "et", "st", "ern", "nen"]
SAME, STEM, DIV, PART, DIFF, ONE = ("same word", "same stem by the suffix rule (ending or umlaut)", "written together or apart",
                                    "another word: a part of it", "another word: different", "one-letter words differ")
F_BOTH, F_MARK, M_BOTH, F_WORD, F_ONE = ("formula typed on both sides", "formula typed against a mark ¤", "mark ¤ on both sides",
                                         "formula or mark against a word", "formula or mark only one side has")
CLASSES = [SAME, STEM, DIV, PART, DIFF, ONE, F_BOTH, F_MARK, M_BOTH, F_WORD, F_ONE,
           "only the first has it: single", "only the first has it: in a run of 3 or more",
           "only the second has it: single", "only the second has it: in a run of 3 or more"]


def core(text: str) -> str:
    """The form in which two tokens are compared: '$' for a typed formula, '¤' for a mark (a formula that was
    not typed, or ink that was not read: the readings use the sign for both), lower-case letters and digits
    otherwise ('' for bare punctuation)."""
    if "$" in text:
        return FORMULA
    if "¤" in text:
        return MARK
    t = unicodedata.normalize("NFC", text).lower().replace("ß", "ss")
    return re.sub(r"[^a-zäöü0-9]", "", t)


def split_text(text: str) -> list[str]:
    """Plain text -> tokens; a stretch between dollar signs is one token."""
    out = []
    for i, piece in enumerate(re.split(r"(\$[^$]*\$)", text)):
        out += [piece] if i % 2 else piece.split()
    return out


def ending_only(a: str, b: str) -> bool:
    for x in END:
        for y in END:
            if x != y and a.endswith(x) and b.endswith(y) and a[:len(a) - len(x)] == b[:len(b) - len(y)] and len(a) - len(x) >= 2:
                return True
    um = str.maketrans("äöü", "aou")
    return a.translate(um) == b.translate(um)


def is_word(c: str) -> bool:
    return bool(c) and c not in (FORMULA, MARK)


def load(folder: str, name: str, keep_struck=False):
    """-> (tokens, rows, struck_left_out).  A token is dict(text, core, addr); addr is (pg, row, index among the
    row's tokens) for a token list and None for plain text.  rows: (pg, row) -> the row's tokens as text, in order."""
    p = os.path.join(folder, name + ".json")
    if not os.path.exists(p):
        with open(os.path.join(folder, name + ".txt"), encoding="utf-8") as f:
            toks = [dict(text=t, core=core(t), addr=None) for t in split_text(f.read())]
        return [t for t in toks if t["core"]], {}, 0
    with open(p, encoding="utf-8") as f:
        D = json.load(f)
    rows, toks, left = collections.defaultdict(list), [], 0
    for t in D["tokens"]:
        c = core(t["text"])
        if not c:
            continue
        addr = None
        if t.get("pg") is not None and t.get("row") is not None:
            r = rows[(t["pg"], t["row"])]
            addr = (t["pg"], t["row"], len(r))
            r.append("¤" if c in (FORMULA, MARK) else "".join(t["text"].split()))        # one token of the row, one piece of its text
        if t.get("struck") and not keep_struck:
            left += 1
            continue
        toks.append(dict(text=t["text"], core=c, addr=addr))
    return toks, dict(rows), left


def trace(a: list[str], b: list[str]):
    """Edit-distance alignment -> [(op, i, j)], op one of = S D I (D: only a has it, I: only b has it).
    Among the alignments of least distance the one with the most equal positions is taken (a tie between
    'substitute two, drop four' and 'drop five, keep the equal word' goes to the equal word)."""
    n, m, BIG = len(a), len(b), 10 ** 6
    D = [[j * BIG for j in range(m + 1)]]
    for i in range(1, n + 1):
        row = [i * BIG] + [0] * m
        prev = D[-1]
        ai = a[i - 1]
        for j in range(1, m + 1):
            row[j] = min(prev[j - 1] + (BIG if ai != b[j - 1] else -1), prev[j] + BIG, row[j - 1] + BIG)
        D.append(row)
    i, j, ops = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i - 1][j - 1] + (BIG if a[i - 1] != b[j - 1] else -1):
            ops.append(("=" if a[i - 1] == b[j - 1] else "S", i - 1, j - 1)); i -= 1; j -= 1
        elif j > 0 and D[i][j] == D[i][j - 1] + BIG:
            ops.append(("I", None, j - 1)); j -= 1
        else:
            ops.append(("D", i - 1, None)); i -= 1
    return ops[::-1]


BIG = 10 ** 6


def steps_from(a, b, i, j):
    """Every step the alignment may take from (i, j): (kind, i1, j1, cost).  An edit costs BIG, an equal position
    or a join earns 1: least edits first, then the most equal positions and joins."""
    n, m = len(a), len(b)
    if i < n and j < m:
        eq = a[i] == b[j]
        yield ("=" if eq else "S", i + 1, j + 1, -1 if eq else BIG)
        if not eq and is_word(a[i]) and is_word(b[j]):
            for k in (2, 3):
                if i + k <= n and all(map(is_word, a[i:i + k])) and "".join(a[i:i + k]) == b[j]:
                    yield ("J", i + k, j + 1, -1)
                if j + k <= m and all(map(is_word, b[j:j + k])) and "".join(b[j:j + k]) == a[i]:
                    yield ("J", i + 1, j + k, -1)
    if i < n:
        yield ("D", i + 1, j, BIG)
    if j < m:
        yield ("I", i, j + 1, BIG)


def align(a: list[str], b: list[str]):
    """One monotone alignment of the two sequences -> steps (kind, i0, i1, j0, j1) that cover a[i0:i1] and b[j0:j1]
    and partition both sequences in order.  Kinds: = (equal), S (one against one), D (only a), I (only b),
    J (two or three words on one side that are, written together, the one word of the other side).  Least number
    of S, D and I; among those, the most equal positions and joins."""
    n, m, INF = len(a), len(b), float("inf")
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = D[i][j]
            if d == INF:
                continue
            for kind, i1, j1, c in steps_from(a, b, i, j):
                if d + c < D[i1][j1]:
                    D[i1][j1] = d + c; back[i1][j1] = (kind, i, i1, j, j1)
    steps, i, j = [], n, m
    while (i, j) != (0, 0):
        st = back[i][j]
        steps.append(st); i, j = st[1], st[3]
    return steps[::-1]


def forced(a: list[str], b: list[str]):
    """The steps (i0, i1, j0, j1) that lie on EVERY alignment of least cost.  Where two alignments are equally good
    ('gelb blau' against 'rot': either word may face 'rot'), which word stands against which is the program's
    choice and not a finding; such a pair must not go to a judge as if it were one place.  (The second worker's
    point and method, advice/adviser/52-merge: count the best paths before and after each step.)"""
    n, m, INF = len(a), len(b), float("inf")
    best = [[INF] * (m + 1) for _ in range(n + 1)]
    after = [[0] * (m + 1) for _ in range(n + 1)]
    tight = {}
    best[n][m], after[n][m] = 0, 1
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if (i, j) == (n, m):
                continue
            opts = [(c + best[i1][j1], i1, j1) for _, i1, j1, c in steps_from(a, b, i, j)]
            best[i][j] = min(o[0] for o in opts)
            tight[(i, j)] = [(i1, j1) for c, i1, j1 in opts if c == best[i][j]]
            after[i][j] = sum(after[i1][j1] for i1, j1 in tight[(i, j)])
    before = collections.Counter({(0, 0): 1})
    must, total = set(), after[0][0]
    for i in range(n + 1):
        for j in range(m + 1):
            u = before[(i, j)]
            if not u:
                continue
            for i1, j1 in tight.get((i, j), ()):
                if u * after[i1][j1] == total:
                    must.add((i, i1, j, j1))
                before[(i1, j1)] += u
    return must


def pair_class(x: str, y: str) -> str:
    kinds = {FORMULA: "f", MARK: "m"}
    kx, ky = kinds.get(x, "w"), kinds.get(y, "w")
    if kx == ky == "f":
        return F_BOTH
    if kx == ky == "m":
        return M_BOTH
    if {kx, ky} == {"f", "m"}:
        return F_MARK
    if "w" not in (kx, ky) or kx != ky:
        return F_WORD
    if x == y:
        return SAME
    if ending_only(x, y):
        return STEM
    if len(x) < 2 or len(y) < 2:
        return ONE
    if x.startswith(y) or y.startswith(x) or x.endswith(y) or y.endswith(x):
        return PART
    return DIFF


def classify(A: list[dict], B: list[dict]):
    """-> [(class, i0, i1, j0, j1)]: every token of both sequences in exactly one entry, in order."""
    a, b = [t["core"] for t in A], [t["core"] for t in B]
    steps, out, k = align(a, b), [], 0
    while k < len(steps):
        kind, i0, i1, j0, j1 = steps[k]
        if kind in ("=", "S"):
            out.append((pair_class(a[i0], b[j0]), i0, i1, j0, j1)); k += 1
        elif kind == "J":
            out.append((DIV, i0, i1, j0, j1)); k += 1
        else:                                               # a stretch that one side alone has
            e = k
            while e < len(steps) and steps[e][0] == kind:
                e += 1
            seq, side = (a, "first") if kind == "D" else (b, "second")
            pos = lambda st: st[1] if kind == "D" else st[3]
            run = "in a run of 3 or more" if sum(is_word(seq[pos(st)]) for st in steps[k:e]) >= 3 else "single"
            for st in steps[k:e]:
                out.append(((f"only the {side} has it: {run}" if is_word(seq[pos(st)]) else F_ONE),) + st[1:])
            k = e
    ci = cj = 0
    for _, i0, i1, j0, j1 in out:                           # the entries partition both sequences, in order
        assert (i0, j0) == (ci, cj) and i1 >= i0 and j1 >= j0 and (i1 > i0 or j1 > j0)
        ci, cj = i1, j1
    assert (ci, cj) == (len(a), len(b))
    return out


def runs_of(tokens):
    """Letter-or-digit runs of the word tokens, case folded (the second worker's unit: 'x-achse' is two)."""
    return [r for t in tokens if is_word(t["core"]) for r in re.findall(r"[^\W_]+", unicodedata.normalize("NFC", t["text"]).casefold())]


def names_of(first: str, second: str, only=None):
    f = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(first, "*.json"))}
    s = {os.path.splitext(os.path.basename(p))[0] for e in ("json", "txt") for p in glob.glob(os.path.join(second, "*." + e))}
    both = sorted(f & s)
    if only:
        both = [n for n in both if n in only]
    return both, sorted(f - s), sorted(s - f)


def compare(first, second, names, keep_struck=False):
    """-> per page: dict(name, A, B, rows, classes, struck_left_out, distance, longer)."""
    pages = []
    for n in names:
        A, rows, left = load(first, n, keep_struck)
        B, _, left_b = load(second, n, keep_struck)
        cl = classify(A, B)
        wa = [t["core"] for t in A if is_word(t["core"])]
        wb = [t["core"] for t in B if is_word(t["core"])]
        dist = sum(op != "=" for op, _, _ in trace(wa, wb))
        ra, rb = runs_of(A), runs_of(B)
        pages.append(dict(name=n, A=A, B=B, rows=rows, classes=cl, forced=forced([t["core"] for t in A], [t["core"] for t in B]),
                          struck=left + left_b, words_first=len(wa), words_second=len(wb), distance=dist,
                          runs_distance=sum(op != "=" for op, _, _ in trace(ra, rb)), runs_longer=max(len(ra), len(rb))))
    return pages


def tally(pages):
    T = collections.Counter()
    for p in pages:
        T.update(c[0] for c in p["classes"])
    return T


def report(pages, per_page=False):
    T = tally(pages)
    wf, ws = sum(p["words_first"] for p in pages), sum(p["words_second"] for p in pages)
    d, longer = sum(p["distance"] for p in pages), sum(max(p["words_first"], p["words_second"]) for p in pages)
    lines = [f"pages {len(pages)} | words: first {wf}, second {ws} | struck words left out {sum(p['struck'] for p in pages)}"]
    for c in CLASSES:
        lines.append(f"{T[c]:6d}  {c}")
    same = T[SAME]
    if wf and ws:
        lines.append(f"same word: {100 * same / wf:.1f} % of the first reading's words, {100 * same / ws:.1f} % of the second's")
        lines.append(f"word edit distance over the longer sequence, summed over pages: {d} / {longer} = {100 * d / max(1, longer):.1f} %")
        rd, rl = sum(p["runs_distance"] for p in pages), sum(p["runs_longer"] for p in pages)
        lines.append(f"the same over letter-or-digit runs (a hyphenated word is two): {rd} / {rl} = {100 * rd / max(1, rl):.1f} %")
    tied = collections.Counter(c for p in pages for c, i0, i1, j0, j1 in p["classes"] if c in (DIFF, PART, STEM) and (i0, i1, j0, j1) not in p["forced"])
    lines.append("pairs whose partner depends on a tie of the alignment (counted above, not sent to a judge): "
                 + (", ".join(f"{v} of {T[c]} '{c}'" for c, v in tied.items()) or "none"))
    if per_page:
        for p in pages:
            t = collections.Counter(c[0] for c in p["classes"])
            lines.append(f"  {p['name']}: first {p['words_first']}, second {p['words_second']}, same {t[SAME]}, another word "
                         f"{t[DIFF] + t[PART]}, same stem {t[STEM]}, distance {p['distance']}")
    return lines, T


def build_key(pages, run, per_judge=20, seed=34, planted=0, forms=False):
    rnd = random.Random(seed)
    want = {DIFF: "different", PART: "part"}
    if forms:
        want[STEM] = "stem"
    items, pairs, agree, withheld = [], [], collections.defaultdict(list), collections.Counter()
    for p in pages:
        for c, i0, i1, j0, j1 in p["classes"]:
            if i1 - i0 != 1 or j1 - j0 != 1 or p["A"][i0]["addr"] is None:
                continue
            if (i0, i1, j0, j1) not in p["forced"]:               # which word faces which depends on a tie: not one place
                withheld[want.get(c, "agreement" if c == SAME else None)] += 1
                continue
            pg, row, idx = p["A"][i0]["addr"]
            toks = list(p["rows"][(pg, row)])
            toks[idx] = "____"
            base = dict(page=p["name"], addr=[pg, row], index=idx, sent=" ".join(toks), run_dir=run)
            if c in want:
                x, y = p["A"][i0]["core"], p["B"][j0]["core"]
                items.append(dict(base, kind=want[c], words=dict(first=x, second=y)))
                if c != STEM:
                    pairs.append((x, y))
            elif c == SAME and len(p["A"][i0]["core"]) >= 3:
                agree[p["A"][i0]["core"]].append(base)
    # planted places: a word BOTH readings have (agreed; not known to be right), shown against the other word of a real dispute
    plants, seen, used = [], set(), set()
    cand = [(x, y, "first") for x, y in pairs if agree.get(x)] + [(y, x, "second") for x, y in pairs if agree.get(y)]
    rnd.shuffle(cand)
    for agreed, other, whose in cand:                                # the two kinds of word in turn, as far as they last
        if len(plants) >= planted:
            break
        if (agreed, other) in seen or (plants and sum(q["agreed_kind"] == whose for q in plants) > len(plants) / 2 and any(w != whose for _, _, w in cand)):
            continue
        free = [b for b in agree[agreed] if (b["page"], tuple(b["addr"]), b["index"]) not in used]      # a place of the paper is used once
        if not free:
            continue
        seen.add((agreed, other))
        base = rnd.choice(free)
        used.add((base["page"], tuple(base["addr"]), base["index"]))
        plants.append(dict(base, kind="planted", agreed_kind=whose, words=dict(agreed=agreed, other=other)))
    for it in items + plants:
        a, b = list(it["words"].items())
        if rnd.random() < 0.5:
            a, b = b, a
        it["cand"] = {"A": a[1], "B": b[1]}
        it["role"] = {"A": a[0], "B": b[0]}
    allit = items + plants
    rnd.shuffle(allit)
    nj = max(1, -(-len(allit) // per_judge))
    for n, it in enumerate(allit):
        it["id"] = f"j{n % nj}-{n // nj + 1:02d}"
    build_key.withheld = {k: v for k, v in withheld.items() if k}
    return allit


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("count", "key"):
        p = sub.add_parser(c)
        p.add_argument("first"); p.add_argument("second"); p.add_argument("--names"); p.add_argument("--keep-struck", action="store_true")
        if c == "count":
            p.add_argument("--per-page", action="store_true"); p.add_argument("--json")
        else:
            p.add_argument("--run", required=True); p.add_argument("--out", required=True); p.add_argument("--per-judge", type=int, default=20)
            p.add_argument("--seed", type=int, default=34); p.add_argument("--planted", type=int, default=0); p.add_argument("--forms", action="store_true")
    a = ap.parse_args(argv)
    names, only_f, only_s = names_of(a.first, a.second, set(a.names.split(",")) if a.names else None)
    if only_f or only_s:
        print(f"pages only the first has: {len(only_f)} | only the second: {len(only_s)} (left out)")
    pages = compare(a.first, a.second, names, a.keep_struck)
    if a.cmd == "count":
        lines, T = report(pages, a.per_page)
        print("\n".join(lines))
        if a.json:
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(dict(pages=len(pages), classes={c: T[c] for c in CLASSES}), f, indent=1, ensure_ascii=False)
        return 0
    K = build_key(pages, os.path.abspath(a.run), a.per_judge, a.seed, a.planted, a.forms)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(K, f, indent=0, ensure_ascii=False)
    kinds = collections.Counter(it["kind"] for it in K)
    print(f"key: {len(K)} places in {len({it['id'].split('-')[0] for it in K})} packets | " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items()))
          + " | withheld because the pairing depends on a tie of the alignment: " + (", ".join(f"{k} {v}" for k, v in sorted(build_key.withheld.items())) or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
