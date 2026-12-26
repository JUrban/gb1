"""Equational saturation with proofs: derives an equivalence from the page-20 list and the laws, by substitution and
detachment only.  The search is untrusted; what it finds is replayed in base.Calc, which knows only instances of the
axioms still allowed and detachment (a dropped axiom raises LookupError)."""
import sys, os, time, itertools
sys.setrecursionlimit(100000)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), "units/c05/checks"))
from base import AX, LIST, LAWS, Calc, P, imp, subst
var = lambda x: ("var", x)
NOT = lambda x: ("not", x)
OR = lambda x, y: ("or", x, y)

def noimp(f):
    if f[0] == "var": return f
    g = (f[0],) + tuple(noimp(x) for x in f[1:])
    return OR(NOT(g[1]), g[2]) if g[0] == "imp" else g

class Eg:
    def __init__(s, drop, consts, L):
        s.L = L; s.drop = drop; s.T = []; s.id = {}; s.par = []; s.sz = []; s.cls = []; s.sig = {}; s.use = []
        s.edge = []; s.thm = {}; s.why = {}; s.t0 = time.time()
        s.laws = [(k, AX[k][1], AX[k][2]) for k in LAWS if k not in drop]
        s.vs = {k: sorted(s.vars(AX[k])) for k in AX}
        for c in consts: s.add(var(c))
    def vars(s, f): return {f[1]} if f[0] == "var" else set().union(*[s.vars(x) for x in f[1:]])
    def find(s, x):
        while s.par[x] != x: x = s.par[x]
        return x
    def add(s, t):
        if t in s.id: return s.id[t]
        kids = [s.add(x) for x in t[1:]] if t[0] != "var" else []
        i = len(s.T); s.T.append(t); s.id[t] = i; s.par.append(i); s.cls.append([i]); s.use.append([]); s.edge.append(None)
        s.sz.append(sum(s.sz[k] for k in kids) if kids else 1)
        if kids:
            for k in kids: s.use[s.find(k)].append(i)
            g = (t[0],) + tuple(s.find(k) for k in kids)
            if g in s.sig: s.merge(i, s.sig[g], ("cong",))
            else: s.sig[g] = i
        return i
    def merge(s, a, b, why):
        q = [(a, b, why)]
        while q:
            a, b, why = q.pop(); x, y = s.find(a), s.find(b)
            if x == y: continue
            if len(s.cls[x]) < len(s.cls[y]): x, y, a, b = y, x, b, a
            # y's class goes into x: reroot the proof tree of b
            u, prev = b, (a, why)
            while True:
                nx = s.edge[u]; s.edge[u] = prev
                if nx is None: break
                prev = (u, nx[1]); u = nx[0]
            s.par[y] = x; s.cls[x] += s.cls[y]
            if y in s.thm and x not in s.thm: s.thm[x] = s.thm[y]
            for n in s.use[y]:
                g = (s.T[n][0],) + tuple(s.find(s.id[k]) for k in s.T[n][1:])
                if g in s.sig:
                    if s.find(s.sig[g]) != s.find(n): q.append((n, s.sig[g], ("cong",)))
                else: s.sig[g] = n
            s.use[x] += s.use[y]
    def theorem(s, i, why):
        if s.find(i) not in s.thm: s.thm[s.find(i)] = i; s.why[i] = why; return True
        return False
    def reps(s):
        r = {}
        for i in range(len(s.T)):
            c = s.find(i)
            if c not in r or (s.sz[i], len(str(s.T[i]))) < (s.sz[r[c]], len(str(s.T[r[c]]))): r[c] = i
        return sorted(r.values(), key=lambda i: (s.sz[i], len(str(s.T[i]))))
    def inst(s, k, f, R):
        """all substitutions of representatives with size of f at most L"""
        occ = {}
        def count(g):
            if g[0] == "var": occ[g[1]] = occ.get(g[1], 0) + 1
            else: [count(x) for x in g[1:]]
        count(f); V = s.vs[k]
        def rec(j, left):
            if j == len(V): yield {}; return
            rest = sum(occ[v] for v in V[j + 1:])
            for r in R:
                z = s.sz[r] * occ[V[j]]
                if z + rest > left: break
                for m in rec(j + 1, left - z): yield {V[j]: s.T[r], **m}
        return rec(0, s.L)
    def run(s, goal, tmax=40):
        g = [s.add(x) for x in goal]
        done = lambda: s.find(g[0]) == s.find(g[1]) if len(g) == 2 else s.find(g[0]) in s.thm      # one formula: a theorem is wanted
        for rnd in range(12):
            R = s.reps()
            for k, l, r in s.laws:
                for m in s.inst(k, l if s.count(l) >= s.count(r) else r, R):
                    s.merge(s.add(subst(l, m)), s.add(subst(r, m)), ("law", k, m))
                    if done(): return True
                if time.time() - s.t0 > tmax: return False
            for k in ("r15b", "r16b"):
                if k in s.drop: continue
                f = noimp(AX[k])
                for m in s.inst(k, f, R): s.theorem(s.add(subst(f, m)), ("ax", k, m))
            for _ in range(4):
                new = False; nots = {}
                for n, t in enumerate(list(s.T)):
                    if t[0] == "not": nots.setdefault(s.find(n), {})[s.find(s.id[t[1]])] = s.id[t[1]]
                pr = {}
                for n in range(len(s.T)):
                    t = s.T[n]
                    if t[0] == "or" and s.find(n) in s.thm:
                        for x in nots.get(s.find(s.id[t[1]]), {}).values(): pr[s.find(x), s.find(s.id[t[2]])] = (x, s.id[t[2]])
                for (x, y), (i, j) in pr.items():
                    if s.find(i) in s.thm and s.find(j) not in s.thm:
                        n = s.add(OR(NOT(s.T[i]), s.T[j])); new |= s.theorem(j, ("mp", i, n, s.thm[s.find(i)], s.thm[s.find(n)]))
                    if x != y and (y, x) in pr and s.find(i) != s.find(j):
                        n = s.add(OR(NOT(s.T[i]), s.T[j])); m = s.add(OR(NOT(s.T[j]), s.T[i]))
                        s.merge(i, j, ("sep", n, m, i, j, s.thm[s.find(n)], s.thm[s.find(m)])); new = True
                if not new: break
            if done(): return True
        return False
    def count(s, f): return 1 if f[0] == "var" else sum(s.count(x) for x in f[1:])
    def path(s, a, b):
        def up(x):
            r = [x]
            while s.edge[r[-1]] is not None: r.append(s.edge[r[-1]][0])
            return r
        A, B = up(a), up(b); C = set(A); m = next(x for x in B if x in C)
        A = A[:A.index(m)]; B = B[:B.index(m)]
        return [(x, s.edge[x][0], s.edge[x][1]) for x in A] + [(s.edge[x][0], x, s.edge[x][1]) for x in reversed(B)]

class Replay:
    def __init__(s, eg, calc): s.g = eg; s.c = calc; s.me = {}; s.mt = {}
    def fwd(s, e): return s.c.mp(e, s.c.ax("r09", A=e[1], B=e[2]))
    def bwd(s, e): return s.c.mp(e, s.c.ax("r10", A=e[1], B=e[2]))
    def iff(s, f, b):
        """from X -> Y and Y -> X"""
        return s.c.mp(s.c.both(f, b), s.c.ax("r18", A=f[1], B=f[2]))
    def trans(s, e, h):
        c = s.c; x, y, z = e[1], e[2], h[2]
        f = c.mp(s.fwd(e), s.fwd(c.mp(h, c.ax("r17 imp right", A=y, B=z, C=x))))
        b = c.mp(s.bwd(e), s.fwd(c.mp(h, c.ax("r17 imp left", A=y, B=z, C=x)))); return s.iff(f, b)
    def eq(s, a, b):
        """theorem T[a] ~ T[b], or None when they are the same formula"""
        if a == b: return None
        if (a, b) in s.me: return s.me[a, b]
        if (b, a) in s.me: r = s.c.sym(s.me[b, a]); s.me[a, b] = r; return r
        e = None
        for x, y, w in s.g.path(a, b):
            h = s.one(x, y, w); e = h if e is None else s.trans(e, h)
        assert e == ("iff", s.g.T[a], s.g.T[b]); s.me[a, b] = e; return e
    def one(s, x, y, w):
        g, c = s.g, s.c; X, Y = g.T[x], g.T[y]
        if (x, y) in s.me: return s.me[x, y]
        if (y, x) in s.me: r = c.sym(s.me[y, x]); s.me[x, y] = r; return r
        if w[0] == "law":
            e = c.ax(w[1], **w[2])
            if e != ("iff", X, Y): e = c.sym(e)
        elif w[0] == "sep":
            _, n, m, i, j, tn, tm = w
            f = s.unimp(s.thm(n, tn), g.T[i], g.T[j]); b = s.unimp(s.thm(m, tm), g.T[j], g.T[i])
            e = s.iff(f, b) if (i, j) == (x, y) else s.iff(b, f)
        else:
            e = None; cur = X
            for k in range(1, len(X)):
                h = s.eq(g.id[X[k]], g.id[Y[k]])
                if h is None: continue
                h = c.lift(cur, (k,), h); cur = h[2]; e = h if e is None else s.trans(e, h)
        assert e == ("iff", X, Y); s.me[x, y] = e; return e
    def unimp(s, t, x, y): return s.c.mp(t, s.c.mp(s.c.ax("r13", A=x, B=y), s.c.ax("r10", A=imp(x, y), B=OR(NOT(x), y))))
    def toor(s, t): return s.c.mp(t, s.fwd(s.c.ax("r13", A=t[1], B=t[2])))
    def base(s, i):
        if i in s.mt: return s.mt[i]
        w = s.g.why[i]; c = s.c
        if w[0] == "ax":
            t = c.ax(w[1], **w[2])
            if w[1] == "r16b":        # A -> (B -> A&B)  to  ~A | (~B | A&B)
                e = c.lift(t, (2,), c.ax("r13", A=t[2][1], B=t[2][2])); t = s.toor(c.mp(t, s.fwd(e)))
        else:
            _, x, n, tx, tn = w; t = c.mp(s.thm(x, tx), s.unimp(s.thm(n, tn), s.g.T[x], s.g.T[i]))
        assert t == s.g.T[i]; s.mt[i] = t; return t
    def thm(s, i, j=None):
        j = s.g.thm[s.g.find(i)] if j is None else j
        t = s.base(j); e = s.eq(j, i)
        return t if e is None else s.c.mp(t, s.fwd(e))

def lemma(f, drop, L, tmax=40):
    """derive the ->-free, ~-free formula f; returns the calculus with f in it, or None"""
    g = Eg(set(drop), sorted(x for x in "ABC" if x in str(f)), L)
    if not g.run((f,), tmax): return None
    c = Calc(drop); t = Replay(g, c).thm(g.id[f]); assert t == f and t in c.th
    return c

def derive(name, L, tmax=40, consts=None, also=()):
    """derive the law `name` from the others; returns the calculus with the theorem in it, or None"""
    l, r = AX[name][1:]; drop = {name, *also}
    g = Eg(drop, consts or sorted(set(x for x in "ABC" if x in str(AX[name]))), L)
    if not g.run((l, r), tmax): return None
    c = Calc(drop); e = Replay(g, c).eq(g.id[l], g.id[r]); assert e == AX[name] and e in c.th
    return c
