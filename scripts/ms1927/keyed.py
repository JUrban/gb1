#!/usr/bin/env python
"""Where two readers typed a formula of the 1927 notebook differently and the notebook's draft transcription has
that formula: whose is it?  Evaluator: opens the answer key and prints sums, never a word or a formula.

    keyed.py PLAN.json RUN=LISTS [RUN=LISTS ...] [--verdicts SCORE.json] [--out SUMS.json] [--show]

PLAN.json: {block: {"run": RUN, "map": MAPPING.json}} as for `collate.py score-plan`; LISTS: the folder of collated
token lists of that run with the second reading of the formulas (`formula_check.py`), one file a page.  A formula of
the lists is set against the formula of the draft that the alignment of words and formulas gives it
(`collate.align_mixed`, as the scorer of 25 Dec 2026 did).  Counted, for every place where the second reader typed
another formula than the first:

* what the two typings differ in (`formulas.differ_in`: the style of letters, where the formula ends, signs);
* whose formula the draft has sign for sign, and which of the two is nearer to it (signs to change);
* where the two differ in the style of letters alone: letter by letter, whose letter the draft has there;
* with a third typing in the lists (`third.py apply`): whether the draft has that one;
* with `--verdicts` (the stored result of `arbiter.py score`): what the draft has where the reader of the argument
  required one of the two.

`--show` prints the places one by one and is refused when a block of the plan is held back (`marks.BLOCKS`).
The draft is a transcription, not the ink: it has slips and typing habits of its own (notebook, H13: of seven
formulas on which two readers agreed against it, a judge found the readers' form in the ink at four).
"""
from __future__ import annotations
import argparse, collections, difflib, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import collate as C                                      # noqa: E402
from formulas import fnorm, dist, plain_letters, differ_in, fit   # noqa: E402

FORMULA = re.compile(r"^\$[^$]+\$$")
KINDS = ("style", "ends", "ends and style", "signs")
german = lambda sign: sign[:2] == "FR" and len(sign) == 3


first_typing = C.first_reading                         # the collator's formula as it stood before a later stage changed the printed one


def letter_votes(F, S, K):
    """Two typings with the same signs but for the style of letters, and the key: for every letter the two type in
    different styles, whose the key has there -> list of 'first' | 'second' | 'another' | 'not there'.  The key's
    letters are found through the common runs of the three with the style taken off."""
    pf, pk = plain_letters(F), plain_letters(K); to = {}
    for a, b, n in difflib.SequenceMatcher(None, pf, pk, autojunk=False).get_matching_blocks():
        to.update((a + d, b + d) for d in range(n))
    out = []
    for i, (x, y) in enumerate(zip(F, S)):
        if x != y:
            k = K[to[i]] if i in to else None
            out.append("not there" if k is None else "first" if k == x else "second" if k == y else "another")
    return out


def judge_place(K, first, second, third=None):
    """One place where two typings differ, against the key's symbols K -> a record of sums-ready words."""
    F, S = tuple(fnorm(first) or ()), tuple(fnorm(second) or ()); K = tuple(K)
    kind = differ_in(first, second)[0]; dF, dS = dist(list(K), list(F)), dist(list(K), list(S))
    r = dict(kind=kind, long=len(F) >= C.SECOND_FROM, key="first" if K == F else "second" if K == S else "neither",
             nearer="first" if dF < dS else "second" if dS < dF else "as near", letters_apart="first" if plain_letters(K) == plain_letters(F) else
             "second" if plain_letters(K) == plain_letters(S) else "neither")
    if kind == "style":
        v = letter_votes(F, S, K); r["letters"] = v
        r["first_german"] = sum(german(x) and not german(y) for x, y in zip(F, S) if x != y); r["second_german"] = sum(german(y) and not german(x) for x, y in zip(F, S) if x != y)
        r["style"] = "first" if v and set(v) == {"first"} else "second" if v and set(v) == {"second"} else "mixed or not there"
    if kind in ("ends", "ends and style"):
        lo, sh = (F, S) if len(F) >= len(S) else (S, F); who = "first" if len(F) >= len(S) else "second"; r["longer"] = who
        r["key_has"] = ("the longer" if K == lo else "the shorter" if K == sh else "the longer whole, and more" if len(K) > len(lo) and fit(lo, K) == 0 else
                        "more than the shorter, less than the longer" if len(sh) < len(K) < len(lo) and fit(sh, K) == 0 and fit(K, lo) == 0 else "another")
    if third is not None:
        T = tuple(fnorm(third) or ()); dT = dist(list(K), list(T)); r["third"] = "key" if T == K else "not"
        r["third_nearest"] = dT < min(dF, dS)
    return r


def reading(pages, lists):
    H = []
    for n in pages:
        for i, t in enumerate(lists[n]):
            if t["struck"]:
                continue
            for part in re.findall(r"\$[^$]*\$|[^$]+", t["text"]):
                if part.startswith("$") and len(part) > 1:
                    f = fnorm(part)
                    if f:
                        H.append(("m", tuple(f), part, True, t if FORMULA.match(t["text"]) else None, n, i))
                else:
                    for piece in re.split(r"(¤)", part):
                        H += [("m", ("¤",), "¤", True, None, n, i)] if piece == "¤" else [("w", w, w, True, None, n, i) for w in C.S.words(piece)]
    return H


def paired(plan, folders):
    """[(run, block, key symbols, token, page name, index in the page's list)] for the formulas the alignment pairs."""
    key, out = None, []
    for b, v in sorted(plan.items(), key=lambda x: int(x[0])):
        if v["run"] not in folders:
            continue
        C.setup(os.path.join(HERE, "data/ms1927", v["run"]), os.path.join(HERE, v["map"]))
        key = key or C.answer_key()
        C.a.ref, C.a.refnc, C.a.fkey = key; C.a.nums = [x["page"] for x in C.a.ref]; b = int(b)
        if str(b) not in C.a.fkey:
            continue
        lists = {}
        for n in C.block_pages(b):
            f = os.path.join(folders[v["run"]], f"{n}.json")
            lists[n] = json.load(open(f, encoding="utf-8"))["tokens"] if os.path.exists(f) else C.run_lists()[n]
        R = C.mixed_key(b); H = reading(C.block_pages(b), lists); pos = lambda X: [x[1] if x[0] == "w" else "¤" for x in X]
        for rf, rt, hf, ht, _ in C.S.pieces(pos(R), pos(H), 2, 15)[1]:
            for i, j in C.align_mixed(R[rf:rt], [h[:4] for h in H[hf:ht]]):
                if i is None or j is None or R[rf + i][0] != "m":
                    continue
                h = H[hf + j]
                if h[0] == "m" and h[1] != ("¤",) and h[4] is not None:
                    out.append((v["run"], b, R[rf + i][1], h[4], h[5], h[6]))
    return out


def place_names(lists, V, AR):
    """{(page name, index in its list): the name H92 gave the place} for every formula whose first reading is the
    one H92 asked about.  Not through `arbiter.asked_places`: that leaves out a place a later stage has settled
    (a third typing, the style rule, pieces joined), and its verdict with it (the other worker's note 116)."""
    out = {}
    for n, L in lists.items():
        for i, t in enumerate(L["tokens"]):
            if t["struck"] or not AR.formula_token(t) or t.get("second") is None:
                continue
            name = f"p{L['page']:03d}_l{t['row']:02d}_f{AR.ordinal(L['tokens'], n, i)}"
            if name in V and AR.norm(V[name]["first"]) == AR.norm(first_typing(t)):
                out[(n, i)] = name
    return out


def off_the_key(K, F):
    """How a formula that two readers typed alike differs from the draft's (H109): None where it does not; `style`
    (the alphabet of letters alone), `ends` (one is a run of signs inside the other), `ends and style`, or
    `signs: 1`, `signs: 2-3`, `signs: 4+` (signs to change, letter styles not counted)."""
    K, F = list(K), list(F)
    if K == F:
        return None
    k, f = plain_letters(K), plain_letters(F)
    if k == f:
        return "style"
    inside = lambda a, b: len(a) < len(b) and any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1))
    if inside(k, f) or inside(f, k):
        return "ends" if (inside(K, F) or inside(F, K)) else "ends and style"
    d = dist(k, f)
    return "signs: 1" if d <= 1 else "signs: 2-3" if d <= 3 else "signs: 4+"


def sums(records):
    """Counts over the records of `judge_place` (and the agreed formulas) -> nested dict of numbers only."""
    out = collections.OrderedDict()
    for size in ("long", "short", "all"):
        rs = [r for r in records if size == "all" or r.get("long") == (size == "long")]; d = out[size] = collections.OrderedDict()
        ag = [r for r in rs if r["kind"] == "agreed"]; d["two readings the same"] = dict(formulas=len(ag), as_the_key=sum(r["key"] == "first" for r in ag))
        for name, part in (("first reader's certainty under 80", [r for r in ag if not r.get("sure", True)]), ("first reader's certainty 80 or more", [r for r in ag if r.get("sure", True)])):
            d["two readings the same, " + name] = dict(formulas=len(part), as_the_key=sum(r["key"] == "first" for r in part))     # H113: is the mark of an unsure first reader earned where a second reader typed the same?
        off = collections.Counter(r["off"] for r in ag if r.get("off"))
        if off:
            d["two readings the same, not as the key: how"] = dict(sorted(off.items()), places=sum(off.values()))
        nn = [r for r in rs if r["kind"] == "none"]; d["the second reader has none"] = dict(formulas=len(nn), as_the_key=sum(r["key"] == "first" for r in nn))
        for k in KINDS + ("any",):
            ks = [r for r in rs if r["kind"] in KINDS and (k == "any" or r["kind"] == k)]; c = collections.Counter()
            for r in ks:
                c["places"] += 1; c["key = " + r["key"]] += 1; c["nearer the " + r["nearer"] if r["nearer"] != "as near" else "as near"] += 1
                c["letters apart, key = " + r["letters_apart"]] += 1
                if "style" in r:
                    c["style: the key has the " + r["style"]] += 1
                    for v in r["letters"]:
                        c["letter: " + v] += 1
                    c["letters German in the first only"] += r["first_german"]; c["letters German in the second only"] += r["second_german"]
                if "key_has" in r:
                    c[f"the {r['longer']} is longer; the key has {r['key_has']}"] += 1
                if "third" in r:
                    c["with a third typing"] += 1; c["third typing = key"] += r["third"] == "key"; c["third typing nearest to the key"] += bool(r["third_nearest"])
                    c[f"third typing: key = {r['key']}"] += 1
                if r.get("argument"):
                    c[f"argument required the {r['argument']}: key = {r['key']}"] += 1
                    c[f"argument required the {r['argument']}: nearer the {r['nearer']}" if r["nearer"] != "as near" else f"argument required the {r['argument']}: as near"] += 1
            d["differ in: " + k] = dict(sorted(c.items()))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan"); ap.add_argument("lists", nargs="+", help="RUN=FOLDER"); ap.add_argument("--verdicts"); ap.add_argument("--out"); ap.add_argument("--show", action="store_true")
    a = ap.parse_args(); plan = json.load(open(a.plan)); folders = dict(x.split("=", 1) for x in a.lists)
    import marks as MK
    held = sorted(int(b) for b in plan if int(b) in MK.BLOCKS and plan[b]["run"] in folders)
    if a.show and held:
        sys.exit(f"--show refused: blocks {held} of the plan are held back")
    V = {}
    if a.verdicts:
        import third as TH
        V = TH.verdicts(a.verdicts)
    names = {}                                                # the names H92 gave the places, to find its verdicts
    if V:
        import arbiter as AR
        for build in sorted({os.path.dirname(os.path.abspath(f)) for f in folders.values()}):
            if os.path.isdir(os.path.join(build, "v79")):       # a build of rebuild_edition.sh: the lists H92 named its places in
                names.update(place_names(MK.load_lists(build), V, AR))
    by_run = collections.defaultdict(list); alphabet = collections.defaultdict(collections.Counter)
    for run, b, K, t, n, i in paired(plan, folders):
        sec = t.get("second"); first = first_typing(t); F = tuple(fnorm(first) or ())
        g = alphabet[run]; g["formulas paired with the draft"] += 1; g["German letters in the draft's"] += sum(map(german, K)); g["German letters in the first reader's"] += sum(map(german, F))
        g["formulas with a German letter in the draft"] += any(map(german, K)); g["German letters both have at the same place"] += sum(german(x) and x == y for x, y in zip(K, F)) if len(K) == len(F) else 0
        if sec is None:
            continue
        if sec["same"] or not sec["text"]:
            by_run[run].append(dict(kind="agreed" if sec["same"] else "none", long=len(F) >= C.SECOND_FROM, key="first" if tuple(K) == F else "neither", off=off_the_key(K, F), sure=(t.get("cert") or 0) >= 80)); continue
        r = judge_place(K, first, sec["text"], (t.get("third_typing") or {}).get("text"))
        v = V.get(names.get((n, i)))
        if v and v["argument"] in ("first", "second"):
            r["argument"] = v["argument"]
        by_run[run].append(r)
        if a.show:
            print(f"block {b} {n} row {t['row']}: key {' '.join(K)} | first {first} | second {sec['text']} | {r['kind']}; key = {r['key']}")
    res = collections.OrderedDict()
    for run in list(by_run) + ["together"]:
        rs = by_run[run] if run != "together" else [r for x in by_run.values() for r in x]
        res[run] = dict(blocks=sorted(int(b) for b in plan if plan[b]["run"] in folders and (run == "together" or plan[b]["run"] == run)), sums=sums(rs),
                        alphabet=dict(alphabet[run]) if run != "together" else dict(sum((collections.Counter(x) for x in alphabet.values()), collections.Counter())))
    for run, d in res.items():
        print(f"== {run}: blocks {d['blocks']}")
        print("   " + "; ".join(f"{k} {v}" for k, v in sorted(d["alphabet"].items())))
        for size, s in d["sums"].items():
            print(f" {size}:")
            for k, c in s.items():
                if c.get("formulas") or c.get("places"):
                    print(f"   {k}: " + "; ".join(f"{x} {y}" for x, y in c.items()))
    if a.out:
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
