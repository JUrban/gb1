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

`count` aligns the two word sequences of a page (edit distance; a formula is one position) and sorts every
position into one class:

    same word | form only (ending or umlaut) | written together or apart | another word (a part of it / different)
    | one-letter words | formula on both sides | formula against a word | not read (¤) on one side
    | only the first has it / only the second has it (single words, and runs of three or more counted apart:
      a run is a passage that one reading lacks or has at another place, not a misreading)

and prints the counts, the share of same words, and the word edit distance over the longer sequence (the
measure of the second worker's comparison).  Punctuation, case and ß/ss are not compared.  Struck words of
FIRST are left out unless --keep-struck.  Nothing here says which reading is right.

`key` writes the places of class "another word" (with --forms also "form only") whose word in FIRST has a row
address, as items for `scripts/outline_sheets.py run KEY.json OUT`: the row, the place in it, the two words on
sides A and B drawn at random, and `role` saying which side is whose (the key is for the evaluator; the
sheets carry no names).  --planted N adds N places where both readings have the same word, shown against the
other word of a real dispute (true word against a decoy, both kinds of word true in turn), so that a judge's
answers can be checked where the answer is known.

No transcription is opened.  The words of both readings stand in the key file: keep it where the readings are.
"""
from __future__ import annotations

import argparse, collections, glob, json, os, random, re, sys, unicodedata

FORMULA, UNREAD = "$", "¤"
END = ["", "e", "en", "er", "es", "em", "n", "s", "r", "m", "t", "te", "ten", "et", "st", "ern", "nen"]
CLASSES = ["same word", "form only (ending or umlaut)", "written together or apart", "another word: a part of it",
           "another word: different", "one-letter words differ", "formula on both sides", "formula against a word",
           "not read (¤) on one side", "only the first has it: single", "only the first has it: in a run of 3 or more",
           "only the second has it: single", "only the second has it: in a run of 3 or more"]


def core(text: str) -> str:
    """The form in which two tokens are compared: '$' for a formula, '¤' for a mark of something unread,
    lower-case letters and digits otherwise ('' for bare punctuation)."""
    if "$" in text:
        return FORMULA
    if "¤" in text:
        return UNREAD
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
    return bool(c) and c not in (FORMULA, UNREAD)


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
            r.append("¤" if c in (FORMULA, UNREAD) else "".join(t["text"].split()))        # one token of the row, one piece of its text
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


def classify(A: list[dict], B: list[dict]):
    """-> [(class, i or None, j or None)] over the alignment of the two token sequences of one page."""
    a, b = [t["core"] for t in A], [t["core"] for t in B]
    ops, out, k = trace(a, b), [], 0
    while k < len(ops):
        if ops[k][0] == "=":
            out.append(("formula on both sides" if a[ops[k][1]] == FORMULA else "same word" if is_word(a[ops[k][1]]) else None, ops[k][1], ops[k][2]))
            k += 1
            continue
        e = k
        while e < len(ops) and ops[e][0] != "=":
            e += 1
        out += window(ops[k:e], a, b)
        k = e
    return [o for o in out if o[0]]


def window(W, a, b):
    """One stretch of the alignment without an equal position."""
    out = []
    fi = [i for _, i, _ in W if i is not None]
    sj = [j for _, _, j in W if j is not None]
    fw, sw = [a[i] for i in fi], [b[j] for j in sj]
    if fw and sw and len(fw) != len(sw) and all(map(is_word, fw + sw)) and "".join(fw) == "".join(sw):
        return [("written together or apart", i, None) for i in fi[:-1]] + [("written together or apart", fi[-1], sj[-1])]
    # inside a longer stretch: a neighbouring pair that is one word on the other side
    used_i, used_j = set(), set()
    for x in range(len(fi) - 1):
        for j in sj:
            if j not in used_j and fi[x] not in used_i and fi[x + 1] not in used_i and fi[x + 1] == fi[x] + 1 \
                    and is_word(a[fi[x]]) and is_word(a[fi[x + 1]]) and a[fi[x]] + a[fi[x + 1]] == b[j]:
                out.append(("written together or apart", fi[x], j)); used_i |= {fi[x], fi[x + 1]}; used_j.add(j)
    for y in range(len(sj) - 1):
        for i in fi:
            if i not in used_i and sj[y] not in used_j and sj[y + 1] not in used_j and sj[y + 1] == sj[y] + 1 \
                    and is_word(b[sj[y]]) and is_word(b[sj[y + 1]]) and b[sj[y]] + b[sj[y + 1]] == a[i]:
                out.append(("written together or apart", i, sj[y])); used_j |= {sj[y], sj[y + 1]}; used_i.add(i)
    run_d = run_i = 0
    pend = []
    for op, i, j in W:
        if (i in used_i) or (j in used_j):
            continue
        if op == "S":
            x, y = a[i], b[j]
            if FORMULA in (x, y):
                c = "formula against a word"
            elif UNREAD in (x, y):
                c = "not read (¤) on one side"
            elif ending_only(x, y):
                c = "form only (ending or umlaut)"
            elif len(x) < 2 or len(y) < 2:
                c = "one-letter words differ"
            elif x.startswith(y) or y.startswith(x) or x.endswith(y) or y.endswith(x):
                c = "another word: a part of it"
            else:
                c = "another word: different"
            pend.append((c, i, j))
        elif op == "D":
            pend.append(("D", i, None))
        else:
            pend.append(("I", None, j))
    # one-sided positions: single, or in a run of three or more on the same side (words only; marks apart)
    k = 0
    while k < len(pend):
        c = pend[k][0]
        if c not in ("D", "I"):
            out.append(pend[k]); k += 1
            continue
        e = k
        while e < len(pend) and pend[e][0] == c:
            e += 1
        side = "first" if c == "D" else "second"
        seq = a if c == "D" else b
        words = [p for p in pend[k:e] if is_word(seq[p[1] if c == "D" else p[2]])]
        kind = "in a run of 3 or more" if len(words) >= 3 else "single"
        for p in pend[k:e]:
            w = seq[p[1] if c == "D" else p[2]]
            if is_word(w):
                out.append((f"only the {side} has it: {kind}", p[1], p[2]))
            elif w == FORMULA:
                out.append(("formula against a word", p[1], p[2]))
            else:
                out.append(("not read (¤) on one side", p[1], p[2]))
        k = e
    return out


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
        pages.append(dict(name=n, A=A, B=B, rows=rows, classes=cl, struck=left + left_b, words_first=len(wa), words_second=len(wb), distance=dist))
    return pages


def tally(pages):
    T = collections.Counter()
    for p in pages:
        T.update(c for c, _, _ in p["classes"])
    return T


def report(pages, per_page=False):
    T = tally(pages)
    wf, ws = sum(p["words_first"] for p in pages), sum(p["words_second"] for p in pages)
    d, longer = sum(p["distance"] for p in pages), sum(max(p["words_first"], p["words_second"]) for p in pages)
    lines = [f"pages {len(pages)} | words: first {wf}, second {ws} | struck words left out {sum(p['struck'] for p in pages)}"]
    for c in CLASSES:
        lines.append(f"{T[c]:6d}  {c}")
    same = T["same word"]
    if wf and ws:
        lines.append(f"same word: {100 * same / wf:.1f} % of the first reading's words, {100 * same / ws:.1f} % of the second's")
        lines.append(f"word edit distance over the longer sequence, summed over pages: {d} / {longer} = {100 * d / max(1, longer):.1f} %")
    if per_page:
        for p in pages:
            t = collections.Counter(c for c, _, _ in p["classes"])
            lines.append(f"  {p['name']}: first {p['words_first']}, second {p['words_second']}, same {t['same word']}, another word "
                         f"{t['another word: different'] + t['another word: a part of it']}, form {t['form only (ending or umlaut)']}, distance {p['distance']}")
    return lines, T


def build_key(pages, run, per_judge=20, seed=34, planted=0, forms=False):
    rnd = random.Random(seed)
    want = {"another word: different": "different", "another word: a part of it": "part"}
    if forms:
        want["form only (ending or umlaut)"] = "form"
    items, pairs, agree = [], [], collections.defaultdict(list)
    for p in pages:
        for c, i, j in p["classes"]:
            if i is None or p["A"][i]["addr"] is None:
                continue
            pg, row, idx = p["A"][i]["addr"]
            toks = list(p["rows"][(pg, row)])
            toks[idx] = "____"
            base = dict(page=p["name"], addr=[pg, row], index=idx, sent=" ".join(toks), run_dir=run)
            if c in want:
                x, y = p["A"][i]["core"], p["B"][j]["core"]
                items.append(dict(base, kind=want[c], words=dict(first=x, second=y)))
                if c != "form only (ending or umlaut)":
                    pairs.append((x, y))
            elif c == "same word" and len(p["A"][i]["core"]) >= 3:
                agree[p["A"][i]["core"]].append(base)
    plants = []
    cand = [(x, y, "first") for x, y in pairs if agree.get(x)] + [(y, x, "second") for x, y in pairs if agree.get(y)]
    rnd.shuffle(cand)
    seen = set()
    for true, decoy, whose in cand:                                  # alternate the two kinds of word as far as they last
        if len(plants) >= planted:
            break
        if (true, decoy) in seen or (plants and sum(q["true_kind"] == whose for q in plants) > len(plants) / 2 and any(w != whose for _, _, w in cand)):
            continue
        seen.add((true, decoy))
        base = rnd.choice(agree[true])
        plants.append(dict(base, kind="planted", true_kind=whose, words=dict(true=true, decoy=decoy)))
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
    print(f"key: {len(K)} places in {len({it['id'].split('-')[0] for it in K})} packets | " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
