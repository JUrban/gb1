"""Referee's own checks for R249.  Nothing of the first reader's code is used, except that J12 looks at one of his theorems."""
import itertools, os, sys
from fractions import Fraction as Q
from math import gcd
N = [0]; BAD = [0]
def out(ok, txt):
    N[0] += 1; BAD[0] += not ok
    print(f"J{N[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")

# ---- numbers as sets, everything from the wording of pages 106 and 107
num = [frozenset()]
for _ in range(12): num.append(frozenset([num[-1]]))
def closure(x):                      # least set with x that contains the elements of its elements
    M, todo = set(), [x]
    while todo:
        y = todo.pop()
        if y not in M: M.add(y); todo += list(y)
    return M
def least(x, univ):                  # the intersection literally
    r = set(univ)
    for k in range(len(univ) + 1):
        for M in map(set, itertools.combinations(univ, k)):
            if x in M and all(e in M for y in M for e in y): r &= M
    return r
out(all(least(num[i], num[:9]) == closure(num[i]) == set(num[:i + 1]) for i in range(9)),
    "1.3: the intersection of page 106 is {0..x} (x<9, all subsets of 9 numbers)")
def functions(a, n, A, vals):        # all functions on Z(n) with f(0)=a and the condition A(y,f(y),f((y)))
    fs = [{num[0]: a}]
    for i in range(n): fs = [{**f, num[i + 1]: z} for f in fs for z in vals if A(num[i], f[num[i]], z)]
    return fs
ix = {x: i for i, x in enumerate(num)}
ok = True; SUM = {}
for a in range(6):
    for n in range(7):
        f = functions(num[a], n, lambda x, y, z: z == frozenset([y]), num); ok &= len(f) == 1
        SUM[a, n] = ix[f[0][num[n]]]; ok &= SUM[a, n] == a + n
        if n: g = functions(num[a], n - 1, lambda x, y, z: z == frozenset([y]), num)[0]; ok &= all(f[0][k] == g[k] for k in g)
out(ok, "1.2: exactly one function on Z(n) for z=(y); it extends the one on Z(n-1); value a+n (a<6, n<7)")
# ---- fractions by brute force
def lt(x, y): return y[1] * x[0] < y[0] * x[1]
def eq(x, y): return y[1] * x[0] == y[0] * x[1]
G = [(i, j) for i in range(1, 7) for j in range(1, 7)]
ok = all((lt(x, y), eq(x, y)) == (Q(*x) < Q(*y), Q(*x) == Q(*y)) for x in G for y in G)
ok &= all(lt(x, y) + eq(x, y) + lt(y, x) == 1 for x in G for y in G)
for x in G:
    for y in G:
        a, b = lt(x, y), eq(x, y)
        if a or b:
            for z in G:
                c, d = lt(y, z), eq(y, z)
                if (a and (c or d)) or (b and c): ok &= lt(x, z)
                if b and d: ok &= eq(x, z)
out(ok, "F1-F7: order and equivalence of all fractions with members 1..6")
def med(x, y): return (x[0] + y[0], x[1] + y[1])
ok = all(lt(x, med(x, y)) and lt(med(x, y), y) for x in G for y in G if lt(x, y))
ok &= all(lt(x, (2 * x[0], x[1])) and lt((x[0], 2 * x[1]), x) and lt(x, (x[0] + 1, 1)) for x in G)
ok &= all(lt((m, 1), (p, 1)) == (m < p) and eq((m, 1), (p, 1)) == (m == p) for m in range(9) for p in range(9))
out(ok, "F8-F12 on the same fractions")
def plus(x, y): return (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
def times(x, y): return (x[0] * y[0], x[1] * y[1])
H = [(i, j) for i in range(1, 5) for j in range(1, 5)]
ok = all(op(x, z) == op(z, x) for op in (plus, times) for x in H for z in H)
prs = [(x, y, lt(x, y)) for x in H for y in H if lt(x, y) or eq(x, y)]
for x, y, s in prs:
    for z, w, t in prs:
        for op in (plus, times):
            u, v = op(x, z), op(y, w); ok &= lt(u, v) if s or t else eq(u, v)
out(ok, "F13-F16 with both places changed at once (the reader states one place), members 1..4")
Z0 = [(i, j) for i in range(3) for j in range(3)]
out(eq((1, 1), (0, 0)) and eq((0, 0), (2, 1)) and not eq((1, 1), (2, 1)) and
    all(0 in x + y + z for x in Z0 for y in Z0 for z in Z0 if eq(x, y) and eq(y, z) and not eq(x, z)), "F17: ~ fails to be transitive only with a 0")
# ---- the step C1 in the fractions themselves
X = lambda x: lt(x, (1, 1)) or x == (1, 1)
one = X((1, 1)) and not X((2, 1))
three = all(X(x) for y in G if X(y) for x in G if lt(x, y))
same = all(lt(z, (1, 1)) == lt(z, (2, 2)) for z in G)
out(one and three and same and eq((1, 1), (2, 2)) and not X((2, 2)) and not any(X(y) and lt((1, 1), y) for y in G),
    "C1 as reasoned fails: {x<(1,1)} with (1,1) added has (1),(2),(3), F5 holds, (2,2) is missing; only (4) is violated")
# ---- which premises entail which step: all relations on three points
P3 = range(3); pairs = [(i, j) for i in P3 for j in P3]
rels = [frozenset(p for k, p in enumerate(pairs) if b >> k & 1) for b in range(512)]
subs = [frozenset(i for i in P3 if b >> i & 1) for b in range(8)]
def c3(R, C): return all(x in C for x, y in R if y in C)
def c4(R, C): return all(any((x, y) in R for y in C) for x in C)
bad34 = bad3 = seen = 0
for R in rels:
    good = [C for C in subs if C and c3(R, C)]
    for T in rels:
        if not all((x, z) in R for x, y in T for z in P3 if (y, z) in R): continue       # F5
        sym = {(y, x) for x, y in T}
        if sym != set(T): continue                                                       # F2
        for C in good:
            resp = all(x in C for x, y in T if y in C)
            bad3 += not resp
            if c4(R, C): seen += 1; bad34 += not resp
out(bad3 > 0 and bad34 == 0 and seen > 0, f"C1 over all relations on 3 points: from F5,(3) {bad3} failures; with (4) added 0 failures in {seen} cases")
bad = seen = 0
for R in rels:
    for T in rels:
        if not all(((x, y) in R) + ((x, y) in T) + ((y, x) in R) == 1 for x in P3 for y in P3 if x != y): continue
        if not all((x, x) in T and (x, x) not in R for x in P3): continue
        cs = [C for C in subs if c3(R, C) and all(x in C for x, y in T if y in C)]
        for C in cs:
            for D in cs: seen += 1; bad += not (C <= D or D <= C)
out(bad == 0 and seen > 0, f"C2 from F7, (3) and C1 alone: 0 failures in {seen} cases")
b1 = b2 = 0
for R in rels:
    if not all((x, z) in R for x, y in R for z in P3 if (y, z) in R): continue           # F4
    if not all(any((x, m) in R and (m, y) in R for m in P3) for x, y in R): continue     # F8
    if not all(any((x, y) in R for x in P3) for y in P3): continue                       # F10
    for u in P3:
        C = frozenset(x for x in P3 if (x, u) in R)
        rest = bool(C) and c3(R, C) and c4(R, C)
        b1 += not rest; b2 += len(C) == 3
out(b1 == 0 and b2 > 0, f"C3: F4,F8,F10 give (1),(3),(4); (2) fails {b2} times, so 'u is not below u' (F7) is needed")
bad = seen = 0
for R in rels:
    cuts = [C for C in subs if C and len(C) < 3 and c3(R, C) and c4(R, C)]
    for D in cuts:
        inner = [C for C in cuts if C <= D]
        for k in range(1, len(inner) + 1):
            for fam in itertools.combinations(inner, k):
                U = frozenset().union(*fam); seen += 1
                bad += not (U in cuts and all(C <= U for C in fam) and all(U <= E for E in subs if all(C <= E for C in fam)))
out(bad == 0 and seen > 0, f"C5 with arbitrary sets of cuts as families, over all relations on 3 points: 0 failures in {seen} cases")
# ---- how general the first reader's C5 is: is the family index of the sort of the numbers?
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'proof', 'checks'))
import kernel as K, fractions_cuts as FC
c5 = next(t for k, t in FC.TH.items() if k.startswith('C5'))
ax = K.inst(FC.TH['0 or successor'], 'i')
allnum = K.gen('i', ax)                                   # "every i is 0 or a successor", i the index letter
H2 = c5.c[2][1]                                          # "every K_i with i in I is a cut"
out(H2 == FC.H2 and H2[0] == 'all' and allnum.c[0] == 'all' and K.inst(K.hyp(H2), K.S(K.Z)).c[1] == K.P('I', K.S(K.Z)),
    "C5 as derived has families K_i with i a NUMBER (the kernel proves every i is 0 or a successor), so not all families")
# ---- C6 and C4 on the fractions with members to 12
B = [(i, j) for i in range(1, 13) for j in range(1, 13)]
mid = lambda x: lt((1, 1), x) and lt(x, (2, 1)); upto = lambda x: not lt((1, 1), x)
ok = all(mid(med(x, (2, 1))) and lt(x, med(x, (2, 1))) for x in B if mid(x)) and mid((3, 2)) and not mid((1, 1)) and lt((1, 1), (3, 2))
ok &= upto((1, 1)) and not upto((2, 1)) and all(upto(x) for y in B if upto(y) for x in B if lt(x, y)) and not any(upto(y) and lt((1, 1), y) for y in B)
ok &= all((not lt(y, x)) == (not lt(y, x) and all(lt(z, y) for z in B if lt(z, x))) for x in G for y in G)
ok &= all(lt(y, x) and not lt(y, y) for x in G for y in G if lt(y, x))
out(ok, "C6 (sets for (3) and (4)) and C4 (y itself is the witness for the converse), by search")
print(f"-- {N[0]} checks, {BAD[0]} failed")
