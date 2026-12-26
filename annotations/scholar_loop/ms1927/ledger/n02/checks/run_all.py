"""Claims of ms. pages 22-25.  Run from the folder: python -I -B checks/run_all.py"""
import os, sys, re, itertools, math
from fractions import Fraction as F
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import valid_upto, equiv

CHECKS = []
def claim(lid):
    def d(f): CHECKS.append((lid, f)); return f
    return d

# ---------- page 22
ALT = "(all x. ~P(x)) | (ex x. P(x))"

@claim("L01")
def alternative():
    assert valid_upto('(all x. P(x)) | (all x. ~P(x))', 3) is not None      # the checker does refute
    r = valid_upto(ALT, 5)
    return r is None, f"no countermodel up to 5 (one one-place predicate: 2 elements decide it): {ALT}"

def forced(node, f, dom, P, up):
    """Intuitionistic forcing for the two parts of the alternative; up[node] = nodes above, itself included."""
    if f == "empty": return all(x not in P[m] for m in up[node] for x in dom[m])
    if f == "exists": return any(x in P[node] for x in dom[node])

UP = {0: (0, 1), 1: (1,)}
def models(growing, n=3):
    full = range(1, n + 1)
    subs = [frozenset(c) for k in range(0, n + 1) for c in itertools.combinations(full, k)]
    for D0 in subs:
        for D1 in subs:
            if not D0 or not D0 <= D1 or (not growing and D0 != D1): continue
            for P1 in subs:
                if not P1 <= D1: continue
                yield {0: D0, 1: D1}, {0: P1 & D0, 1: P1}      # P decided at once for every number present

@claim("L03")
def evident_with_system():
    bad = [m for m in models(False) if not all(forced(k, "empty", *m, UP) or forced(k, "exists", *m, UP) for k in (0, 1))]
    return not bad, "fixed totality, P decided: the alternative is forced in all two-stage models with up to 3 things"

@claim("L04")
def new_principle():
    bad = [m for m in models(True) if not (forced(0, "empty", *m, UP) or forced(0, "exists", *m, UP))]
    small = min(bad, key=lambda m: len(m[0][1])) if bad else None
    return bool(bad), f"growing totality: not forced, e.g. stage 0 has {sorted(small[0][0])}, stage 1 {sorted(small[0][1])}, P true of {sorted(small[1][1])}"

@claim("L02")
def least_number():
    N = 10
    sets = [frozenset(i + 1 for i in range(N) if b >> i & 1) for b in range(1 << N)]
    least = lambda M: [k for k in M if all(k <= j for j in M)]
    ok = all(len(least(M)) == 1 for M in sets if M) and not least(frozenset())
    # induction on n, "every set containing n has a least number", replayed: 1 in M, or shift M down by one
    def by_induction(M, n):
        if 1 in M: return 1
        return by_induction(frozenset(k - 1 for k in M), n - 1) + 1
    ok2 = all(by_induction(M, n) == least(M)[0] for M in sets for n in M)
    return ok and ok2, "all 1023 non-empty sets of 1..10 (enough for any set containing an n <= 10); induction step replayed for every n in M"

halves = lambda k: [F(1, 2 ** i) for i in range(1, k + 1)]

@claim("L07")
def motion():
    ok = True
    for k in range(1, 60):
        h = halves(k); ok &= len(set(h)) == k and all(x > 0 for x in h) and sum(h) < 1
    return ok, "decomposition by halving: k segments for every k < 60, all positive, pairwise unequal, within the segment"

def zeno(a, b, c):
    """half of the way, then always half of what is left"""
    left = F(1); out = []
    for t in (a, b, c):
        out.append(t == left / 2); left -= t
    return all(out)

@claim("L08")
def zeno_terms():
    return zeno(F(1, 2), F(1, 4), F(1, 8)), "1/2, 1/4, 1/8 are each half of the remaining way"

@claim("L09")
def zeno_time():
    ok = all(1 - sum(halves(k)) == F(1, 2 ** k) for k in range(1, 200))
    return ok, "time for k stages at constant speed = 1 - 1/2^k (k < 200): bounded by, and tending to, the whole time 1"

@claim("L10")
def read_quarter():
    good = [d for d in range(1, 100) if zeno(F(1, 2), F(1, d), (F(1, 2) - F(1, d)) / 2)]
    return good == [4], f"second term 1/d after 1/2: only d = {good}"

@claim("L11")
def read_eighth():
    good = [d for d in range(1, 100) if zeno(F(1, 2), F(1, 4), F(1, d))]
    return good == [8], f"third term 1/d after 1/2, 1/4: only d = {good}"

@claim("L12")
def octaves():
    # semitone numbers; the octave class is the number mod 12
    ok = all(sum(1 for s in range(12 * k) if s % 12 == c) == k for k in range(1, 50) for c in range(12))
    return ok, "12k tones contain each octave class exactly k times (k < 50): unbounded with the series"

# ---------- page 23
@claim("L15")
def length_one():
    tot = [L for L in (F(1, 2), F(1), F(2), F(3)) if all(L - sum(halves(k)) == F(1, 2 ** k) for k in range(1, 100))]
    return tot == [1], f"lengths 1/2, 1/4, ...: the remainder is 1/2^k only for total length {[str(t) for t in tot]}"

@claim("L16")
def read_23():
    good = [(a, b) for a in range(2, 40) for b in range(a + 1, 40) if F(1, a) / (1 - F(a, b)) == 1]
    halv = [(a, b) for a, b in good if b == 2 * a]
    return halv == [(2, 4)], f"geometric series 1/a + 1/b + ... = 1: (a,b) in {good}; by halving only {halv}"

@claim("L17")
def initial_terms():
    ok = all(sum(halves(k)) < 1 for k in range(1, 200))
    k = next(k for k in range(1, 200) if F(1, 2 ** k) < F(1, 10 ** 10))
    return ok, f"no initial part exhausts the length; for 1 metre the {k}th segment is already below 10^-10 m"

@claim("L18")
def frequency():
    ok = all(any(16 * 2 ** k > lim for k in range(100)) for lim in (10 ** 3, 20000, 10 ** 9, 10 ** 20))
    k = sum(1 for k in range(100) if 16 * 2 ** k <= 20000)
    return ok, f"16*2^k Hz passes every tested bound; below 20000 Hz only {k} tones of one octave class"

# ---------- page 24
@claim("L22")
def transposition():
    mel = [F(1), F(9, 8), F(5, 4), F(3, 2), F(2)]
    ok = all([b * f / (a * f) for a, b in zip(mel, mel[1:])] == [b / a for a, b in zip(mel, mel[1:])] and mel[-1] * f / (mel[0] * f) == 2
             for f in (F(p, q) for p in range(1, 12) for q in range(1, 12)))
    return ok, "change of register by a factor leaves all interval ratios, the octave 2:1 included (121 factors)"

# ---------- page 25
@claim("L26")
def geometry_model():
    ok = True
    for p in (2, 3, 5):
        pts = list(itertools.product(range(p), repeat=2))
        lines = {frozenset((x, y) for x, y in pts if (a * x + b * y + c) % p == 0) for a in range(p) for b in range(p) for c in range(p) if (a, b) != (0, 0)}
        for A, B in itertools.combinations(pts, 2): ok &= sum(1 for l in lines if A in l and B in l) == 1
        for l in lines:
            for A in pts:
                if A not in l: ok &= sum(1 for m in lines if A in m and not m & l) == 1
        ok &= all(len(l) >= 2 for l in lines)
    return ok, "points as number pairs, lines as equations over F2, F3, F5: joining line unique, parallel unique (these axioms only)"

@claim("L28")
def unlimited():
    ok = True
    for k in range(1, 60):
        stage = {"1" * i for i in range(1, k + 1)}
        ok &= any(z + "1" not in stage for z in stage)
    s = ["1" * i for i in (1, 2)]
    return ok and s == ["1", "11"], "1, 11 are the first two numerals; no finite stage of the construction is closed under adding a 1 (60 stages)"

@claim("L29")
def genuine_assumption():
    found = [n for n in range(1, 7) for s in itertools.product(range(n), repeat=n) if len(set(s)) == n and any(e not in s for e in range(n))]
    return not found, "no domain of 1 to 6 things has a one-to-one successor and a first thing: the closed series must be assumed"

# reals a + b*sqrt2 with rational a, b, compared exactly; a real as the set of pairs (p,m) with p/m below it
def sgn(a, b):
    """sign of a + b*sqrt2"""
    if a >= 0 and b >= 0: return 0 if a == b == 0 else 1
    if a <= 0 and b <= 0: return -1
    d = a * a - 2 * b * b
    return (1 if d > 0 else -1) if a > 0 else (1 if d < 0 else -1)
class R:
    def __init__(s, a, b=0): s.a = F(a); s.b = F(b)
    def __add__(s, o): return R(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return R(s.a - o.a, s.b - o.b)
    def __mul__(s, o): return R(s.a * o.a + 2 * s.b * o.b, s.a * o.b + s.b * o.a)
    def inv(s): d = s.a ** 2 - 2 * s.b ** 2; return R(s.a / d, -s.b / d)
    def pos(s): return sgn(s.a, s.b) > 0
    def has(s, r): return r > 0 and sgn(s.a - r, s.b) > 0          # (p,m) belongs to the set, r = p/m
    def fl(s): return float(s.a) + float(s.b) * 2 ** .5
VAL = [R(F(1, 2)), R(F(2, 3)), R(1), R(F(5, 4)), R(2), R(0, 1), R(0, F(1, 2)), R(1, 1), R(2, -1)]
PAIRS = [(p, m) for p in range(1, 26) for m in range(1, 10)]
GRID = sorted({F(p, m) for p, m in PAIRS})

def normal(S, pairs=PAIRS, bigger=None):
    """the four properties, on the pairs given; bigger(r) must name a greater member (property 3)"""
    mem = [r for r in pairs if S(r)]
    p1 = bool(mem); p2 = len(mem) < len(pairs)
    p3 = all(bigger(r) is not None and bigger(r) > r and S(bigger(r)) for r in mem) if bigger else True
    p4 = all(S(x) for r in mem for x in pairs if x < r)
    return (p1, p2, p3, p4)
def above(v):
    def g(r):
        for k in range(1, 60):
            if v.has(r + F(1, 2 ** k)): return r + F(1, 2 ** k)
    return g

@claim("L31")
def representation():
    ok = all(normal(v.has, GRID + [F(100)], above(v)) == (True,) * 4 for v in VAL)
    def sep(u, v): return any(u.has(r) != v.has(r) for r in (F(p, q) for q in range(1, 20) for p in range(1, 80)))
    ok2 = all(sep(u, v) for u, v in itertools.combinations(VAL, 2))
    return ok and ok2, "9 reals (5 rational, 4 irrational, sqrt2 among them): the four properties hold, different reals give different sets"

# the definitions of page 13 taken literally, as sets of pairs of numbers
def literal_sum(M, N, c, d):
    return any(M(p, m) and N(q, d // m) for m in range(1, d + 1) if d % m == 0 for p in range(1, c + 1)
               for q in range(1, c + 1) if p * (d // m) + q * m == c)
def literal_prod(M, N, c, d):
    return any(M(c // q, m) and N(q, d // m) for m in range(1, d + 1) if d % m == 0 for q in range(1, c + 1) if c % q == 0)
one = lambda p, m: p < m
def literal_ok():
    miss = {}
    for name, op, lim in (("sum", literal_sum, 2), ("product", literal_prod, 1)):
        miss[name] = [(c, d) for d in range(1, 8) for c in range(1, lim * d) if not op(one, one, c, d)]
    return miss

@claim("L32a")
def literal():
    miss = literal_ok(); assert literal_sum(one, one, 4, 4) and literal_prod(one, one, 9, 16)
    return not (miss["sum"] or miss["product"]), (f"FIRST VERSION, pairs sign for sign: E+E lacks {miss['sum'][:3]}, E*E lacks {miss['product'][:3]}, "
            "though (4,4) belongs to E+E and (9,16) to E*E: property 4 fails, E*E is not E")

def between(lo, hi):
    return F((lo + hi) / 2).limit_denominator(10 ** 7)
def in_sum(M, N, r):
    x = between(max(0., float(r) - N.fl()), min(float(r), M.fl()))
    return any(M.has(t) and N.has(r - t) for t in [x] + [r * F(i, 24) for i in range(1, 24)])
def in_prod(M, N, r):
    x = between(float(r) / N.fl(), M.fl())
    return any(t > 0 and M.has(t) and N.has(r / t) for t in [x] + [r * F(i, 12) for i in range(1, 40)])

@claim("L32")
def operations():
    n = 0
    for M in VAL:
        for N in VAL:
            S = M + N; P = M * N
            for r in GRID:
                n += 1
                if in_sum(M, N, r) != S.has(r) or in_prod(M, N, r) != P.has(r): return False, f"fails at {r}"
    return True, f"with equal pairs (p*n = q*m) identified: sum and product of the definition are the sets of the sum and product, {n} tests"

@claim("L33")
def axioms():
    E = R(1); ok = True; z = lambda x: x.a == 0 and x.b == 0
    for M in VAL:
        ok &= z(M * E - M) and M.inv().pos() and z(M * M.inv() - E)                          # 4, 5
        k = next(k for k in range(1, 100) if (R(k) - M).pos()); ok &= z(M + (R(k) - M) - R(k))  # 6
        for N in VAL:
            ok &= z(M + N - (N + M)) and z(M * N - N * M) and not z(M + N - M)                # 1, 2
            if not z(M - N): ok &= (N - M).pos() != (M - N).pos()                           # 3
            for L in VAL:
                ok &= z((M + N) + L - (M + (N + L))) and z((M * N) * L - M * (N * L)) and z(M * (N + L) - (M * N + M * L))
    return ok, "axioms 1)-6) for 9 reals by exact calculation, through L32; 7) holds by the definition (the set is the number)"

@claim("L34")
def order():
    G2 = [F(p, q) for q in range(1, 20) for p in range(1, 80)]; ok = True
    for M in VAL:
        for N in VAL:
            sub = all(N.has(r) for r in G2 if M.has(r)); proper = sub and any(N.has(r) and not M.has(r) for r in G2)
            ok &= proper == (N - M).pos()                                                  # M + X = N solvable
    return ok, "M a proper subset of N exactly when M + X = N has a solution (81 pairs): order given directly agrees with axiom 3)"

@claim("L35")
def four():
    one_ = lambda r: r < 1; half = lambda r: r + (1 - r) / 2
    G = GRID; ex = {
        1: normal(lambda r: False, G, half), 2: normal(lambda r: True, G, lambda r: r + 1),
        3: normal(lambda r: r <= 1, G, lambda r: half(r) if r < 1 else None), 4: normal(lambda r: F(1, 2) < r < 1, G, half)}
    ok = all(v == tuple(i != k for i in (1, 2, 3, 4)) for k, v in ex.items()) and all(normal(one_, G, half))
    return ok, "the four properties of p. 12 are independent: for each k a set violating the k-th alone; so the count is 4 and none is idle"

def rows(page):
    t = open(os.path.join(ROOT, "whole.md"), encoding="utf8").read()
    return t.split(f"\n## Page {page}\n", 1)[1].split("\n## Page ", 1)[0]

@claim("L36")
def page30():
    hits = [(p, int(m.group(1))) for p in range(26, 40) for m in [re.match(r"\s*(\d+)\.?", rows(p))] if m and int(m.group(1)) in (28, 29, 30, 31)]
    ref = [q for p, q in hits if p == 32]
    return ref == [30], f"image page 32 carries the number {ref}; the insert 'zu S. 25' is placed by the folder on image page 32"

# dual fractions 0,d1d2d3...: eventually periodic digit rows (pre, per)
def val(pre, per):
    k = len(pre); l = len(per); n = lambda w: int("".join(map(str, w)) or "0", 2)
    return (n(pre) + F(n(per), 2 ** l - 1)) / 2 ** k
def digits(x, n):
    """non-terminating digits of x, 0 < x <= 1: digit 1 when MORE than the half is left"""
    out = []
    for _ in range(n):
        x *= 2; d = 1 if x > 1 else 0; out.append(d); x -= d
    return out
def rowsets():
    for a in range(0, 5):
        for b in range(1, 5):
            for pre in itertools.product((0, 1), repeat=a):
                for per in itertools.product((0, 1), repeat=b): yield pre, per
unroll = lambda pre, per, n: tuple((list(pre) + list(per) * n)[:n])

@claim("L38")
def zero_before():
    xs = {F(p, q) for q in range(1, 65) for p in range(1, q + 1)}
    ok = True
    for x in xs:
        d = digits(x, 30); s = sum(F(b, 2 ** (i + 1)) for i, b in enumerate(d)); ok &= 0 < x - s <= F(1, 2 ** 30)
    return ok, f"{len(xs)} rationals 0 < x <= 1 are 0,d1d2... without period 0; 1 = 0,{''.join(map(str, digits(F(1), 6)))}..."

@claim("L39")
def one_to_one():
    seen = {}; ok = True
    for pre, per in rowsets():
        if not any(per): continue
        u = unroll(pre, per, 24); x = val(pre, per)
        ok &= 0 < x <= 1 and seen.setdefault(x, u) == u and tuple(digits(x, 24)) == u
    ok &= len(set(seen.values())) == len(seen) and F(1) in seen
    return ok, f"{len(seen)} periodic infinite sets: different sets, different reals, and the digits give the set back; the full set gives 1"

@claim("L40")
def period_zero():
    ok = True
    for pre, per in rowsets():
        fin = sum(unroll(pre, per, 200)[100:]) == 0
        ok &= fin == (not any(per))
    twice = val((1,), (0,)) == val((0,), (1,))
    return ok and twice, "digit row has period 0 exactly when the set is finite (all rows tried); without the exclusion 0,1000.. = 0,0111.. would be counted twice"

@claim("L41")
def le_one():
    full = val((), (1,))
    return full == 1, "the set of all numbers gives exactly 1: 'at most 1' is needed, 'below 1' would leave this set without a number"

@claim("L30")
def as_axioms():
    N = ["1" * i for i in range(1, 61)]; s = lambda z: z + "1"
    ok = len({s(z) for z in N}) == len(N) and [z for z in N if z not in {s(y) for y in N}] == ["1"]
    return ok, "numerals up to 60 strokes: one successor each, only 1 is none, different ones have different successors; the domain itself (and so induction for it) is what the assumption adds"

@claim("L37")
def read_four():
    t = rows(12); t = t[:t.index("normalmenge")]
    pos = [t.find(x) for x in ("enth\u00e4lt 1.", "2. nicht", "3. kein", "4.\n" if "4.\n" in t else "4. mit")]
    return all(p >= 0 for p in pos) and pos == sorted(pos) and "5." not in t[pos[0]:], "page 12 numbers the properties 1. to 4. and no further; with L35 any other figure is wrong"

@claim("L42")
def read_smaller_greater():
    ok, _ = order()
    return ok, "with the two words: the order given directly on the sets is the one of axiom 3) (L34); without them the order is still definable by M + X = N, so no axiom fails"

if __name__ == "__main__":
    for lid, f in CHECKS:
        try: ok, what = f()
        except Exception as e: ok, what = False, f"ERROR {type(e).__name__}: {e}"
        print(f"{lid}\t{'PASS' if ok else 'FAIL'}\t{what}")
