"""Finite matrix finder: tables + designated set in which all given axioms hold, detachment is sound, and one formula fails."""
import itertools, time, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prover import parse, atoms
def find(axioms, bad, n, nd, limit=20, seed=None):
    import random
    rnd = random.Random(seed)
    D = set(range(nd)); t0 = time.time(); tab = {}; dom = {}
    ax = [parse(a) for a in axioms]; bad = parse(bad)
    ops = set()
    def coll(f):
        if f[0] != "var":
            ops.add((f[0], len(f) - 1)); [coll(g) for g in f[1:]]
    for f in ax + [bad]: coll(f)
    for o, k in ops:
        for c in itertools.product(range(n), repeat=k): dom[(o,) + c] = frozenset(range(n))
    for x in D:
        for y in range(nd, n): dom[("imp", x, y)] = frozenset(range(nd, n))
    def ev(f, v, top=False):
        if f[0] == "var": return v[f[1]], None
        a = []
        for g in f[1:]:
            x, c = ev(g, v)
            if c: return None, (c[0], False)
            a.append(x)
        c = (f[0],) + tuple(a)
        return (tab[c], None) if c in tab else (None, (c, top))
    good, evil = frozenset(range(nd)), frozenset(range(nd, n))
    insts = []
    for f in ax:
        for vs in itertools.product(range(n), repeat=len(atoms(f))): insts.append((f, dict(zip(sorted(atoms(f)), vs)), good))
    watch = {c: [] for c in dom}; node = [0]
    def place(i, trail):
        f, v, want = i; x, c = ev(f, v, True)
        if c is None: return x in want
        cell, top = c; watch[cell].append(i); trail.append(("w", cell))
        if top and not dom[cell] <= want:
            trail.append(("d", cell, dom[cell])); dom[cell] = dom[cell] & want
            return bool(dom[cell])
        return True
    def undo(trail):
        for e in reversed(trail):
            if e[0] == "w": watch[e[1]].pop()
            elif e[0] == "d": dom[e[1]] = e[2]
            else: del tab[e[1]]
    def rec():
        node[0] += 1
        if time.time() - t0 > limit: raise TimeoutError
        best = None; bk = None
        for c in dom:
            if c in tab: continue
            k = (len(dom[c]), -len(watch[c]))
            if bk is None or k < bk: best, bk = c, k
        if best is None: return True
        vals = sorted(dom[best])
        if seed is not None: rnd.shuffle(vals)
        for x in vals:
            tr = [("t", best)]; tab[best] = x
            if all(place(i, tr) for i in watch[best][:]) and rec(): return True
            undo(tr)
        return False
    for vs in itertools.product(range(n), repeat=len(atoms(bad))):
        tr = []
        if all(place(i, tr) for i in insts + [(bad, dict(zip(sorted(atoms(bad)), vs)), evil)]) and rec():
            return {"n": n, "nd": nd, "tab": dict(tab)}
        undo(tr); 
    return None
def tables(m):
    out = {}
    for c, x in m["tab"].items():
        out.setdefault(c[0], {})[c[1] if len(c) == 2 else c[1:]] = x
    return out
if __name__ == "__main__":
    SI = ["((A->B)->C)->(~A->C)", "((A->B)->C)->(B->C)", "(~A->C)->((B->C)->((A->B)->C))","A->A","~A->(A->B)","(A->(A->B))->(A->B)"]
    for goal in sys.argv[1:]:
        for n, nd in ((3,1),(4,1),(4,2),(4,3),(5,1),(5,2),(5,3)):
            t=time.time()
            try: r = find(SI, goal, n, nd, 8)
            except TimeoutError: r = "time"
            print(goal, n, nd, r if r in (None,"time") else tables(r), round(time.time()-t,1), flush=True)
            if r not in (None,"time"): break
