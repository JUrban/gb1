import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kernel as KN
from fractions_cuts import *
N = [0]
def out(ok, txt): N[0] += 1; print(f"K{N[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")
def rejected(f):
    try: f()
    except KN.Bad: return True
    return False
# K01 the nine starting equations on the sets 0,(0),((0)),... with "number up to b" as page 106 defines it
def num(k):
    x = frozenset()
    for _ in range(k): x = frozenset([x])
    return x
W = [num(i) for i in range(8)]
def Zb(b):          # intersection of all sets of numbers that contain b and with y every element of y
    good = [set(M) for k in range(9) for M in itertools.combinations(W, k) if W[b] in M and all(e_ in M for y in M for e_ in y)]
    return set.intersection(*good)
ZZ = [Zb(i) for i in range(8)]
ok = ZZ[0] == {W[0]} and all(ZZ[i + 1] == ZZ[i] | {W[i + 1]} for i in range(7)) and all(W[i + 1] not in ZZ[i] for i in range(7))
def rec(a0, g, k):
    for _ in range(k): a0 = g(a0)
    return a0
ok &= all(rec(i, lambda y: y + 1, k) == i + k and rec(0, lambda y: y + i, k) == i * k for i in range(30) for k in range(30))
out(ok and len(KN.AXIOMS) == 9, "the 9 starting equations: Z(0)={0}, Z(Sb)=Z(b)+{Sb} on sets (b<7), sum and product by recursion (<30)")
# K02 the checker refuses wrong steps
x_ = 'x'
bad = [lambda: ring(a, b), lambda: taut(lt(a, b), hyp(lt(b, a))), lambda: gen(a, hyp(lt(a, b))), lambda: KN.Thm(None, (), F),
       lambda: cc(eq(a, c), hyp(eq(a, b))), lambda: exE(hyp(Ex('x', lt(x_, a))), 'x', hyp(lt(x_, a))),
       lambda: exI(Ex('x', lt(x_, a)), b, hyp(lt(c, a))), lambda: induct(a, lt(a, b), hyp(lt(Z, b)), hyp(lt(a, b))),
       lambda: taut(L(m, n, r, s), hyp(L(m, n, p, q)), hyp(L(p, q, r, s))), lambda: taut(Not(lt(Z, a)))]
out(all(rejected(f) for f in bad), f"the checker refuses {len(bad)} wrong steps")
# K03 every proved statement without set letters and without "there is" also holds when simply computed
R = [4]     # one and the same range 0..R-1 for all quantifiers of a statement
def ev(A, env):
    h = A[0]
    if h == 'all': return all(ev(A[1], (i,) + env) for i in range(R[0]))
    if h == 'F': return False
    if h == '->': return not ev(A[1], env) or ev(A[2], env)
    if h == '&': return ev(A[1], env) and ev(A[2], env)
    if h == '|': return ev(A[1], env) or ev(A[2], env)
    x, y = tm(A[1], env), tm(A[2], env); return x == y if h == '=' else x < y if h == '<' else x <= y
def tm(t, env):
    if t[0] == 'b': return env[t[1]]
    if t[0] == '0': return 0
    if t[0] == 'S': return tm(t[1], env) + 1
    return tm(t[1], env) + tm(t[2], env) if t[0] == '+' else tm(t[1], env) * tm(t[2], env)
plain = [k for k, t in TH.items() if "'ex'" not in repr(t.c) and "'P'" not in repr(t.c)]
wrong = []
for k in plain:
    R[0] = 3 if repr(TH[k].c).count("'all'") > 5 else 4
    if not ev(TH[k].c, ()): wrong.append(k)
out(not wrong and len(plain) > 40, f"{len(plain)} of the proved statements computed for small numbers: exceptions {wrong}")
# K04 p and q exchanged in r17 (not what stands there): the relation would not be an order
out(1 * 1 < 2 * 2, "with p.m < q.n for q.m < p.n the fraction (1,2) would lie below itself")
def thm(k): return not TH[k].H and not fv(TH[k].c)
nums = [k for k in TH if k[0] not in 'FC' and TH[k].c not in KN.AXIOMS.values()]
out(len(nums) == 27 and all(map(thm, nums)), f"laws of numbers derived: {len(nums)} (sum, product, order, from the 9 equations)")
# the statements are written out again here and compared with what was proved
X6 = nz(m, n, p, q, r, s)
def is_(key, f): k = next(k for k in TH if k.split()[0] == key); return thm(k) and TH[k].c == f, k
want = {
 'F1': All('m n', E(m, n, m, n)), 'F2': All('m n p q', Imp(E(m, n, p, q), E(p, q, m, n))),
 'F3': All('m n p q r s', Imp(X6, E(m, n, p, q), E(p, q, r, s), E(m, n, r, s))),
 'F4': All('m n p q r s', Imp(X6, L(m, n, p, q), L(p, q, r, s), L(m, n, r, s))),
 'F5': All('m n p q r s', Imp(X6, E(m, n, p, q), L(p, q, r, s), L(m, n, r, s))),
 'F6': All('m n p q r s', Imp(X6, L(m, n, p, q), E(p, q, r, s), L(m, n, r, s))),
 'C1': Imp(Cut(C), All('m n p q', Imp(nz(m, n), C(p, q), E(m, n, p, q), C(m, n)))),
 'C2': Imp(Cut(C), Cut(DD), Or(incl(C, DD), incl(DD, C))), 'C3': All('u v', Imp(nz('u', 'v'), Cut(Pr('u', 'v')))),
 'C5': Imp(H1, H2, H4, Cut(DD), And(Cut(U), All('i m n', Imp(P('I', 'i'), P('K', 'i', m, n), U(m, n))), Imp(ub, incl(U, EE))))}
for k in [k for k in TH if k[0] in 'FC' and k[1].isdigit()]:
    f = want.get(k.split()[0]); out(thm(k) and (f is None or TH[k].c == f), "derived: " + k)
# the four steps changed after the referee
import mend
out(mend.f17(), "F17: beside the fractions of r15 (0,0) breaks F3, any (0,n) breaks F10, any (m,0) breaks F9 (last two derived; all: members < 5)")
out(mend.c2(), "C2: derived from (3) for C, (3) and C1 for D, F7; on all pairs of sets of 6 fractions none of (3) C, (3) D, C1 D can be left out")
out(mend.c3(), "C3: F1 and F7 give that x is not below x; the order in which all is below all fulfils F4, F8, F10 but not F1 with F7")
out(mend.c5_letters(), "C5: the four properties of the union derived with set letters for one K, the union and D; no numbering of the family")
r5 = mend.c5_model(); out(r5[0], f"C5: all {r5[1]} non-empty families of cuts of a model of 13 cells, least among all 8192 sets")
# the step F13-F16, changed after the second report of the referee
import mend2 as M2
out(M2.a_closure(), "F13-F16 (a): sum and product of two fractions are fractions, derived")
out(M2.b_first(), "F13-F16 (b): the four laws for the first member are the statements meant (compared letter by letter)")
out(M2.c_second(), "F13-F16 (c): x+y and y+x, x.y and y.x are the same pair; hence the four laws for the second member, derived")
out(M2.d_both(), "F13-F16 (d): both members replaced, ~ and < in every combination (8 laws), derived with F3-F6")
out(M2.small(), "F13-F16: closure, exchange, both members, on all fractions with members 1-4")
out(M2.against(), "F13-F16: the operation (q.m,n) respects ~ and < in the first member only; it violates the exchange (c)")
print(f"-- {N[0]} checks; {KN.Thm.count} steps of derivation")
