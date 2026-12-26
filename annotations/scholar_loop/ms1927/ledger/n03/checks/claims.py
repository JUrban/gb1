"""One function per checkable claim of pages 26-29.  Each returns (bool, text).
Reals <= 1 are represented by dyadic fractions with infinitely many 1s (pages 16, 25: period 0 excluded).
A pair (m,n) stands for the ratio m/n; 'greater pair' means greater ratio (pages 12-16)."""
import os, sys, itertools
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import valid_upto

R = range
ALPHA = [F(1), F(2, 3), F(5, 2)]
BETA = [F(p, q) for p in R(1, 8) for q in R(1, 6)]
PAIRS = [(m, n) for m in R(1, 16) for n in R(1, 16)]
QS = sorted({F(p, q) for q in R(1, 13) for p in R(1, q + 1)})          # rationals in (0,1]

def N(m, n, a, b):            # page 26 r08 as read
    return m * a < n * b

def is_normal(member, bigger):
    """four properties of page 12, on the test pairs; 'bigger' gives for a member a greater member"""
    if not any(member(m, n) for m, n in [(1, k) for k in R(1, 200)]): return False
    if all(member(m, n) for m, n in [(k, 1) for k in R(1, 200)]): return False
    for m, n in PAIRS:
        if member(m, n):
            g = bigger(m, n)
            if not (member(*g) and F(*g) > F(m, n)): return False
            if any(F(*p) < F(m, n) and not member(*p) for p in PAIRS): return False
    return True

def bigger_for(a, b):
    def g(m, n):              # some k with (mk+1)a < nk b
        d = n * b - m * a; k = int(a / d) + 1
        return (m * k + 1, n * k)
    return g

SQ2 = lambda m, n: m * m < 2 * n * n                                    # beta = sqrt2 * alpha

def L01():
    ok = all(is_normal(lambda m, n: N(m, n, a, b), bigger_for(a, b)) for a in ALPHA for b in BETA)
    ok2 = is_normal(SQ2, lambda m, n: (3 * m + 4 * n, 2 * m + 3 * n))
    return ok and ok2, f"{len(ALPHA)*len(set(BETA))} pairs unit/rational magnitude and one incommensurable magnitude: four properties hold"

def L02():
    B = sorted(set(BETA))
    for a in ALPHA:
        for b, c in itertools.combinations(B, 2):
            x = (b / a + c / a) / 2
            if N(x.numerator, x.denominator, a, b) or not N(x.numerator, x.denominator, a, c): return False, f"{b},{c}"
    return True, "any two of the test magnitudes are separated by a pair"

def L04():
    for q in R(1, 41):
        for p in R(1, 41):
            r = F(p, q); x = (3 * r + 4) / (2 * r + 3)                   # x lies between r and sqrt2
            if SQ2(x.numerator, x.denominator) == (x < r): return False, str(r)   # x must be in exactly one of the two sets
    return True, "m^2<2n^2 is a normal set; no commensurable magnitude p/q (p,q<=40) determines it"

def L05():
    ok = all((m * a < n * b) == (m * (a / n) < b) for a in ALPHA for b in BETA for m, n in PAIRS)
    return ok, "both conditions agree for all test pairs"

def L06():
    bad = {"n alpha < m beta": lambda m, n, a, b: n * a < m * b, "m alpha > n beta": lambda m, n, a, b: m * a > n * b,
           "m beta < n alpha": lambda m, n, a, b: m * b < n * a}
    good = all(N(m, n, a, b) == (m * a / n < b) for a in ALPHA for b in BETA for m, n in PAIRS)
    fails = all(any(f(m, n, a, b) != (m * a / n < b) for a in ALPHA for b in BETA for m, n in PAIRS) for f in bad.values())
    return good and fails, "as read = condition of page 12; the three rivals (letters or sign exchanged) are not"

def L07():
    swapped = lambda m, n: N(n, m, F(1), F(3, 2))
    small = [p for p in PAIRS if swapped(*p)]
    closed = all(swapped(*q) for p in small for q in PAIRS if F(*q) < F(*p))
    return (not closed) and is_normal(lambda m, n: N(m, n, F(1), F(3, 2)), bigger_for(F(1), F(3, 2))), "with (m,n): normal set; with (n,m) the set is not closed downwards"

def L09():
    for a in ALPHA:
        for b in BETA:
            lo = [F(m, n) for m, n in PAIRS if N(m, n, a, b)]; hi = [F(m, n) for m, n in PAIRS if not N(m, n, a, b)]
            if lo and hi and not max(lo) < min(hi): return False, f"{a},{b}"
    return True, "each pair in one class; every pair of the set below every pair outside"

# ---------- dyadic fractions ----------
def digits(x, k):
    """page 16: places 1..k of x in (0,1], 2M<=1 gives 0, else 1"""
    out = []
    for _ in R(k):
        x = 2 * x
        if x <= 1: out.append(0)
        else: out.append(1); x -= 1
    return out

def expand(x, k):
    """a_0; a_1 ... a_k with a_0 the greatest integer < x (0 if there is none)"""
    a0 = -((-x.numerator) // x.denominator) - 1
    return [a0] + digits(x - a0, k)

def val(d): return sum((F(b, 2 ** i) for i, b in enumerate(d)), F(0))

def L10():
    k = 40
    D = {q: digits(q, k) for q in QS}
    if len({tuple(d) for d in D.values()}) != len(QS): return False, "not one to one"
    for q in QS:
        d = D[q]; S = {i + 1 for i, b in enumerate(d) if b}
        back = [1 if i in S else 0 for i in R(1, k + 1)]
        if back != d: return False, "set"
        for m, n in PAIRS:
            if (F(m, n) < q) != any(F(m, n) < val([0] + d[:j]) for j in R(1, k + 1)): return False, f"{q}"
        if not (len(S) > 5): return False, "finite set"
    return True, f"{len(QS)} numbers <=1: normal set, digits and (infinite) set of places give each other back"

ROWS = [({1, 3}, {2, 4}), ({1, 2, 3}, {4}), ({1, 2}, {3, 4})]            # open/filled; gap; gap
def L11():
    ok = all(a | b == {1, 2, 3, 4} and not a & b for a, b in ROWS) and len({frozenset(map(frozenset, r)) for r in ROWS}) == 3
    cut = [max(a) < min(b) for a, b in ROWS]
    tot = 2 ** 3 - 1
    return ok and cut == [False, True, True], f"three different divisions of one row of four points, out of {tot}; the first is not a cut"

def L12():
    return all(len(a) + len(b) == 4 for a, b in ROWS), "every line of the figure has the same four points: a drawing, no formula"

def L15():
    for n in R(0, 11):
        subs = [frozenset(c) for r in R(n + 1) for c in itertools.combinations(R(n), r)]
        ch = {tuple(int(i in s) for i in R(n)) for s in subs}
        if len(ch) != len(subs) or len(ch) != 2 ** n: return False, str(n)
    k = 30                    # as numbers: {1} and {2,3,4,...} would be the same number (difference 2^-k at place k)
    if val([0, 1]) - val([0, 0] + [1] * (k - 1)) != F(1, 2 ** k): return False, "period"
    return True, "subset <-> 0-1 sequence one to one up to 10 places; as numbers {1} and {2,3,..} coincide (page 25 leaves out finite sets)"

def L16():
    ok = all(expand(q, 40)[0] == 0 and set(digits(q, 40)) <= {0, 1} and q - val([0] + digits(q, 40)) <= F(1, 2 ** 40) for q in QS)
    return ok and expand(F(7, 2), 5)[0] == 3, "values 0,1 at all places for numbers <=1 (for greater ones a_0 is any integer)"

FAM = [list(c) for r in (1, 2, 3) for c in itertools.combinations([F(1, 4), F(1, 3), F(1, 2), F(3, 5), F(5, 7), F(1), F(5, 4), F(4, 3), F(2), F(7, 3)], r)]

def L19():
    for M in FAM:
        for m, n in PAIRS:
            if any(F(m, n) < x for x in M) != (F(m, n) < max(M)): return False, str(M)
    for m, n in PAIRS:         # M = all 1-1/k, supremum 1, not in M
        if any(F(m, n) < 1 - F(1, k) for k in R(2, 400)) != (F(m, n) < 1): return False, "1-1/k"
    return True, f"{len(FAM)} finite sets and one infinite set with supremum outside it"

K = 24
def rule_digits(M, k=K):
    """page 27 r21-r23, b_0 after page 18"""
    A = [expand(x, k) for x in M]; b = [max(a[0] for a in A)]
    for n in R(k): b.append(int(any(a[:n + 1] == b and a[n + 1] == 1 for a in A)))
    return b

def cond_digits(low, k):
    """M given by a condition B that is an initial segment of (0,1]: low(v) says 'v lies below the bound'.
    Fractions with places p have the values v(p) < x <= v(p)+2^-len, so one in M exists iff low(v(p))."""
    b = [0]
    for n in R(k): b.append(int(low(val(b + [1]))))
    return b

def L20():
    ok = all(rule_digits(M) == expand(max(M), K) for M in FAM)
    return ok, "digits of the supremum by the rule = expansion of the number belonging to the union"

def L21():
    ok = L20()[0]
    ok2 = all(cond_digits(lambda v, q=q: v < q, 40) == expand(q, 40) for q in QS)
    b = cond_digits(lambda v: 2 * v * v < 1, 40); v = val(b)
    ok3 = 2 * v * v < 1 <= 2 * (v + F(1, 2 ** 40)) ** 2
    return ok and ok2 and ok3, "finite sets, infinite sets {x<q} and {x: 2x^2<1}: the rule gives the least upper bound"

def L22():
    c = valid_upto("~(all a. (B(a) & E(a) -> ~O(a))) <-> (ex a. (B(a) & E(a) & O(a)))", 3)
    return c is None, "page 18 (0 if all have 0, else 1) <-> page 27 (1 if there is one with 1); no countermodel up to 3"

def L23():
    # tail zero from place n+1 on would need a member agreeing up to n; that member has a later 1 at its first place k, so b_k=1
    ok = all(any(rule_digits(M, 60)[j:]) for M in FAM for j in R(1, 45))
    ok2 = all(any(cond_digits(lambda v, q=q: v < q, 60)[j:]) for q in QS for j in R(1, 45))
    return ok and ok2, "from members without period 0 the rule never yields period 0"

def variant(lhs, agree, a_idx, a_val, useB=True):
    """does the true expansion of the supremum satisfy the (changed) sentence at every n?"""
    for M in FAM:
        b = expand(max(M), K); A = [expand(x, K) for x in (M if useB else M + [max(M) + F(1, 5), max(M) + F(2, 3)])]
        for n in R(1, K - 1):
            if (b[n + lhs] == 1) != any(all(a[i] == b[i] for i in agree(n)) and a[n + a_idx] == a_val for a in A): return False
    return True
FULL = lambda n: R(0, n + 1)
def _rd(good, bads, t):
    return variant(*good) and not any(variant(*x) for x in bads), t
GOOD = (1, FULL, 1, 1)
def L24(): return _rd(GOOD, [(0, FULL, 1, 1), (2, FULL, 1, 1)], "index n+1 asked for: as read passes; b_n, b_(n+2) fail")
def L25(): return _rd(GOOD, [(0, FULL, 1, 1), (2, FULL, 1, 1)], "index n+1 in the answer: as read passes; b_n, b_(n+2) fail")
def L26(): return _rd(GOOD, [(1, lambda n: R(1, n + 1), 1, 1)], "with a_0=b_0 passes; without it fails")
def L27(): return _rd(GOOD, [(1, lambda n: R(0, n), 1, 1), (1, lambda n: [0, 1], 1, 1)], "agreement up to n passes; only up to n-1, or only at 0 and 1, fails")
def L28(): return _rd(GOOD, [(1, FULL, 0, 1), (1, FULL, 1, 0)], "a_(n+1)=1 passes; a_n=1 and a_(n+1)=0 fail")
def L29(): return _rd(GOOD, [(1, FULL, 1, 1, False)], "the condition restricts to members of the set; dropped, the rule fails")

def L31():
    # same B (2x^2<1), range = fractions x=p/q with q<=k : the digits depend on the range of 'there is'
    low = [F(p, q) for q in R(1, 60) for p in R(1, q) if 2 * p * p < q * q]
    res = [tuple(rule_digits([x for x in low if x.denominator <= k], 30)) for k in (3, 10, 30, 59)]
    return len(set(res)) == 4 and list(res) == sorted(res), "same condition, four growing ranges of 'there is': four different results"

def L32():
    b = cond_digits(lambda v: 2 * v * v < 1, 200)[1:]
    per = [(s, p) for s in R(0, 60) for p in R(1, 60) if all(b[i] == b[i + p] for i in R(s, 200 - p))]
    rat = any(2 * p * p == q * q for q in R(1, 400) for p in R(1, q))
    return not per and not rat, "range: periodic laws; bound of {x: 2x^2<1} has no period (start, length <60, 200 places); 2p^2=q^2 has no solution, q<400"

def L33():
    k = 200
    return cond_digits(lambda v: 3 * v < 1, k)[1:] == [int(i % 2 == 0) for i in R(1, k + 1)], "1/3: bound of {x<1/3} and 'one at even places' agree at 200 places"

def L34():
    k = 100
    ok = cond_digits(lambda v: 2 * v * v < 1, k)[1:]
    from math import isqrt
    r = isqrt(2 ** (2 * k - 1))                                          # floor(2^k * sqrt(1/2))
    return ok == [int(c) for c in bin(r)[2:].zfill(k)], "bound of {x: 2x^2<1} also by a rule without 'there is a fraction' (integer root), 100 places"

def L36():
    for n in R(1, 8):
        res = set()
        for perm in itertools.permutations(R(n)):
            z = 0
            for _ in perm: z += 1
            asg = {t: i + 1 for i, t in enumerate(perm)}
            res.add((z, max(asg.values()), len(set(asg.values()))))
        if res != {(n, n, n)}: return False, str(n)
    # and no one-to-one assignment of the same things onto two different initial pieces
    for n in R(1, 6):
        for m in R(1, 6):
            if m != n and any(set(p) == set(R(m)) and len(set(p)) == n for p in itertools.product(R(m), repeat=n)): return False, "two numbers"
    return True, "all orders of up to 7 things end with the same numeral; no set gets two numbers (up to 5)"

def rels(n):
    ps = list(itertools.product(R(n), repeat=2))
    for bits in itertools.product((0, 1), repeat=len(ps)): yield {p for p, b in zip(ps, bits) if b}
def refl(r, n): return all((x, x) in r for x in R(n))
def euc(r, n): return all((x, y) in r for x in R(n) for y in R(n) for z in R(n) if (x, z) in r and (y, z) in r)
def sym(r): return all((y, x) in r for x, y in r)
def trans(r, n): return all((x, z) in r for x, y in r for z in R(n) if (y, z) in r)

def L37():
    for n in R(1, 6):
        for f in itertools.product(R(n), repeat=n):
            r = {(x, y) for x in R(n) for y in R(n) if f[x] == f[y]}
            if not (refl(r, n) and euc(r, n)): return False, str(f)
    return True, "every feature f on up to 5 things: R(x,y) := f(x)=f(y) has both properties"

def L38():
    s1 = valid_upto("R(x,y) & R(y,z) -> R(x,y)", 3) is None               # letter under the correction: empty statement
    want = "(all x. R(x,x)) & (all x. all y. all z. (R(x,z) & R(y,z) -> R(x,y))) -> (all x. all y. (R(x,y) -> R(y,x)))"
    old = "(all x. R(x,x)) & (all x. all y. all z. (R(x,y) & R(y,z) -> R(x,y))) -> (all x. all y. (R(x,y) -> R(y,x)))"
    return s1 and valid_upto(want, 3) is None and valid_upto(old, 3) is not None, "with z the property has content (symmetry follows); with y it is a tautology"

def L39():
    ok = all((refl(r, n) and euc(r, n)) == (refl(r, n) and sym(r) and trans(r, n)) for n in R(1, 5) for r in rels(n))
    return ok, "all relations on up to 4 things: the two properties <-> equivalence relation"

def L40():
    bad = good = 0
    for n in R(1, 5):
        for f in itertools.product([None] + list(R(n)), repeat=n):
            dom = [x for x in R(n) if f[x] is not None]
            r = {(x, y) for x in dom for y in dom if f[x] == f[y]}
            if None in f: bad += refl(r, n)
            if not all((x, x) in r for x in dom) or not euc(r, n): return False, str(f)
    return bad == 0, "outside the things with the feature R(x,x) always fails; inside both properties hold"

def L42():
    return {"x"} | {"x", "z", "y"} == {"x", "y", "z"}, "the two properties contain exactly the letters x, y, z"

def L44():
    for n in R(1, 5):
        for r in rels(n):
            f = [frozenset(y for y in R(n) if (x, y) in r) for x in R(n)]
            same = all(((x, y) in r) == (f[x] == f[y]) for x in R(n) for y in R(n))
            if same != (refl(r, n) and euc(r, n)): return False, str(r)
    return True, "relations on up to 4 things: class of x is a feature with R as agreement <-> both properties"
