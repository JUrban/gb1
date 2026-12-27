"""Referee's own checks for item 18 (R184, R186, R187). Uses none of the first reader's code."""
from itertools import product
N = 0
def rep(ok, t):
    global N
    N += 1
    print('J%02d %s %s' % (N, 'PASS' if ok else 'FAIL', t))

# ---- R184
def second(E, n):   # E(a,b) -> (Aa -> Ab) for every subset A (bit mask)
    return all(not (A >> a & 1) or A >> b & 1 for a, b in E for A in range(2 ** n))
def relations(n):
    P = list(product(range(n), repeat=2))
    for m in range(2 ** len(P)):
        yield {p for k, p in enumerate(P) if m >> k & 1}
both = part = True
for n in (1, 2, 3, 4):
    I = {(i, i) for i in range(n)}
    for E in relations(n):
        s = second(E, n)
        both &= (s and I <= E) == (E == I)
        part &= s == (E <= I)
rep(both, 'R184: on 1..4 things exactly identity obeys both axioms (all relations, all A)')
rep(part, 'R184 remark: the second axiom alone holds of exactly the parts of identity, each of them (K04 tests one direction and the empty one)')
T = {(i, j) for i in (0, 1) for j in (0, 1)}
rep(all((i, i) in T for i in (0, 1)) and not second(T, 2),
    'R184 remark, half not given in answer.md: the first axiom alone holds of the total relation on two things')

# ---- R186: k-letter types by refinement; settles all formulas with k letters, any depth, in the given structure
def types(n, k, E, preds=()):
    X = list(product(range(n), repeat=k))
    c = {t: (tuple((t[i], t[j]) in E for i in range(k) for j in range(k)),
             tuple(t[i] in P for P in preds for i in range(k))) for t in X}
    while True:
        new = {t: (c[t], tuple(frozenset(c[t[:i] + (d,) + t[i+1:]] for d in range(n)) for i in range(k))) for t in X}
        ids = {}
        new = {t: ids.setdefault(new[t], len(ids)) for t in X}
        if len(ids) == len(set(c.values())): return new
        c = new
def replaceable(n, k, E, preds=()):
    c = types(n, k, E, preds)
    return all(c[(a,) + r] == c[(b,) + r] for a, b in E for r in product(range(n), repeat=k - 1))
def growth(n):      # each equivalence on n things once
    def go(l):
        if len(l) == n: yield l; return
        for v in range(max(l, default=-1) + 2): yield from go(l + [v])
    for l in go([]): yield {(i, j) for i in range(n) for j in range(n) if l[i] == l[j]}
cnt = 0; ok = True
for n, k in ((1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (2, 4), (3, 4), (4, 4)):
    for E in growth(n): ok &= replaceable(n, k, E); cnt += 1
rep(ok, 'R186: every formula in E with 3 letters (1..5 things) or 4 letters (2..4 things), of any depth: replaceable, %d cases' % cnt)
rep(not replaceable(2, 3, T, ({0},)), 'R186: with a further predicate the same test finds a failure')
sym = lambda E: all((b, a) in E for a, b in E)
tra = lambda E: all((a, d) in E for a, b in E for c, d in E if b == c)
ref = lambda E, n: all((i, i) in E for i in range(n))
R3 = list(relations(3))
rep(any(ref(E, 3) and tra(E) and not sym(E) and not replaceable(3, 3, E) for E in R3)
    and any(ref(E, 3) and sym(E) and not tra(E) and not replaceable(3, 3, E) for E in R3),
    'R186: symmetry and transitivity are each needed (relations on 3 things without one of them fail)')
rep(all(replaceable(3, 3, E) for E in R3 if sym(E) and tra(E)),
    'R186: symmetry and transitivity alone suffice on 3 things (reflexivity is used, not needed)')

# steps of the induction, each from only what it cites
imp = lambda p, q: (not p) or q
B = (False, True)
def ent(k, prem, con): return all(con(*v) for v in product(B, repeat=k) if all(p(*v) for p in prem))
# letters: h=E(a,b) r=E(b,a) p=E(a,t) q=E(b,t)
S = lambda h, r, p, q: imp(h, r)
first = ent(4, [S, lambda h, r, p, q: imp(r and p, q), lambda h, r, p, q: imp(h and q, p)], lambda h, r, p, q: imp(h, p == q))
# p=E(s,a) q=E(s,b)
secnd = ent(4, [S, lambda h, r, p, q: imp(p and h, q), lambda h, r, p, q: imp(q and r, p)], lambda h, r, p, q: imp(h, p == q))
rep(first and secnd, 'R186 atoms: both atom cases follow from the instances of symmetry and transitivity cited')
C = {'and': lambda p, q: p and q, 'or': lambda p, q: p or q, 'imp': imp, 'iff': lambda p, q: p == q, 'not': lambda p, q: not p}
con = all(ent(5, [lambda h, p, P, q, Q: imp(h, p == P), lambda h, p, P, q, Q: imp(h, q == Q)],
              lambda h, p, P, q, Q: imp(h, f(p, q) == f(P, Q))) for f in C.values())
weak = ent(3, [lambda h, p, P: imp(h, imp(p, P))], lambda h, p, P: imp(h, imp(not p, not P)))
rep(con and not weak, 'R186 connectives: follow from the equivalences; with the arrow alone "not" would fail, so the stronger claim is needed')
# z=(y)G(a) or (Ey)G(b) as a letter
qa = ent(4, [lambda h, p, q, z: imp(h, p == q), lambda h, p, q, z: imp(z, p)], lambda h, p, q, z: imp(h and z, q))
qe = ent(4, [lambda h, p, q, z: imp(h, p == q), lambda h, p, q, z: imp(q, z)], lambda h, p, q, z: imp(p, imp(h, z)))
end = ent(3, [lambda h, z, w: imp(h and z, w), lambda h, z, w: imp(h and w, z)], lambda h, z, w: imp(h, z == w))
rep(qa and qe and end, 'R186 quantifiers: the propositional lines before and after the two rules follow from what is cited')
def op(n):
    for E in growth(n):
        for f in product(range(n), repeat=n):
            if any((f[a], f[b]) not in E for a, b in E): return True
    return False
rep(not op(2) and op(3), 'R186 condition: an operation can separate E-equal things, least with 3 things')

# ---- R187
ok = True; bad = set()
for n in range(1, 6):
    for m in range(2 ** n):
        A = [bool(m >> i & 1) for i in range(n)]
        sol = any(A) and all(imp(A[b] and A[c], b == c) for b in range(n) for c in range(n))
        good = [e for e in range(n) if A[e]]
        ok &= sol == (len(good) == 1)
        if not sol: bad.add(min(len(good), 2))
rep(ok and bad == {0, 2}, 'R187: the premise of the page holds just when one value fits, 1..5 things; without it none or several')
