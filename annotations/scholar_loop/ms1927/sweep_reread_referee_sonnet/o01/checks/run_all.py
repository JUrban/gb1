"""Referee's own checks. No code of the first reader is used."""
from itertools import product
from math import isqrt

R = range(1, 13)
OUT = []


def check(ok, msg):
    OUT.append(bool(ok))
    print(f"J{len(OUT):02d} {'PASS' if ok else 'FAIL'} {msg}")


# rectangle of terms: cell (group i, place j)
def rows(p, q):
    return [[(i, j) for j in range(q)] for i in range(p)]


def cols(p, q):
    return [[rows(p, q)[i][j] for i in range(p)] for j in range(q)]


# J01: regrouping plus reordering alone turns p(q a) into q(p a); no product of numbers is used
ok = all(sorted(sum(rows(p, q), [])) == sorted(sum(cols(p, q), []))
         and len(cols(p, q)) == q and all(len(g) == p for g in cols(p, q)) for p, q in product(R, R))
check(ok, "p groups of q equal terms rearrange into q groups of p (p,q<=12): p(qa)=q(pa) by the grant used for 2)")


# J02: the page's product is a.1=a, a.(n+1)=a.n+a
def mul(a, b):
    r = a
    for _ in range(b - 1):
        r += a
    return r


bad = [(p, q) for p, q in product(R, R) if mul(q, p) != sum(map(len, rows(p, q)))]
check(not bad, "with the page's recursion adding the group sizes of p groups of q is literally the computation of q.p (b.p means b added p times)")

# J03: the same recursion does not by itself give commutativity: ordinals below w^2 as pairs (w-part, finite)
def oadd(x, y):
    return (x[0] + y[0], y[1]) if y[0] else (x[0], x[1] + y[1])


def omul_fin(x, n):
    r = x
    for _ in range(n - 1):
        r = oadd(r, x)
    return r


w, two = (1, 0), (0, 2)
lhs = omul_fin(oadd(w, (0, 1)), 2)                 # (a+1).2
rhs = oadd(omul_fin(w, 2), two)                    # a.2+2
check(lhs != rhs, f"a.(n+1)=a.n+a does not give (a+1).b=a.b+b without induction (ordinals: {lhs} vs {rhs})")


# J04: Weyl relation yx=xy+1 realised as y=d/dX, x=multiplication by X
def X(f):
    return [0] + f


def D(f):
    return [i * c for i, c in enumerate(f)][1:]


def same(f, g):
    n = max(len(f), len(g))
    return f + [0] * (n - len(f)) == g + [0] * (n - len(g))


F = [list(c) for c in product(range(3), repeat=4)]
ok = all(same(D(X(f)), [a + b for a, b in zip(X(D(f)) + [0] * 5, f + [0] * 5)]) for f in F)
ok = ok and any(not same(D(X(f)), X(D(f))) for f in F)
check(ok, "model behind claim C: yx=xy+1 is realised and y(x a) differs from x(y a); its numbers x,y are not finite counts")


# J05: strict reading, own nonstandard multiple: blocks (i,k), (i,k).a = i*a[shifted]+k*a on integer pairs
def act(n, a):
    i, k = n
    u, v = a
    return (i * u * u + k * u, i * v + k * v)      # first component not additive in a


nums = [(i, k) for i in range(0, 3) for k in range(1, 4)]
mags = [(u, v) for u in range(1, 4) for v in range(1, 4)]
add = lambda a, b: (a[0] + b[0], a[1] + b[1])
rec = all(act((n[0], n[1] + 1), a) == add(act(n, a), a) for n in nums for a in mags)
two_fails = any(act(n, add(a, b)) != add(act(n, a), act(n, b)) for n in nums for a in mags for b in mags)
check(rec and two_fails, "recursion equations for multiples hold and 2) fails (nonstandard block)")


# J06-J09: R030 on measures sqrt2, sqrt3 (exact integer comparisons)
def below(a, b, k):                                 # a/b < sqrt k, k not a square
    return a * a < k * b * b


def below_sum(a, b):                                # a/b < sqrt2+sqrt3
    t = a * a - 5 * b * b
    return t < 0 or t * t < 24 * b ** 4


BIG = 4000


def split_sum(a, b):
    for m in range(1, BIG):
        n = m
        p = isqrt(2 * m * m)                        # largest p with p/m<sqrt2
        q = isqrt(3 * n * n)
        if (p * n + q * m) * b >= a * m * n:
            return True
    return False


S = [(a, b) for a, b in product(range(1, 41), repeat=2)]
low = [s for s in S if below_sum(*s)]
check(all(split_sum(*s) for s in low), f"sum: every one of {len(low)} pairs below sqrt2+sqrt3 (a,b<=40) lies under a sum of a pair of M and one of N")
ok = all(below_sum(p * n + q * m, m * n) for p, m, q, n in product(range(1, 15), repeat=4)
         if below(p, m, 2) and below(q, n, 3))
check(ok, "sum: every sum of pairs (entries <=14) lies below sqrt2+sqrt3")


def split_prod(a, b):
    return any(isqrt(2 * m * m) * isqrt(3 * m * m) * b >= a * m * m for m in range(1, BIG))


lowp = [s for s in S if below(s[0], s[1], 6)]
check(all(split_prod(*s) for s in lowp), f"product: every one of {len(lowp)} pairs below sqrt6 lies under a product of pairs")
ok = all(below(p * q, m * n, 6) for p, m, q, n in product(range(1, 15), repeat=4)
         if below(p, m, 2) and below(q, n, 3))
check(ok, "product: every product of pairs (entries <=14) lies below sqrt6")

print(f"{sum(OUT)} of {len(OUT)} checks pass")
