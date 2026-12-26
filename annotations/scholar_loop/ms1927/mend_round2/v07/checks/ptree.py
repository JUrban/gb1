"""Proof trees of number theory with quantifiers (pages 87-92), checked by the rules alone.
terms    ("0",) ("s",t) ("d",t)=delta  ("v",name)  ("c",x,B)=constant that belongs to (Ex)B
formulas ("eq",t,u) ("not",F) ("imp",F,G) ("ex",x,F,id) ("all",x,F,id)     id = mark of the quantifier (union-find class)
trees    ("taut",schema,map) ("ax",F) ("qa",x,K,t) ("qe",x,K,t) ("eq",x,K,t,u) ("mp",p,q) ("ra",p,a[,w]) ("re",p,a[,w])   a eigenvariable, w bound letter"""
import itertools
Z = ("0",); s = lambda t: ("s", t); d = lambda t: ("d", t); V = lambda n: ("v", n)
eq = lambda t, u: ("eq", t, u); neg = lambda F: ("not", F)
def imp(*fs):
    return fs[0] if len(fs) == 1 else ("imp", fs[0], imp(*fs[1:]))
_n = itertools.count(1)
al = lambda x, F: ("all", x, F, next(_n)); ex = lambda x, F: ("ex", x, F, next(_n))
L = lambda n: ("letter", n)


def sub(e, x, t):
    """t for the free variable x"""
    k = e[0]
    if k == "v": return t if e[1] == x else e
    if k in ("0", "c", "letter"): return e
    if k in ("all", "ex"):
        if e[1] == x: return e
        assert e[1] not in fv(t) or x not in fv(e[2]), "capture"
        return (k, e[1], sub(e[2], x, t), e[3])
    return (k,) + tuple(sub(y, x, t) for y in e[1:])


def fv(e):
    k = e[0]
    if k == "v": return {e[1]}
    if k in ("0", "c", "letter"): return set()
    if k in ("all", "ex"): return fv(e[2]) - {e[1]}
    return set().union(*[fv(y) for y in e[1:]])


def strip(e):
    """without marks"""
    if e[0] in ("all", "ex"): return (e[0], e[1], strip(e[2]), 0)
    return (e[0],) + tuple(strip(y) if isinstance(y, tuple) else y for y in e[1:])


def fresh(e):
    if e[0] in ("all", "ex"): return (e[0], e[1], fresh(e[2]), next(_n))
    return (e[0],) + tuple(fresh(y) if isinstance(y, tuple) else y for y in e[1:])


def atoms(F, out):
    if F[0] == "not": atoms(F[1], out)
    elif F[0] == "imp": atoms(F[1], out); atoms(F[2], out)
    elif F not in (True, False): out.append(F)
    return out


def simp(F, a, v):
    if F == a: return v
    if F in (True, False) or F[0] not in ("not", "imp"): return F
    if F[0] == "not":
        x = simp(F[1], a, v); return (not x) if isinstance(x, bool) else ("not", x)
    x, y = simp(F[1], a, v), simp(F[2], a, v)
    if x is False or y is True: return True
    if x is True: return y
    if y is False: return neg(x)
    return ("imp", x, y)


def entails(P, N):
    """N follows from the list P by propositional logic (complete case distinction)"""
    def go(fs):
        if any(f is False for f in fs): return True
        fs = list(dict.fromkeys(f for f in fs if f is not True))
        if not fs: return False
        for f in fs:                                      # a formula that is an atom or its negation is decided at once
            a, v = (f[1], False) if f[0] == "not" else (f, True)
            if a[0] not in ("not", "imp"): return go([simp(g, a, v) for g in fs])
        a = atoms(min(fs, key=lambda f: len(atoms(f, []))), [])[0]
        return all(go([simp(g, a, v) for g in fs]) for v in (True, False))
    return go(list(P) + [neg(N)])


def fill(S, m):
    if S[0] == "letter": return m[S[1]]
    return (S[0],) + tuple(fill(x, m) for x in S[1:])


def is_ax(F):
    """a=a, a' not 0, delta a' = a, with any terms"""
    return (F[0] == "eq" and (F[1] == F[2] or F[1] == d(s(F[2])))) or (F[0] == "not" and F[1][0] == "eq" and F[1][1][0] == "s" and F[1][2] == Z)


class Proof:
    """checks the tree, joins the marks that the inferences force to be one quantifier, keeps list of steps"""
    def __init__(self, tree):
        self.par = {}; self.starts = []; self.rules = []; self.tree = tree
        self.end = self.walk(tree, ())

    def find(self, i):
        while self.par.get(i, i) != i: i = self.par[i]
        return i

    def join(self, A, B):
        if A[0] in ("all", "ex"):
            i, j = self.find(A[3]), self.find(B[3])
            if i != j: self.par[i] = j
        if A[0] in ("0", "v", "c"): return
        for x, y in zip(A[1:], B[1:]):
            if isinstance(x, tuple): self.join(x, y)

    def walk(self, p, eig):
        """eig: the (variable, mark) of the quantifier rules below"""
        k = p[0]
        if k == "taut":
            assert entails([], p[1]), "no identity"; m = {a: fresh(F) for a, F in p[2].items()}
            F = fill(p[1], m); self.starts.append((F, eig, None)); return F
        if k == "ax":
            assert is_ax(p[1]); self.starts.append((p[1], eig, None)); return p[1]
        if k in ("qa", "qe"):
            K = fresh(p[2]); i = next(_n); Kt = sub(K, p[1], p[3])
            F = imp(("all", p[1], K, i), Kt) if k == "qa" else imp(Kt, ("ex", p[1], K, i))
            self.starts.append((F, eig, (i, p[3]))); return F
        if k == "eq":
            K = fresh(p[2]); return imp(eq(p[3], p[4]), sub(K, p[1], p[3]), sub(K, p[1], p[4]))
        if k == "mp":
            A, C = self.walk(p[1], eig), self.walk(p[2], eig)
            assert C[0] == "imp" and strip(C[1]) == strip(A), "detachment"; self.join(A, C[1]); return C[2]
        a, i = p[2], next(_n); self.rules.append((a, i))
        F = self.walk(p[1], eig + ((a, i),)); assert F[0] == "imp"; w = p[3] if len(p) > 3 else a
        if k == "ra":
            assert a not in fv(F[1]), "variable condition"; return imp(F[1], ("all", w, sub(F[2], a, V(w)), i))
        assert k == "re" and a not in fv(F[2]), "variable condition"; return imp(("ex", w, sub(F[1], a, V(w)), i), F[2])

    # ---- the procedure with a list for each quantifier
    def by_formula(self):
        """coarser: quantifiers with the same text share one list"""
        seen = {}
        def go(e):
            if e[0] in ("all", "ex"):
                t = strip(e); i = self.find(e[3])
                if t in seen and self.find(seen[t]) != i: self.par[i] = self.find(seen[t])
                seen.setdefault(t, i)
            if e[0] in ("not", "imp"): [go(x) for x in e[1:]]
            elif e[0] in ("all", "ex"): go(e[2])
        for F, _, _ in self.starts: go(F)
        return self

    def envs(self, eig, F, lists):
        """eigenvariables run over the list of their quantifier, all other free variables are 0"""
        g = dict(eig); vs = sorted(fv(F))
        return [dict(zip(vs, c)) for c in itertools.product(*[sorted(lists.get(self.find(g[v]), {0})) if v in g else [0] for v in vs])]

    def lists(self, rounds):
        """grow the lists from the end upwards until nothing new comes; returns (lists, ended?, sizes)"""
        ls = {}; sizes = []
        for _ in range(rounds):
            new = {k: set(v) for k, v in ls.items()}
            for F, eig, q in self.starts:
                if q:
                    for e in self.envs(eig, F, ls): new.setdefault(self.find(q[0]), set()).add(val(q[1], e))
            sizes.append(sum(map(len, new.values())))
            if new == ls: return ls, True, sizes
            ls = new
        return ls, False, sizes

    def wrong(self, ls):
        """starting formulas (with numerals) that are wrong after the expansion over the lists"""
        return [(F, e) for F, eig, _ in self.starts for e in self.envs(eig, F, ls) if not self.true(F, e, ls)]

    def true(self, F, e, ls):
        k = F[0]
        if k == "eq": return val(F[1], e) == val(F[2], e)
        if k == "not": return not self.true(F[1], e, ls)
        if k == "imp": return (not self.true(F[1], e, ls)) or self.true(F[2], e, ls)
        g = (self.true(F[2], {**e, F[1]: z}, ls) for z in ls.get(self.find(F[3]), {0}))
        return all(g) if k == "all" else any(g)

    def cyclic(self):
        """is there a circle in: the list of c takes in terms that contain the eigenvariable of e"""
        E = {(self.find(dict(eig)[v]), self.find(q[0])) for F, eig, q in self.starts if q for v in fv(q[1]) if v in dict(eig)}
        for _ in range(len(E)): E |= {(a, c) for a, b in E for b2, c in E if b == b2}
        return any(a == b for a, b in E)


def val(t, e):
    k = t[0]
    if k == "0": return 0
    if k == "s": return val(t[1], e) + 1
    if k == "d": return max(val(t[1], e) - 1, 0)
    if k == "v": return e[t[1]]
    return 0                                                # a constant that is left at the end: 0


# ======================= the elimination that always ends (no induction schema)
def norm(F):
    """all := not there-is not; marks forgotten"""
    k = F[0]
    if k == "all": return neg(("ex", F[1], neg(norm(F[2])), 0))
    if k == "ex": return ("ex", F[1], norm(F[2]), 0)
    if k in ("not", "imp"): return (k,) + tuple(map(norm, F[1:]))
    return F


def inst(F, th):
    """closed instance; variables not in th become 0"""
    for v in sorted(fv(F)): F = sub(F, v, th.get(v, Z))
    return F


def ground(p, th):
    """(closed instance of the end formula of p, finite set D) ; D |= instance.  Elements of D:
    ("sp",x,B)  (Ex)B -> B(c)     ("cr",x,B,t)  B(t) -> (Ex)B     ("nu",F)  F without quantifiers, right for all numerals"""
    k = p[0]
    if k == "taut": return inst(norm(fill(p[1], p[2])), th), set()
    if k == "ax": F = inst(p[1], th); return F, {("nu", F)}
    if k in ("qa", "qe"):
        t = inst(p[3], th); G = inst(norm(("ex", p[1], p[2], 0)), th) if k == "qe" else inst(norm(("all", p[1], p[2], 0)), th)
        E = G if k == "qe" else G[1]; B = E[2]; Bt = sub(B, p[1], t)
        return (imp(Bt, G) if k == "qe" else imp(G, Bt[1])), {("cr", p[1], B, t)}
    if k == "eq":
        t, u = inst(p[3], th), inst(p[4], th); K = inst2(norm(p[2]), th, p[1]); D = set(); eqs(p[1], K, t, u, D)
        return imp(eq(t, u), sub(K, p[1], t), sub(K, p[1], u)), D
    if k == "mp":
        C, D2 = ground(p[2], th); A, D1 = ground(p[1], th); assert C[1] == A; return C[2], D1 | D2
    a = p[2]; P = Proof(p[1]).end; body = norm(P[2]) if k == "ra" else norm(P[1])
    w = p[3] if len(p) > 3 else a; B = sub(inst2(neg(body) if k == "ra" else body, th, a), a, V(w)); c = ("c", w, B)
    F, D = ground(p[1], {**th, a: c}); E = ("ex", w, B, 0); D = D | {("sp", w, B)}
    return (imp(F[1], neg(E)) if k == "ra" else imp(E, F[2])), D


def inst2(F, th, keep):
    for v in sorted(fv(F) - {keep}): F = sub(F, v, th.get(v, Z))
    return F


def eqs(x, K, t, u, D):
    """t=u -> (K(t) <-> K(u)) from formulas without quantifiers and the constants"""
    if K[0] in ("not", "imp"):
        for y in K[1:]: eqs(x, y, t, u, D)
    elif K[0] == "eq":
        a, b = sub(K, x, t), sub(K, x, u); D |= {("nu", imp(eq(t, u), a, b)), ("nu", imp(eq(t, u), b, a))}
    elif x in fv(K):
        for a, b in ((t, u), (u, t)):
            B, B2 = sub(K[2], x, a), sub(K[2], x, b); c = ("c", K[1], B)
            D |= {("sp", K[1], B), ("cr", K[1], B2, c)}; eqs(x, sub(K[2], K[1], c), t, u, D)


def form(e):
    if e[0] == "nu": return e[1]
    E = ("ex", e[1], e[2], 0)
    return imp(E, sub(e[2], e[1], ("c", e[1], e[2]))) if e[0] == "sp" else imp(sub(e[2], e[1], e[3]), E)


def put(e, c, t):
    """t for the constant c everywhere, also inside the names of other constants"""
    if e == c: return t
    return tuple(put(y, c, t) if isinstance(y, tuple) else y for y in e)


rank = lambda F: 1 + rank(F[2]) if F[0] == "ex" else sum(rank(y) for y in F[1:]) if F[0] in ("not", "imp") else 0
def inside(c, e):
    return any(y == c or inside(c, y) for y in e if isinstance(y, tuple))


def eliminate(D, N, watch=None):
    """remove the constants, highest rank first, among these one that is inside no other; returns (set, rounds)"""
    r = 0
    while True:
        own = {("c", e[1], e[2]) for e in D if e[0] != "nu"}
        if not own: break
        rk = lambda c: 1 + rank(c[2]); n = max(map(rk, own)); top = [c for c in own if rk(c) == n]
        c = min((c for c in top if not any(inside(c, b) for b in top)), key=repr)
        ts = {e[3] for e in D if e[0] == "cr" and e[1:3] == c[1:]}
        D0 = {e for e in D if e[0] == "nu" or e[1:3] != c[1:]}
        new = set(D0)
        for t in ts: new |= {put(e, c, t) for e in D0}
        own2 = {("c", e[1], e[2]) for e in new if e[0] != "nu"}
        assert {b for b in own2 if rk(b) >= n} == set(top) - {c}, "measure"
        D = new; r += 1
        if watch: assert entails([form(e) for e in D], N), "consequence lost"
    return D, r


def numerical(D):
    """constants left over become 0; the numerical formulas"""
    def z(e):
        if e[0] == "c": return Z
        return tuple(z(y) if isinstance(y, tuple) else y for y in e)
    return sorted({z(e[1]) for e in D}, key=repr)


def right(F):
    k = F[0]
    if k == "eq": return val(F[1], {}) == val(F[2], {})
    return (not right(F[1])) if k == "not" else (not right(F[1])) or right(F[2])
