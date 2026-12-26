"""Exact helpers: numbers a+b*sqrt2, normal sets as lower classes, literal and up-to-equality sums, one-letter mutations."""
import re, itertools
from fractions import Fraction as F

class S:                      # a + b*sqrt(2), a and b rational
    def __init__(s, a, b=0): s.a, s.b = F(a), F(b)
    def _c(x): return x if isinstance(x, S) else S(x)
    def __add__(s, o): o = S._c(o); return S(s.a + o.a, s.b + o.b)
    __radd__ = __add__
    def __neg__(s): return S(-s.a, -s.b)
    def __sub__(s, o): return s + (-S._c(o))
    def __rsub__(s, o): return S._c(o) - s
    def __mul__(s, o): o = S._c(o); return S(s.a*o.a + 2*s.b*o.b, s.a*o.b + s.b*o.a)
    __rmul__ = __mul__
    def inv(s): d = s.a**2 - 2*s.b**2; return S(s.a/d, -s.b/d)
    def __truediv__(s, o): return s * S._c(o).inv()
    def __rtruediv__(s, o): return S._c(o) * s.inv()
    def sign(s):
        a, b = s.a, s.b
        if a >= 0 and b >= 0: return int(a > 0 or b > 0)
        if a <= 0 and b <= 0: return -1
        d = a*a - 2*b*b
        return (1 if d > 0 else -1) if a > 0 else (1 if d < 0 else -1)
    def __lt__(s, o): return (s - o).sign() < 0
    def __gt__(s, o): return (s - o).sign() > 0
    def __le__(s, o): return (s - o).sign() <= 0
    def __ge__(s, o): return (s - o).sign() >= 0
    def __eq__(s, o): return (s - o).sign() == 0
    def __hash__(s): return hash((s.a, s.b))
    def __repr__(s): return f"{s.a}+{s.b}r2" if s.b else str(s.a)

R2 = S(0, 1)
MAGS = [S(F(3, 5)), S(1), S(F(7, 3)), S(3), R2, R2/2, R2 - 1, S(2) - R2, S(F(1, 4), F(1, 3))]   # sample of magnitudes
PAIRS = [(p, m) for p in range(1, 9) for m in range(1, 9)]

def inset(r, pr): return S(pr[0]) < r * pr[1]                    # (p,m) belongs to the measure r: p/m < r

def between(lo, hi, top=3000):                                   # a pair (p,m), p>=1, with lo < p/m < hi
    for m in range(1, top):
        x = lo * m if lo.sign() > 0 else S(0)
        p = int(float(x.a) + float(x.b) * 2**.5) - 1
        for k in range(max(1, p), p + 4):
            if S(k) > lo*m and S(k) < hi*m: return k, m
    return None

def smin(a, b): return a if a < b else b
def rat(pr): return F(pr[0], pr[1])

def literal(op, r, s, target):                                   # is target literally (pn+qm, mn) or (pq, mn) with (p,m)<r, (q,n)<s ?
    a, b = target
    for m in range(1, b + 1):
        if b % m: continue
        n = b // m
        for p in range(1, 8*m + 1):
            if not inset(r, (p, m)): break
            for q in range(1, 8*n + 1):
                if not inset(s, (q, n)): break
                if (p*n + q*m if op == '+' else p*q) == a: return True
    return False

def witness(op, r, s, target):                                   # pairs (p,m) in M, (q,n) in N whose combination EQUALS target (as p.12 defines equal pairs)
    c = S(rat(target))
    if op == '+': w = between(c - s, smin(r, c))
    else:         w = between(c / s, r)
    if w is None: return False
    x = c - S(rat(w)) if op == '+' else c / S(rat(w))
    q, n = x.a.numerator, x.a.denominator
    a, b = (w[0]*n + q*w[1] if op == '+' else w[0]*q), w[1]*n
    return x.b == 0 and q > 0 and inset(r, w) and inset(s, (q, n)) and a*target[1] == b*target[0]

def same_up_to_equality(op, r, s, t, pairs=PAIRS):               # combined set of r and s = set of t ?
    small = [z for z in PAIRS if z[0] < 6 and z[1] < 6]
    for x in small:                                              # every combined pair lies in t
        if inset(r, x):
            for y in small:
                if inset(s, y):
                    c = (x[0]*y[1] + y[0]*x[1], x[1]*y[1]) if op == '+' else (x[0]*y[0], x[1]*y[1])
                    if not inset(t, c): return False
    return all(witness(op, r, s, z) if inset(t, z) else True for z in pairs)

def literal_diff(op, r, s, t, top=8):                            # first small pair in which the literal set differs from t
    for b in range(1, top):
        for a in range(1, 4*top):
            if literal(op, r, s, (a, b)) != inset(t, (a, b)): return a, b
    return None

# identities between rational expressions, tested on a full grid
def grid(expr, names, vals=(1, 2, 3, 4, 5)):
    for v in itertools.product(vals, repeat=len(names)):
        d = {k: F(x) for k, x in zip(names, v)}
        if not eval(expr, {"F": F}, d): return False
    return True

def mutants(expr, names, vals=(1, 2, 3, 4)):                     # replace one letter by another letter of the formula: which survive ?
    ok = []; n = 0
    for m in re.finditer(r"\b[a-z]\b", expr):
        for x in names:
            if x != m.group():
                e = expr[:m.start()] + x + expr[m.end():]; n += 1
                if grid(e, names, vals): ok.append(e)
    return n, ok
