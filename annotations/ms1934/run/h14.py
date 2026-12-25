"""H14: two photographs of one opening (positions 46/50 and 47/51), read by different readers.  Counts only.
usage: h14.py before            the lists as the three passes and the layout step left them
       h14.py after APPLIED     the collated lists (words; formulas of 4+ symbols; with the second reading if present)"""
import json, sys, difflib, collections
sys.path[:0] = ["/project/scripts/ms1927", "/project/scripts", "/project/src"]
import collate as C
from formulas import fnorm
R = "/project/data/ms1934/R1"; C.setup(R, R + "/map.json")
man = [m["name"] for m in json.load(open(R + "/pages.json"))]; PAIRS = [(46, 50), (47, 51)]
def words(T): return [w for w in C.wordlist(T) if "¤" not in w]
def cmp_seq(A, B):
    c = collections.Counter()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal": c["same"] += i2 - i1
        elif op == "replace": n = min(i2 - i1, j2 - j1); c["different"] += n; c["only_first"] += (i2 - i1) - n; c["only_second"] += (j2 - j1) - n
        elif op == "delete": c["only_first"] += i2 - i1
        else: c["only_second"] += j2 - j1
    return c
def report(label, c, nA, nB):
    d = c["different"] + c["only_first"] + c["only_second"]; m = (nA + nB) / 2
    print(f"{label}: first {nA}, second {nB}; same {c['same']}, different {c['different']}, only in the first {c['only_first']}, only in the second {c['only_second']}; differing {d} = {100 * d / m:.1f} % of the mean length; lower bound on the mean error {50 * d / m:.1f} %")
if sys.argv[1] == "before": L = C.run_lists()
else: L = {n: json.load(open(f"{sys.argv[2]}/{n}.json", encoding="utf-8"))["tokens"] for n in (man[k - 1] for p in PAIRS for k in p)}
tot = collections.Counter(); nA = nB = 0
for a, b in PAIRS:
    A, B = words(L[man[a - 1]]), words(L[man[b - 1]]); c = cmp_seq(A, B); report(f"words, positions {a}/{b}", c, len(A), len(B)); tot += c; nA += len(A); nB += len(B)
report("words, both pages", tot, nA, nB)
if sys.argv[1] == "after":
    # registered pairing: the formulas of a page in reading order, paired by likeness (formula_check.pair: a gap costs 1,
    # a pair its symbol edit distance over the longer length); a formula of 4+ symbols counts as the same when its
    # partner is the same symbol for symbol; one without partner counts as not the same.
    import formula_check as F
    def forms(T): return [(F.symbols(t["text"]), (t.get("second") or {}).get("same")) for t in T if not t["struck"] and F.FORMULA.match(t["text"]) and F.symbols(t["text"])]
    G = collections.Counter(); out = len(sys.argv) > 3 and sys.argv[3]
    for a, b in PAIRS:
        A, B = forms(L[man[a - 1]]), forms(L[man[b - 1]])
        print(f"formulas, positions {a}/{b}: first {len(A)} ({sum(len(x[0]) >= 4 for x in A)} of 4+ symbols), second {len(B)} ({sum(len(x[0]) >= 4 for x in B)} of 4+ symbols)")
        if out:                                          # private lists for advice/adviser/48-repeat/pair_range.py (symbols and flags only)
            for k, X in ((a, A), (b, B)): json.dump([dict(symbols=list(s), same=f) for s, f in X], open(f"{out}/h14_p{k:03d}.json", "w"))
        for i, j in F.pair([(n, x[0]) for n, x in enumerate(A)], [(n, x[0]) for n, x in enumerate(B)]):
            hit = i is not None and j is not None and A[i][0] == B[j][0]
            for side, X, n in (("first", A, i), ("second", B, j)):
                if n is None or len(X[n][0]) < 4: continue
                cls = "agreed" if X[n][1] is True else "doubtful" if X[n][1] is False else "no second reading"
                for key in ((side, "all"), ("both", "all"), (side, cls), ("both", cls)): G[key, hit] += 1
    for side in ("first", "second", "both"):
        for cls in ("all", "agreed", "doubtful", "no second reading"):
            n = G[(side, cls), True] + G[(side, cls), False]
            if n: print(f"formulas of 4+ symbols, {side} photograph{'s' if side == 'both' else ''}, {cls}: {G[(side, cls), True]} of {n} have the same formula, symbol for symbol, as partner in the other reading ({100 * G[(side, cls), True] / n:.0f} %)")
