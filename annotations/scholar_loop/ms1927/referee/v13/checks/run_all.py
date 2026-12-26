"""Referee's own checks for page 96.  J01-J09 use nothing of the first reader; J10-J11 evaluate his derivation lines
with an evaluator of my own."""
import itertools as I, os, sys
R = range; N = [0]; bad = [0]
def J(ok, s):
    N[0] += 1; bad[0] += not ok; print(f"J{N[0]:02d} {'PASS' if ok else 'FAIL'} {s}")
def subsets(n): return [frozenset(i for i in R(n) if m >> i & 1) for m in R(2 ** n)]
imp = lambda p, q: (not p) or q

# (b) one step. A countermodel of r17+uniqueness -> r19 is given by three named things a0 (r19), p, q (r17); all other
# demands are universal, so it survives restriction to these three.  Exhausting sizes 1-3 therefore settles every size.
def step(unique):
    c = 0
    for n in (1, 2, 3):
        S = subsets(n); Ds = [s for s in S if len(s) < 2] if unique else S
        for Du, Dw, Ku, Kw in I.product(Ds, Ds, S, S):
            if any(a in Du and b in Dw and imp(a in Ku, b in Kw) for a in R(n) for b in R(n)):
                c += 1
                if Du & Ku and not Dw & Kw: return False, (Du, Dw, Ku, Kw)
    return True, c
r = step(True); J(r[0] and r[1] > 0, f"r17 + uniqueness -> r19: no countermodel of 1-3 things ({r[1]} models), which settles all sizes")
J(not step(False)[0], "the same without uniqueness has a countermodel, so the test can fail")
# a full model without uniqueness: D everything, K(1,0) only; start and r17 for ALL u (from 1 on K is empty), end fails at 1
D = lambda a, u: True
K = lambda a, u: (a, u) == (1, 0)
r17 = all(any(D(a, u) and D(b, u + 1) and imp(K(a, u), K(b, u + 1)) for a in (0, 1) for b in (0, 1)) for u in R(6))
J(any(K(a, 0) for a in (0, 1)) and r17 and not any(K(a, 1) for a in (0, 1)), "without uniqueness even the end formula fails, with start and r17 true for every u")

# (b) the whole induction, existence half of Sol NOT presupposed: 2 things, numbers 0-3, and 3 things, numbers 0-2
def whole(n, top):
    S = subsets(n); Ds = [s for s in S if len(s) < 2]; c = 0
    for d in I.product(Ds, repeat=top + 1):
        for k in I.product(S, repeat=top + 1):
            if d[0] & k[0] and all(any(imp(a in k[u], b in k[u + 1]) for a in d[u] for b in d[u + 1]) for u in R(top)):
                c += 1
                if not all(d[u] & k[u] for u in R(top + 1)): return 0
    return c
J(whole(2, 3) and whole(3, 2), "start + r17 + uniqueness give the end formula: all cases, 2 things x 4 numbers, 3 things x 3 numbers")

# (a) r26 for every v -> r28.  From a countermodel take e with D(e,u); r28 fails at e: B(e) and a v0 with no b in D(.,v0), C(e,b,v0);
# r26 at v0 gives p, q.  Restrict to e, p, q: again sizes 1-3 settle every size.  Du = D(.,u), Dv = D(.,v0), C = C(.,.,v0).
def allr(unique):
    c = 0
    for n in (1, 2, 3):
        S = subsets(n); one = [frozenset([i]) for i in R(n)] if unique else [s for s in S if s]
        for Du, Dv, B, row in I.product(one, one, S, I.product(S, repeat=n) if n < 3 or unique else [(x, y, x) for x in S for y in S]):
            if any(imp(a in B, b in row[a]) for a in Du for b in Dv):
                c += 1
                if any(e in B and not Dv & row[e] for e in Du): return 0
    return c
J(allr(True) > 0, f"r26 -> D(c,u) & B(c) -> (Eb)(D(b,v) & C(c,b,v)): no countermodel of 1-3 things, which settles all sizes")
J(allr(False) == 0, "the same without uniqueness has a countermodel")

# (a) whole statement, D a function on one domain, own evaluation; variants
def rule(n, Bv=False, last="v"):
    """last 'v': r26 for all v -> r28; else r26 -> r27 with that last letter.  Bv: B may depend on v"""
    d = R(n); T = list(I.product(d, repeat=3))
    for f in I.product(d, repeat=n):
        for bm in R(2 ** (n * n if Bv else n)):
            Be = lambda a, v: bm >> ((n * v + a) if Bv else a) & 1
            for cm in R(2 ** len(T)):
                C = lambda a, b, v: cm >> (n * n * a + n * b + v) & 1
                for u in d:
                    if not all(imp(Be(f[u], v), C(f[u], f[v], v)) for v in d): continue
                    if last == "v":
                        for w in d:       # w: the value of the free v left in B
                            if not imp(Be(f[u], w), all(C(f[u], f[v], v) for v in d)): return False
                    else:
                        for v in d:
                            for c in d:
                                x = dict(c=c, u=u, a=f[u], b=f[v])[last]
                                if not imp(Be(f[u], v), C(f[u], f[v], x)): return False
    return True
J(rule(2) and not rule(2, Bv=True), "r28 from r26 on 2 things, all cases; fails when v occurs in B, so the condition is needed")
J(not any(rule(2, last=x) for x in "cuab"), "r27 with last letter c, u, a or b does not follow from r26")
# r26 read without its bracket pair depends on the free a, b; the replacement does not
f = {0: 0, 1: 0}; ex = any(f[0] == a for a in (0, 1)); lit = {(a, b): ex and f[1] == b for a in (0, 1) for b in (0, 1)}
J(len(set(lit.values())) == 2, "r26 sign for sign has free a, b and changes its truth with them: the bracket pair is needed")

# his derivations, line by line, in structures where the assumptions hold (own evaluator, successor cyclic, o = 0)
top = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(top, "tools"), os.path.join(top, "proof", "checks")]
import derive
def term(t, n):
    b = t.rstrip("'"); k = len(t) - len(b); b = "0" if b == "o" else "v_" + b
    return f"(({b}+{k})%{n})" if k else b
def code(g, n):
    k = g[0]
    if k == "pred": return f"(({','.join(term(t, n) for t in g[2])},) in M_{g[1]})"
    if k == "eq": return f"({term(g[1], n)}=={term(g[2], n)})"
    if k == "not": return f"(not {code(g[1], n)})"
    if k in ("all", "ex"): return f"{'all' if k == 'all' else 'any'}({code(g[2], n)} for v_{g[1]} in range({n}))"
    a, b = code(g[1], n), code(g[2], n)
    return {"and": f"({a} and {b})", "imp": f"((not {a}) or {b})", "iff": f"({a}=={b})", "or": f"({a} or {b})"}[k]
def compiled(g, n, names):
    fr = sorted(derive.free(g)); s = code(g, n)
    loop = " ".join(f"for v_{x} in range({n})" for x in fr)
    return eval(f"lambda {','.join('M_' + p for p in names)}: " + (f"all({s} {loop})" if fr else s))
def replay(p, n, sig):
    names = list(sig); hy = [compiled(g, n, names) for g, r, _ in p.lines if r == "hyp"]; al = [compiled(g, n, names) for g, _, _ in p.lines]
    fam = [[frozenset(t for i, t in enumerate(T) if m >> i & 1) for m in R(2 ** len(T))] for T in (list(I.product(R(n), repeat=sig[x])) for x in names)]
    c = 0
    for M in I.product(*fam):
        if all(h(*M) for h in hy):
            c += 1
            if not all(l(*M) for l in al): return 0
    return c
a = replay(derive.induction()[0], 2, dict(D=2, K=2)); J(a > 0, f"all 50 lines of the induction are true in every 2-thing model of its assumptions ({a} models)")
a = replay(derive.allrule()[0], 2, dict(D=2, B=1, C=3)); J(a > 0, f"all 37 lines of the rule for all are true in every 2-thing model of its assumptions ({a} models)")
sys.exit(bad[0] > 0)
