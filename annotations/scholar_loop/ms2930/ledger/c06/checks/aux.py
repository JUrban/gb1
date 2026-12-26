"""Tables, small Kripke frames, normal proofs, search for derivations in ->."""
import itertools
from deriv import *
from logic import matrix_taut, matrix_value, taut, mp, subst
NM = {"imp": "imp", "and": "and", "or": "or", "iff": "iff", "not": "not"}
def stored():
    out = []
    for l in open(os.path.join(HERE, "tables.txt")):
        X, n, D, omit, cells = l.rstrip("\n").split("\t"); T = {}
        for c in cells.split():
            k, v = c.split(":"); k = k.split(","); a = tuple(map(int, k[1:]))
            T.setdefault(k[0], {})[a if len(a) > 1 else a[0]] = int(v)
        out.append((X, int(n), {int(d) for d in D}, omit.split(","), T))
    return out
def mp_closed(T, n, D): return all(y in D for x in D for y in range(n) if T["imp"][x, y] in D)
def independent(X, others, omit=None):
    """is there a stored table in which detachment keeps D, all `others` are valid and X is not?"""
    for Y, n, D, om, T in stored():
        if Y != X or not mp_closed(T, n, D): continue
        try:
            if matrix_taut(AX[X], T, D, range(n)) and all(matrix_taut(AX[o], T, D, range(n)) is None for o in others): return n
        except (KeyError, ValueError): continue
    return None
# ---- page 24
V3 = "wuf"
def imp3():
    """the equations of r20-r22, entered one by one; returns the table and the clashes"""
    T = {}; clash = []
    def put(a, b, c):
        if T.setdefault((a, b), c) != c: clash.append((a, b))
    for A in V3: put(A, "w", "w"); put("w", A, A); put(A, A, "w"); put("f", A, "w")
    put("u", "f", "f"); return T, clash
def andor3():
    a, o, clash = {}, {}, []
    def put(T, x, y, c):
        for k in ((x, y), (y, x)):
            if T.setdefault(k, c) != c: clash.append(k)
    for A in V3: put(a, A, A, A); put(o, A, A, A); put(a, A, "w", A); put(o, A, "f", A); put(a, A, "f", "f"); put(o, A, "w", "w")
    return a, o, clash
def tab3():
    a, o, _ = andor3(); T = {"imp": imp3()[0], "and": a, "or": o}
    T["iff"] = {(x, y): a[T["imp"][x, y], T["imp"][y, x]] for x in V3 for y in V3}; return T
# ---- Kripke frames
FR = {"point": (1, []), "chain2": (2, [(0, 1)]), "chain3": (3, [(0, 1), (0, 2), (1, 2)]), "fork": (3, [(0, 1), (0, 2)]),
      "chain4": (4, [(i, j) for i in range(4) for j in range(i + 1, 4)]), "three tips": (4, [(0, 1), (0, 2), (0, 3)]),
      "fork, one long": (4, [(0, 1), (0, 2), (0, 3), (1, 3)]), "diamond": (4, [(0, 1), (0, 2), (0, 3), (1, 3), (2, 3)])}
def heyting(fr):
    n, r = FR[fr]; up = {i: frozenset([i] + [b for a, b in r if a == i]) for i in range(n)}
    E = [frozenset(c) for k in range(n + 1) for c in itertools.combinations(range(n), k)]; E = [e for e in E if all(up[i] <= e for i in e)]
    imp = {(x, y): frozenset(i for i in range(n) if up[i] & x <= y) for x in E for y in E}
    T = {"imp": imp, "and": {(x, y): x & y for x in E for y in E}, "or": {(x, y): x | y for x in E for y in E}}
    T["iff"] = {(x, y): imp[x, y] & imp[y, x] for x in E for y in E}; return T, E, {frozenset(range(n))}
def refuting_frame(s):
    for fr in FR:
        T, E, D = heyting(fr)
        if matrix_taut(s, T, D, E): return fr
    return None
def inhabit(s, depth=6):
    """a lambda term of type s (pure ->), or None: search for long normal forms up to a depth"""
    c = [0]
    def go(ctx, g, d):
        vs = []
        while g[0] == "imp":
            c[0] += 1; v = "v%d" % c[0]; vs.append(v); ctx = ctx + [(v, g[1])]; g = g[2]
        if d == 0: return None
        for v, t in ctx:
            args = []
            while t[0] == "imp": args.append(t[1]); t = t[2]
            if t != g: continue
            out = v
            for a in args:
                r = go(ctx, a, d - 1)
                if r is None: break
                out += " (%s)" % r
            else: return ("\\%s. " % " ".join(vs) if vs else "") + out
        return None
    for d in range(1, depth + 1):
        r = go([], parse(s) if isinstance(s, str) else s, d)
        if r: return r
    return None
def closure(prem):
    """formulas reached from the premises by repetition and detachment"""
    S = set(prem); more = True
    while more:
        more = False
        for x in list(S):
            if x[0] == "imp" and x[1] in S and x[2] not in S: S.add(x[2]); more = True
    return S
def right_nested(f):
    while f[0] == "imp":
        if f[1][0] != "var": return False
        f = f[2]
    return True
def genuine(s, simple=True, extra=()):
    """is s = P1->(...->(Pk->E)) with E reached from the P's (simple: premises only of the forms r06-r08)?"""
    f = parse(s) if isinstance(s, str) else s; P = []
    while f[0] == "imp":
        P.append(f[1]); f = f[2]
        if simple and not right_nested(P[-1]): return False
        if f in closure(P + list(extra)): return True
    return False
def linear(axioms, lemmas, last):
    """expand a derivation into its list of formulas, every substitution written out; returns the list with reasons"""
    def subterm(src):
        t = pt(src)
        def ex(t): return (ex(pt(lemmas[t])) if t in lemmas else t) if isinstance(t, str) else (t[0], ex(t[1]), ex(t[2]))
        return ex(t)
    t = subterm(last); s = {}; nodes = []
    def go(t):
        if isinstance(t, str): f = rename(parse(axioms[t]), {}); nodes.append((f, t)); return f, len(nodes) - 1
        f, i = go(t[1]); a, j = go(t[2]); r = fresh(); assert unify(f, ("imp", a, r), s); nodes.append((r, (i, j))); return r, len(nodes) - 1
    go(t); m = {}
    def nm(t): return ("var", m.setdefault(t[1], "ABCDEFGH"[len(m)] if len(m) < 8 else "X%d" % len(m))) if t[0] == "var" else (t[0],) + tuple(nm(x) for x in t[1:])
    nm(res(nodes[-1][0], s)); return [(nm(res(f, s)), why) for f, why in nodes]
def check_linear(L, axioms):
    for f, why in L:
        if isinstance(why, str):
            if instance_of(f, parse(axioms[why])) is None: return False
        elif not mp(L[why[1]][0], L[why[0]][0], f): return False
    return True
class Rec(System):
    """a System that also remembers the terms of the lemmas"""
    def prove(self, name, formula, src):
        self.__dict__.setdefault("src", {})[name] = src; return super().prove(name, formula, src)
