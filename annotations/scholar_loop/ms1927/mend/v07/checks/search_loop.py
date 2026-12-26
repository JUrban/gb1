"""Search (its result is checked in run_all.py, K07 and K08): clauses over B, D and side letters; rule 1 contains not-D, B; rule 2 contains not-B, D."""
import itertools, sys, random, time
def unsat(cl, n):
    """clauses = sets of (letter index, sign)"""
    return not any(all(any(v >> i & 1 == sg for i, sg in c) for c in cl) for v in range(1 << n))
def splits(cl, n, X):
    """give the letter X two names (rule 1 and rule 2 different): still contradictory?"""
    occ = [i for i, c in enumerate(cl) if any(l == X for l, _ in c)]; rest = [i for i in occ if i > 1]
    for bits in itertools.product((0, 1), repeat=len(rest)):
        new = {0: 0, 1: 1, **dict(zip(rest, bits))}
        if unsat([frozenset((n if l == X and new[i] else l, sg) for l, sg in c) for i, c in enumerate(cl)], n + 1): return True
    return False
def search(n, size, sec, seed=1):
    r = random.Random(seed); t0 = time.time(); found = None; tried = 0
    allc = [frozenset((i, sg) for i, sg in enumerate(c) if sg < 2) for c in itertools.product((0, 1, 2), repeat=n)]
    allc = [c for c in allc if c]
    r1 = [c for c in allc if (1, 0) in c and (0, 1) in c]; r2 = [c for c in allc if (0, 0) in c and (1, 1) in c]
    while time.time() - t0 < sec:
        cl = [r.choice(r1), r.choice(r2)]; cl += r.sample([c for c in allc if c not in cl], r.randint(2, size))
        if not unsat(cl, n): continue
        for c in list(cl[2:]):
            k = [d for d in cl if d is not c]
            if unsat(k, n): cl = k
        if not (unsat(cl, n)) or unsat(cl[1:], n) or unsat(cl[:1] + cl[2:], n): continue
        tried += 1
        if found and len(cl) >= len(found): continue
        if not splits(cl, n, 0) and not splits(cl, n, 1): found = cl
    return found, tried
if __name__ == "__main__":
    n, size, sec = map(int, sys.argv[1:4]); f, t = search(n, size, sec)
    nm = "BDCEF"; print(t, f and [" v ".join(("" if sg else "-") + nm[l] for l, sg in sorted(c)) for c in f])
