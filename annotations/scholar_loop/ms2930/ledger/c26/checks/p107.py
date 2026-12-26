from common import *
from fractions import Fraction as Q
def rec(step, a, n):
    v = a
    for x in range(n): v = step(x, v)
    return v
T = [(a, n) for a in range(8) for n in range(8)]

@claim("L11")
def _():
    ok = all(rec(lambda x, y: y + 1, a, n) == a + n for a, n in T)
    zx = all(rec(lambda x, y: x + 1, a, n) == a + n for a, n in T); zy = all(rec(lambda x, y: y, a, n) == a + n for a, n in T)
    return ok and not zx and not zy, f"z=(y): f(n)=a+n in {len(T)} cases; z=(x): {zx}; z=y: {zy}"
@claim("L12")
def _():
    U = [num(i) for i in range(12)]; s = lambda v: frozenset([v]); ok = True
    for a in range(5):
        f = {(num(0), num(a))}
        for i in range(6): f.add((num(i + 1), s(dict(f)[num(i)])))
        ok &= all([z for (n, z) in f if n == num(m)] == [num(a + m)] for m in range(7))
    return ok, "on the sets 0,(0),((0)),...: exactly one second member beside n, and it is a+n (a<5, n<7)"
@claim("L13")
def _():
    ok = all(rec(lambda x, y: y + b, 0, n) == b * n for b, n in T)
    return ok, f"f(0)=0, f((n))=f(n)+b gives b.n in {len(T)} cases"
@claim("L14")
def _():
    # the first writing a for b, a being also the start value, for which 0 is put
    old = {rec(lambda x, y: y + 0, 0, n) for n in range(8)}
    return old == {0}, f"with a in place of b and 0 for a every value is {old}: only b gives a product"
@claim("L15")
def _():
    from p106 import Z, U
    le = {(a, b) for a in range(7) for b in range(7) if num(a) in Z(num(b), U)}; I = range(7)
    ok = le == {(a, b) for a in I for b in I if a <= b}
    order = all((a, a) in le for a in I) and all((a, c) in le for a, b in le for b2, c in le if b == b2) and all(a == b for a, b in le if (b, a) in le) and all((a, b) in le or (b, a) in le for a in I for b in I)
    return ok and order, "a in Z(b) iff a<=b for a,b<=6; reflexive, transitive, antisymmetric, total"
@claim("L16")
def _():
    from p106 import Z, U
    I = range(7); lt = {(a, b) for a in I for b in I if num(a) in Z(num(b), U) and num(a) != num(b)}
    # independent description: b is reached from a by one or more steps to the next number
    reach = {(a, a + k) for a in I for k in range(1, 7) if a + k <= 6}
    return lt == reach, "a<=b & a!=b holds exactly when b comes from a by one or more successor steps (a,b<=6)"
F = [(m, n) for m in range(1, 9) for n in range(1, 9)]
@claim("L17")
def _():
    ok = all((q * m < p * n) == (Q(m, n) < Q(p, q)) for m, n in F for p, q in F)
    alt = all((p * m < q * n) == (Q(m, n) < Q(p, q)) for m, n in F for p, q in F)
    return ok and not alt, f"m/n<p/q in all {len(F)**2} pairs; with p and q exchanged: {alt}"
@claim("L18")
def _():
    ok = all((q * m == p * n) == (Q(m, n) == Q(p, q)) for m, n in F for p, q in F)
    G = [x for x in F if max(x) <= 5]; e = lambda x, y: y[1] * x[0] == y[0] * x[1]; l = lambda x, y: y[1] * x[0] < y[0] * x[1]
    eq = all(e(x, x) for x in G) and all(not (e(x, y) and e(x, z)) or e(y, z) for x in G for y in G for z in G)
    comp = all(not (e(x, y) and l(x, z)) or l(y, z) for x in G for y in G for z in G)
    tri = all(e(x, y) + l(x, y) + l(y, x) == 1 for x in G for y in G)
    return ok and eq and comp and tri, "m/n=p/q; equivalence relation, compatible with <, exactly one of <,=,> (members <=8, triples <=5)"
@claim("L19")
def _():
    G = [(m, n) for m in range(4) for n in range(4)]; e = lambda x, y: y[1] * x[0] == y[0] * x[1]
    bad = next((x, y, z) for x in G for y in G for z in G if e(x, y) and e(y, z) and not e(x, z))
    return True, f"with 0 admitted the equivalence is not transitive: {bad}; so the condition is needed"
@claim("L20")
def _(): return None, "the four properties are not listed on the page"
@claim("L21")
def _(): return None, "place of a closing bracket; the matter does not depend on it"
