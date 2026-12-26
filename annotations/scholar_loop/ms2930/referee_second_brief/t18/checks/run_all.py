"""Referee's checks for R249.  J01-J09 use none of the first reader's code; J10-J14 audit his files."""
import sys, os, re, random, itertools
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__)); PC = os.path.join(HERE, '..', 'proof', 'checks')
n_ = [0]; bad_ = [0]
def out(ok, txt):
    n_[0] += 1; bad_[0] += not ok; print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")

# ---------- numbers as sets 0,(0),((0)),...
def S(x): return frozenset([x])
W = [frozenset()]
for _ in range(9): W.append(S(W[-1]))
def closure(x):                       # least set with x and with y every element of y = the intersection of page 106
    s, todo = set(), [x]
    while todo:
        y = todo.pop()
        if y not in s: s.add(y); todo += list(y)
    return s
lit = [set.intersection(*[set(M) for k in range(8) for M in itertools.combinations(W[:7], k)
       if W[b] in M and all(e in M for y in M for e in y)]) for b in range(7)]
out(all(lit[b] == closure(W[b]) for b in range(7)) and lit[0] == {W[0]}
    and all(lit[b + 1] == lit[b] | {W[b + 1]} and W[b + 1] not in lit[b] for b in range(6)),
    "Z(0)={0}, Z(Sb)=Z(b)+{Sb}, Sb not in Z(b), by literal intersection (b<=6)")
def recs(start, nxt, n):              # ALL functions on Z(n) with f(0)=start, f(Sy)=nxt(f(y)), values among W
    fs = [{W[0]: start}]
    for i in range(n): fs = [dict(f, **{}) | {W[i + 1]: v} for f in fs for v in W if v == nxt(f[W[i]])]
    return fs
plus = {}
ok = True
for a in range(5):
    for k in range(5):
        fs = recs(W[a], S, k); ok &= len(fs) == 1 and fs[0][W[k]] == W[a + k]; plus[W[a], W[k]] = fs[0][W[k]]
for b in range(3):
    for k in range(4):
        fs = recs(W[0], lambda v: plus[v, W[b]] if (v, W[b]) in plus else None, k)
        ok &= len(fs) == 1 and fs[0][W[k]] == W[b * k]
out(ok, "recursion on the sets: exactly one f, value a+n (a,n<=4) and b.n (b<=2, n<=3)")

# ---------- fractions, against rational numbers
def L(x, y): return y[1] * x[0] < y[0] * x[1]
def E(x, y): return y[1] * x[0] == y[0] * x[1]
G = [(m, n) for m in range(1, 13) for n in range(1, 13)]; H = [x for x in G if max(x) <= 7]
q = lambda x: Q(*x)
out(all(L(x, y) == (q(x) < q(y)) and E(x, y) == (q(x) == q(y)) and L(x, y) + E(x, y) + L(y, x) == 1 for x in G for y in G),
    f"<, ~ agree with the rationals, exactly one of three ({len(G)**2} pairs)")
ok = True
for x in H:
    for y in H:
        if not (L(x, y) or E(x, y)): continue
        for z in H:
            if L(x, y) and (L(y, z) or E(y, z)) or E(x, y) and L(y, z): ok &= L(x, z)
            if E(x, y) and E(y, z): ok &= E(x, z)
out(ok, f"F3-F6 for all triples with members up to 7 ({len(H)**3})")
me = lambda x, y: (x[0] + y[0], x[1] + y[1])
out(all(not L(x, y) or L(x, me(x, y)) and L(me(x, y), y) for x in G for y in G) and
    all(L(x, (2 * x[0], x[1])) and L((x[0], 2 * x[1]), x) and L(x, (x[0] + 1, 1)) for x in G) and
    all(L((m, 1), (p, 1)) == (m < p) and E((m, 1), (p, 1)) == (m == p) for m in range(20) for p in range(20)), "F8-F12, members up to 12")
sm = lambda x, y: (y[1] * x[0] + y[0] * x[1], x[1] * y[1]); pr = lambda x, y: (x[0] * y[0], x[1] * y[1])
K = [x for x in G if max(x) <= 4]
def rel(x, y): return 0 if E(x, y) else 1 if L(x, y) else 2
ok = all(sm(x, y) == sm(y, x) and pr(x, y) == pr(y, x) for x in H for y in H)
for x, z, y, w in itertools.product(K, repeat=4):
    a, b = rel(x, z), rel(y, w)
    if a < 2 and b < 2:
        for op in (sm, pr): ok &= rel(op(x, y), op(z, w)) == max(a, b)
out(ok, "sum and product respect ~ and < in BOTH places at once, and commute (F13-F16 state only the first place)")
def trans(M): return all(not (E(x, y) and E(y, z)) or E(x, z) for x in M for y in M for z in M)
A0 = [(m, n) for m in range(6) for n in range(6)]
out(not trans(A0) and trans([x for x in A0 if x[1]]) and trans([x for x in A0 if x != (0, 0)]) and
    not any(L(x, (0, 1)) for x in A0 if x[1]),
    "F17: 0 as SECOND member spoils ~; 0 as first member alone does not (0..5), there it only gives a least fraction (0,1)")

# ---------- cuts: every set built from 14 cells.  0..6 = (0,1) {1} (1,2) {2} (2,3) {3} (3,oo); each cell is halved into
# fractions in lowest terms / the others, so sets not closed under ~ occur too
cells = [(i, h) for i in range(7) for h in (0, 1)]; N = len(cells); FULL = (1 << N) - 1
def below(i): return sum(1 << j for j, (k, h) in enumerate(cells) if k < i or (k == i and i % 2 == 0))      # cells with some x < some y in i
def above(i): return sum(1 << j for j, (k, h) in enumerate(cells) if k > i or (k == i and i % 2 == 0))
lo = [below(i) for i, h in cells]; hi = [above(i) for i, h in cells]
def props(X):
    mem = [j for j in range(N) if X >> j & 1]
    return X != 0, X != FULL, all(lo[j] & ~X == 0 for j in mem), all(hi[j] & X for j in mem)
def landau(X):                        # not empty, not all, every member < every non-member, no greatest
    mem = [j for j in range(N) if X >> j & 1]; non = [j for j in range(N) if not X >> j & 1]
    return X != 0 and X != FULL and all(cells[j][0] < cells[k][0] for j in mem for k in non) and all(hi[j] & X for j in mem)
P = {X: props(X) for X in range(FULL + 1)}; cuts = [X for X in P if all(P[X])]
sat = lambda X: all((X >> 2 * i & 3) in (0, 3) for i in range(7))
one = lambda i: all(any(not v[i] and all(v[j] for j in range(4) if j != i) for v in P.values()) for _ in (0,))
ok = len(cuts) == 3 and all(map(sat, cuts)) and all(X & ~Y == 0 or Y & ~X == 0 for X in cuts for Y in cuts)
ok &= cuts == [sum(1 << j for j, (k, h) in enumerate(cells) if k < i) for i in (1, 3, 5)]
ok &= all(map(one, range(4))) and cuts == [X for X in P if landau(X)]
out(ok, f"C1, C2, C3, C6 on all {len(P)} sets of the cell model; same sets if (3) is 'every member below every non-member'")
ok = True
for k in range(1, 4):
    for fam in itertools.combinations(cuts, k):
        U = 0
        for X in fam: U |= X
        ub = [Y for Y in P if all(X & ~Y == 0 for X in fam)]
        ok &= all(P[U]) and U in ub and all(U & ~Y == 0 for Y in ub)
out(ok, "C5 for every non-empty family of cuts of the cell model, least among all sets of the model")

# ---------- audit of the first reader's files
sys.path.insert(0, PC)
import kernel as KN
from fractions_cuts import *
src = {f: open(os.path.join(PC, f)).read() for f in ('arith.py', 'fractions_cuts.py')}
out(len(KN.AXIOMS) == 9 and not any(re.search(r"\bT\(|_key|KN\.|STAGE", t) for t in src.values()) and
    'axiom(' not in src['fractions_cuts.py'], "his derivations use nine axioms and never make a theorem outside the rules")
rnd = random.Random(7); vs = 'abc'
def rt(d):
    r = rnd.random()
    if d == 0 or r < .3: return rnd.choice(['a', 'b', 'c', ('0',)])
    if r < .5: return ('S', rt(d - 1))
    return (rnd.choice('+*'), rt(d - 1), rt(d - 1))
def val(t, e):
    if isinstance(t, str): return e[t]
    if t[0] == '0': return 0
    if t[0] == 'S': return val(t[1], e) + 1
    x, y = val(t[1], e), val(t[2], e); return x + y if t[0] == '+' else x * y
def pv(p, e):
    s = 0
    for mon, k in p:
        for x in mon: k *= e[x]
        s += k
    return s
ok = KN.STAGE == 2; cnt = 0
for _ in range(20000):
    A = (rnd.choice(['=', '<', 'le']), rt(3), rt(3)); e = {v: rnd.randrange(4) for v in vs}; B = KN.norm(A)
    x, y = val(A[1], e), val(A[2], e); t = x == y if A[0] == '=' else x < y if A[0] == '<' else x <= y
    if B == F: w = False
    elif B[0] == '->': w = True
    else: x, y = pv(B[1], e), pv(B[2], e); w = x == y if A[0] == '=' else x < y if A[0] == '<' else x <= y
    ok &= t == w; cnt += 1
out(ok, f"his normal form (stage 2) keeps the truth value of {cnt} random atoms")
st = lambda k: next(TH[x] for x in TH if x.split()[0] == k)
LL = lambda m, n, p, q: ('<', ('*', q, m), ('*', p, n)); EQ = lambda m, n, p, q: ('=', ('*', q, m), ('*', p, n))
I1 = S_ = ('S', ('0',)); I2 = ('S', I1); I3 = ('S', I2)
su = lambda m, n, p, q: (('+', ('*', q, m), ('*', p, n)), ('*', n, q)); pd = lambda m, n, p, q: (('*', m, p), ('*', n, q))
six_ = nz(*'mnpqrs'); mn, pq, rs, uv = ('m', 'n'), ('p', 'q'), ('r', 's'), ('u', 'v')
mono = lambda op, R: All('m n p q r s', Imp(six_, R(*mn, *rs), R(*op(*mn, *pq), *op(*rs, *pq))))
low = lambda u_, v_: (lambda x, y: And(nz(x, y), LL(x, y, u_, v_)))
want = {'F7': All('m n p q', And(Or(LL(*mn, *pq), EQ(*mn, *pq), LL(*pq, *mn)), Not(And(LL(*mn, *pq), EQ(*mn, *pq))),
                 Not(And(LL(*mn, *pq), LL(*pq, *mn))), Not(And(EQ(*mn, *pq), LL(*pq, *mn))))),
 'F8': All('m n p q', Imp(LL(*mn, *pq), And(LL(*mn, ('+', 'm', 'p'), ('+', 'n', 'q')), LL(('+', 'm', 'p'), ('+', 'n', 'q'), *pq)))),
 'F9': All('m n', Imp(nz(*mn), And(nz(('+', 'm', 'm'), 'n'), LL(*mn, ('+', 'm', 'm'), 'n')))),
 'F10': All('m n', Imp(nz(*mn), And(nz('m', ('+', 'n', 'n')), LL('m', ('+', 'n', 'n'), *mn)))),
 'F11': All('m n', Imp(nz(*mn), LL(*mn, ('S', 'm'), I1))),
 'F12': All('m p', And(Iff(LL('m', I1, 'p', I1), ('<', 'm', 'p')), Iff(EQ('m', I1, 'p', I1), ('=', 'm', 'p')))),
 'F13': mono(su, EQ), 'F14': mono(su, LL), 'F15': mono(pd, EQ), 'F16': mono(pd, LL),
 'C4': All('u v r s', Imp(nz('u', 'v', 'r', 's'), Iff(Or(LL(*uv, *rs), EQ(*uv, *rs)), incl(low(*uv), low(*rs)))))}
miss = [k for k, f in want.items() if st(k).c != f or st(k).H or fv(st(k).c)]
out(not miss, f"F7-F16 and C4, which his run_all does not write out again, prove the statements of answer.md: differ {miss}")
# the index of the family in C5 is a variable for numbers: his own theorem 'every d is 0 or a successor' applies to it
hI = hyp(P('I', 'i')); idx = inst(TH['0 or successor'], 'i')
famnum = gen('i', disch(P('I', 'i'), taut(idx.c, idx, hI)))
sig = {t for t in re.findall(r"\('P', '(\w)'", repr(st('C5').c))}
out(famnum.c == All('i', Imp(P('I', 'i'), Or(eq('i', Z), Ex('e', eq('i', KN.S('e')))))) and not famnum.H and {'I', 'K'} <= sig,
    "GAP shown: in the derived C5 every index of the family is 0 or a successor, so only families numbered by numbers are covered")
print(f"-- {n_[0] - bad_[0]} of {n_[0]} pass")
