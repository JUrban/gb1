"""Search used once: for each axiom X of I-V a finite table in which all OTHER axioms are valid and X is not.
usage: find_tables.py AXIOM n D(designated, e.g. 0 or 01) seconds [omit,omit]"""
import sys, time, random, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *
AX = {"I1": "A->(B->A)", "I2": "(A->(A->B))->(A->B)", "I3": "(A->(B->C))->(B->(A->C))", "I4": "(B->C)->((A->B)->(A->C))",
 "II1": "A&B->A", "II2": "A&B->B", "II3": "(A->B)->((A->C)->(A->B&C))", "III1": "A->A|B", "III2": "B->A|B", "III3": "(B->A)->((C->A)->(B|C->A))",
 "IV1": "(A<->B)->(A->B)", "IV2": "(A<->B)->(B->A)", "IV3": "(A->B)->((B->A)->(A<->B))",
 "V1": "(A->B)->(~B->~A)", "V2": "(A->~A)->~A", "V2b": "A->~~A", "V3": "~~A->A"}
class Need(Exception): pass
def ev(f, v, T):
    if f[0] == "var": return v[f[1]]
    a = tuple(ev(x, v, T) for x in f[1:]); k = (f[0],) + a
    if k not in T: raise Need(k)
    return T[k]
def solve(forms, n, D, T, deadline, bad=None, rnd=None, mp=False):
    """extend the partial table T so that all forms are valid (and bad fails); yields tables"""
    inst = []
    for s in forms:
        f = parse(s); names = sorted(atoms_(f))
        for vals in itertools.product(range(n), repeat=len(names)): inst.append((f, dict(zip(names, vals))))
    def rec(inst):
        if time.time() > deadline: return
        if mp:
            for x in D:
                for y in range(n):
                    if y not in D and T.get(("imp", x, y)) in D: return
        und = []; need = None
        for f, v in inst:
            try:
                if ev(f, v, T) not in D: return
            except Need as e:
                und.append((f, v)); need = need or e.args[0]
        if need is None:
            if bad is None: yield dict(T); return
            f = parse(bad); names = sorted(atoms_(f))
            for vals in itertools.product(range(n), repeat=len(names)):
                try:
                    if ev(f, dict(zip(names, vals)), T) not in D: yield dict(T); return
                except Need as e: need = e.args[0]
            if need is None: return
        vs = list(range(n)); (rnd or random).shuffle(vs)
        for x in vs:
            T[need] = x; yield from rec(und); del T[need]
    yield from rec(inst)
def atoms_(f): return {f[1]} if f[0] == "var" else set().union(*map(atoms_, f[1:]))
def find(X, n, D, secs, omit=(), seed=1):
    rnd = random.Random(seed); t0 = time.time(); dl = t0 + secs
    groups = {"I": [], "II": [], "III": [], "IV": [], "V": []}
    for k in AX:
        if k != X and k not in omit: groups[k.rstrip("1234b")].append(AX[k])
    gX = X.rstrip("1234b"); cnt = 0
    for T in solve(groups["I"], n, D, {}, dl, AX[X] if gX == "I" else None, rnd, True):
        cnt += 1; T = dict(T)
        for x in range(n):
            for y in range(n): T.setdefault(("imp", x, y), 0 if y in D else n - 1)
        ok = True
        if any(T[("imp", x, y)] in D for x in D for y in range(n) if y not in D): continue
        for g in ("II", "III", "IV", "V"):
            if not groups[g] and g != gX: continue
            for T2 in solve(groups[g], n, D, T, dl, AX[X] if g == gX else None, rnd): T = dict(T2); break
            else: ok = False; break
        if ok: return T, cnt, time.time() - t0
    return None, cnt, time.time() - t0
if __name__ == "__main__":
    X, n, D, secs = sys.argv[1], int(sys.argv[2]), {int(c) for c in sys.argv[3]}, int(sys.argv[4])
    omit = sys.argv[5].split(",") if len(sys.argv) > 5 else ["V2b"]
    T, c, t = find(X, n, D, secs, omit)
    print(X, n, D, "candidates", c, round(t, 1), "FOUND" if T else "none" + (" (time out)" if t >= secs else " (exhausted)"))
    if T:
        with open(os.path.join(HERE, "tables.txt"), "a") as fh:
            fh.write("%s\t%d\t%s\t%s\t%s\n" % (X, n, "".join(map(str, sorted(D))), ",".join(omit), " ".join("%s:%s" % (",".join(map(str, k)), v) for k, v in sorted(T.items()))))
