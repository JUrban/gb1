"""Shared machinery: structures for axioms 1)-4) of page 5, recursion, and a small equational prover."""
import itertools, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import holds, parse

# F(n,m): "m follows n" (m folgt auf n).  Written exactly as page 5 states the axioms.
AX1E = "all n. ex m. F(n,m)"
AX1U = "all n. all m. all k. (F(n,m) & F(n,k) -> m = k)"
AX2E = "ex m. all n. ~F(n,m)"
AX2U = "all m. all k. ((all n. ~F(n,m)) & (all n. ~F(n,k)) -> m = k)"
AX3 = "all n. all k. all m. all l. (~(n = k) & F(n,m) & F(k,l) -> ~(m = l))"
AX1 = f"({AX1E}) & ({AX1U})"
AX2 = f"({AX2E}) & ({AX2U})"
AX1X = "all n. ex m. (F(n,m) & all k. (F(n,k) -> k = m))"          # "one and only one", in one formula
AX2X = "ex m. ((all n. ~F(n,m)) & all k. ((all n. ~F(n,k)) -> k = m))"
_P = {}
def true(s, dom, F, **env):
    f = _P.setdefault(s, parse(s))
    return holds(f, list(dom), {"F": F}, env)

def relations(n):
    """every relation F on {1..n}"""
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1)]
    for bits in itertools.product((0, 1), repeat=len(pairs)):
        yield range(1, n + 1), {p for p, b in zip(pairs, bits) if b}

def algebras(n):
    """every total function ' on {1..n}, as a dict"""
    for v in itertools.product(range(1, n + 1), repeat=n):
        yield dict(zip(range(1, n + 1), v))

def ind_sets(dom, F, one):
    """axiom 4), set form: every set containing `one` and with n every follower of n is the whole domain"""
    dom = list(dom)
    for bits in itertools.product((0, 1), repeat=len(dom)):
        M = {d for d, b in zip(dom, bits) if b}
        if one in M and all(m in M for n, m in F if n in M) and M != set(dom):
            return False
    return True

def ind_preds(dom, F, one):
    """axiom 4), predicate form, evaluated as a formula with a predicate letter P"""
    dom = list(dom); f = _P.setdefault("ind", parse("P(e) & (all n. (P(n) -> all m. (F(n,m) -> P(m)))) -> all x. P(x)"))
    return all(holds(f, dom, {"F": F, "P": {(d,) for d, b in zip(dom, bits) if b}}, {"e": one})
               for bits in itertools.product((False, True), repeat=len(dom)))

graph = lambda s: {(a, b) for a, b in s.items()}
def ax(dom, F, one):
    """truth of the four axioms, with `one` in the role of 1 in 4)"""
    return (true(AX1, dom, F), true(AX2, dom, F), true(AX3, dom, F), ind_sets(dom, F, one))

def solutions(s, one, c, g, values):
    """all f: dom -> values with f(1)=c, f(n')=g(n,f(n))"""
    dom = sorted(s); out = []
    for v in itertools.product(values, repeat=len(dom)):
        f = dict(zip(dom, v))
        if f[one] == c and all(f[s[n]] == g(n, f[n]) for n in dom):
            out.append(f)
    return out

def recursion_failure(s, one):
    """a start value c and a step y -> g(y) in the domain itself for which the number of solutions is not 1"""
    dom = sorted(s)
    for c in dom:
        for v in itertools.product(dom, repeat=len(dom)):
            g = dict(zip(dom, v))
            k = len(solutions(s, one, c, lambda n, y: g[y], dom))
            if k != 1:
                return c, g, k
    return None

def lassos(top):
    """finite structures generated from 1: 1..n with n' = back; these are all finite models of 1) (total ') and 4)"""
    for n in range(1, top + 1):
        for back in range(1, n + 1):
            yield {i: (i + 1 if i < n else back) for i in range(1, n + 1)}

# ---- equational proofs: congruence closure on ground terms -------------------------------------------------------
# terms are nested tuples: ('+',a,b), ('*',a,b), ('s',a); strings are constants, strings with ? are pattern variables
def subs(t, e):
    return e.get(t, t) if isinstance(t, str) else (t[0],) + tuple(subs(u, e) for u in t[1:])
def ematch(p, c, e, find, mem):
    """all assignments that make pattern p equal, modulo the present equations, to the class c"""
    if isinstance(p, str):
        if p.startswith("?"):
            if p in e: return [e] if find(e[p]) == c else []
            return [{**e, p: c}]
        return [e] if find(p) == c else []
    out = []
    for t in mem.get(c, ()):
        if isinstance(t, str) or t[0] != p[0] or len(t) != len(p): continue
        es = [e]
        for q, u in zip(p[1:], t[1:]): es = [f for g in es for f in ematch(q, find(u), g, find, mem)]
        out += es
    return out
def proves(goal, hyps, laws, rounds=4, cap=3000):
    """goal (l, r) follows from the ground equations hyps and instances of the laws; sound, not complete"""
    par = {}; 
    def add(t):
        if t not in par:
            par[t] = t
            if not isinstance(t, str):
                for u in t[1:]: add(u)
    def find(t):
        while par[t] != t: par[t] = par[par[t]]; t = par[t]
        return t
    def close():
        ch = True
        while ch:
            ch = False; sig = {}
            for t in list(par):
                if isinstance(t, str): continue
                k = (t[0],) + tuple(find(u) for u in t[1:])
                if k in sig:
                    a, b = find(t), find(sig[k])
                    if a != b: par[a] = b; ch = True
                else: sig[k] = t
    def eq(l, r):
        add(l); add(r); a, b = find(l), find(r)
        if a != b: par[a] = b
    add("1")
    for t in goal: add(t)
    for l, r in hyps: eq(l, r)
    for _ in range(rounds):
        close()
        if find(goal[0]) == find(goal[1]): return True
        new = []; mem = {}
        for t in list(par): mem.setdefault(find(t), []).append(t)
        rep = {c: min(ts, key=lambda t: len(repr(t))) for c, ts in mem.items()}
        for c in list(mem):
            for l, r in laws:
                for p, q in ((l, r), (r, l)):
                    if isinstance(p, str): continue
                    for e in ematch(p, c, {}, find, mem):
                        new.append((rep[c], subs(q, {k: rep[find(v)] for k, v in e.items()})))
        for l, r in new:
            if len(par) < cap: eq(l, r)
    close(); return find(goal[0]) == find(goal[1])
