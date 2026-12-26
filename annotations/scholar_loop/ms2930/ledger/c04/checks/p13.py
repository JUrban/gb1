from common import *
from fractions import Fraction as Q

def smooth(ps, limit):
    s = {1}
    for p in ps:
        s = {x * p ** k for x in s for k in range(20) if x * p ** k <= limit}
    return s

def L01():
    out = []
    for ps in ((2,), (2, 3), (2, 3, 5), (2, 3, 5, 7)):
        bound = Q(1)
        for p in ps: bound *= Q(p, p - 1)
        s = sum(Q(1, n) for n in smooth(ps, 10 ** 5))
        out.append(s < bound and bound - s < Q(1, 50))
    return ok(all(out), "sums of 1/n over numbers built from the first 1-4 primes stay below prod p/(p-1) and come near it")

def L02():
    h = 0; n = 0; good = True
    for k in range(1, 15):
        while n < 2 ** k: n += 1; h += 1 / n
        good &= h >= 1 + k / 2 - 1e-9
    return ok(good, "H(2^k) >= 1+k/2 for k<=14: partial sums pass every bound")

def L03():
    return ok(follows(["S -> T", "~T"], "~S"), "~S follows from S->T, ~T")

def L04():
    f = P(maths(13, 12)); return ok(taut(f), f + " : tautology")

def L05():
    f = P(maths(13, 14)); return ok(f is not None and taut(f), "row as typed: " + ("not well formed" if f is None else f))

def L06():
    f = P("(" + maths(13, 14)); g = parse(P(maths(13, 12)))
    # all places for one added opening bracket
    t = maths(13, 14); cand = []
    for i in range(len(t) + 1):
        if i and t[i - 1].isalpha() and i < len(t) and (t[i].isalpha() or t[i] == "{"): continue
        h = P(t[:i] + "(" + t[i:])
        if h and parse(h) not in cand: cand.append(parse(h))
    passing = [show(c) for c in cand if taut(c) and equiv(c[1], g[1])]
    return ok(taut(f) and equiv(parse(f)[1], g[1]) and equiv(parse(f)[2], g[2]),
              f"with '(' in front: tautology, same members as r12; {len(cand)} well-formed places, {len(passing)} keep(s) the antecedent of r12")

def L07():
    a = parse(P("(" + maths(13, 14))); b = parse(P(maths(13, 15)))
    return ok(taut(b) and equiv(a[1], b[1]) and contradiction("B & ~B") and
              equiv("(~A | B) & ~B", "(~A & ~B) | (B & ~B)"), "r15 tautology; antecedents of r14 and r15 equivalent; B&~B always false")

def L08():
    # the three altitudes: sum of (P-A).(B-C) cyclic is identically 0 (multilinear in 8 variables: test on {0,1}^8)
    good = True
    for a1, a2, b1, b2, c1, c2, p, q in itertools.product((0, 1), repeat=8):
        d = lambda x1, x2, y1, y2, z1, z2: (p - x1) * (y1 - z1) + (q - x2) * (y2 - z2)
        good &= d(a1, a2, b1, b2, c1, c2) + d(b1, b2, c1, c2, a1, a2) + d(c1, c2, a1, a2, b1, b2) == 0
    return ok(good, "a point on two altitudes is on the third: multilinear identity, zero on {0,1}^8, so identically zero")

def kinds():
    n = {}
    pts = list(itertools.product(range(5), repeat=2)); A = (0, 0)
    for B in pts:
        for C in pts:
            if B[0] * C[1] == B[1] * C[0]: continue
            d = lambda X, Y: (X[0] - Y[0]) ** 2 + (X[1] - Y[1]) ** 2
            s = sorted((d(A, B), d(B, C), d(A, C))); x = s[0] + s[1] - s[2]
            k = ("obtuse", "right", "acute")[(x > 0) - (x < 0) + 1]
            n[k] = n.get(k, 0) + 1
    return n

def L09():
    k = kinds(); return ok("obtuse" not in k, f"two cases as typed: {k.get('obtuse', 0)} obtuse triangles on the 5x5 grid fall under neither")

def L10():
    k = kinds(); return ok(set(k) == {"acute", "right", "obtuse"}, f"three cases: all grid triangles in exactly one, {k}")

def L11():
    pr = ["S1 -> T", "S2 -> T", "S3 -> T"]
    return ok(follows(pr + ["S1 | S2 | S3"], "T"), "T follows from the four premises; with S1|S3 only it also follows: " + str(follows(pr + ["S1 | S3"], "T")))

def L12():
    t = maths(13, 24, 2)
    prem = [P(re.sub(r"\\mathfrak\{(\w)\}_(\d)", r"\1\2", maths(13, r, -1)).replace(r"\mathfrak{T}", "T")) for r in (21, 22, 23)]
    dis = P(re.sub(r"\\mathfrak\{(\w)\}_(\d)", r"\1\2", t[len(r"\frac{"):t.rindex("}{")]))
    return ok(follows(prem + [dis], "T"), f"{prem} + {dis} / T, taken from r21-r24")
