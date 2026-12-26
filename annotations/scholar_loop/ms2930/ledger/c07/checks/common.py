"""Shared tools: page formulas read straight from text.md, a proof-term checker for detachment + substitution, an exact
maximiser for piecewise linear values in [0,1].  A derivation is a term built from axioms by detachment; the program computes
its most general conclusion (condensed detachment) and the page's formula must be an instance.  Group I is K, W, C, B."""
import sys, os, re, itertools
from fractions import Fraction as Q
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import logic
from logic import parse, show, from_tex, taut, counter, instance_of, subst, matrix_taut

def tok(page, place):
    """the raw token r07.3 of page 26..29 as text.md has it"""
    r, n = place[1:].split(".")
    for l in open(f"{ROOT}/page0{page}/text.md", encoding="utf-8"):
        if l.startswith(f"r{r} |"):
            for m in re.finditer(r"(?:^| )(\d+):((?:(?! \d+:).)*)", l.split("|", 2)[2].rstrip("\n")):
                if m.group(1) == n:
                    return m.group(2).strip()
    raise KeyError(place)

def _walk(f, a, b):
    return tuple(_walk(x, a, b) if isinstance(x, tuple) else (b if i == 0 and x == a else x) for i, x in enumerate(f))

def tex(s):
    """typed formula -> tree; the underline (rule of inference) is taken off; the sign \\circ becomes the connective 'circ'"""
    s = s.strip().rstrip(".,").strip()
    m = re.fullmatch(r"\$\\underline\{(.*)\}\$", s)
    if m: s = f"${m.group(1)}$"
    circ = "\\circ" in s
    t = from_tex(s.replace("\\circ", "\\&"))
    if t is None: return None
    f = parse(t)
    return _walk(f, "and", "circ") if circ else f

def F(page, place): return tex(tok(page, place))
def P(s): return parse(s)
def sh(f): return logic.show(_walk(f, "circ", "and")).replace("&", "o") if "circ" in repr(f) else show(f)

AX = {k: P(v) for k, v in {
 "I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)", "I3": "(A -> (B -> C)) -> (B -> (A -> C))",
 "I4": "(B -> C) -> ((A -> B) -> (A -> C))",
 "II1": "A & B -> A", "II2": "A & B -> B", "II3": "(A -> B) -> ((A -> C) -> (A -> B & C))",
 "III1": "A -> A | B", "III2": "B -> A | B", "III3": "(B -> A) -> ((C -> A) -> (B | C -> A))",
 "IV1": "(A <-> B) -> (A -> B)", "IV2": "(A <-> B) -> (B -> A)", "IV3": "(A -> B) -> ((B -> A) -> (A <-> B))",
 "V1": "(A -> B) -> (~B -> ~A)", "V2": "(A -> ~A) -> ~A", "V2'": "A -> ~~A", "V3": "~~A -> A",
 "N": "(~A -> ~B) -> (B -> A)", "P&": "A -> (B -> A & B)", "Pv": "A -> (B -> A | B)"}.items()}
AX["o1"], AX["o2"], AX["o3"] = F(28, "r14.1"), F(28, "r15.1"), F(28, "r16.1")

# ---- terms: "I1", ("h", formula) a hypothesis (its letters are fixed), ("@", f, x) detachment; V(x) and lam compile away
def ap(f, *xs):
    for x in xs: f = ("@", f, x)
    return f
def V(x): return ("v", x)
def H(f): return ("h", f)
def occurs(x, t): return t == ("v", x) or (isinstance(t, tuple) and t[0] == "@" and (occurs(x, t[1]) or occurs(x, t[2])))
ID = ("@", "I2", "I1")
def lam(xs, t):
    for x in reversed(xs.split()): t = _lam(x, t)
    return t
def _lam(x, t):
    if t == ("v", x): return ID
    if not occurs(x, t): return ap("I1", t)
    _, m, n = t
    if n == ("v", x) and not occurs(x, m): return m
    if not occurs(x, m): return ap("I4", m, _lam(x, n))
    if not occurs(x, n): return ap("I3", _lam(x, m), n)
    return ap("I2", ap("I3", ap("I4", "I4", _lam(x, m)), _lam(x, n)))

def derive(term):
    """(most general conclusion, set of axioms used)"""
    cnt = itertools.count(); s = {}; used = set()
    def fresh(f, m):
        if f[0] == "var": return m.setdefault(f[1], ("var", f"?{next(cnt)}"))
        return (f[0],) + tuple(fresh(x, m) for x in f[1:])
    def fix(f): return ("var", "!" + f[1]) if f[0] == "var" else (f[0],) + tuple(fix(x) for x in f[1:])
    def w(f):
        while f[0] == "var" and f[1] in s: f = s[f[1]]
        return f
    def full(f):
        f = w(f); return f if f[0] == "var" else (f[0],) + tuple(full(x) for x in f[1:])
    def occ(v, f):
        f = w(f); return f[1] == v if f[0] == "var" else any(occ(v, x) for x in f[1:])
    def uni(a, b):
        a, b = w(a), w(b)
        if a == b: return
        if a[0] == "var" and a[1][0] == "?":
            if occ(a[1], b): raise ValueError("no unifier")
            s[a[1]] = b; return
        if b[0] == "var" and b[1][0] == "?": return uni(b, a)
        if a[0] != b[0] or a[0] == "var": raise ValueError("no unifier")
        for x, y in zip(a[1:], b[1:]): uni(x, y)
    def go(t):
        if isinstance(t, str): used.add(t); return fresh(AX[t], {})
        if t[0] == "h": return fix(t[1])
        r = ("var", f"?{next(cnt)}"); f = go(t[1]); a = go(t[2]); uni(f, ("imp", a, r)); return r
    r = full(go(term)); return r, used

def proves(term, target, allowed=None):
    """does the derivation end in target (as an instance)?  -> (bool, message)"""
    try: r, used = derive(term)
    except ValueError as e: return False, f"detachment impossible ({e})"
    fix = lambda f: ("var", "!" + f[1]) if f[0] == "var" else (f[0],) + tuple(fix(x) for x in f[1:])
    b = {}
    def m(p, f):
        if p[0] == "var" and p[1][0] == "?": return b.setdefault(p[1], f) == f
        return p[0] == f[0] and (p[1] == f[1] if p[0] == "var" else all(m(x, y) for x, y in zip(p[1:], f[1:])))
    ok = m(r, fix(target)) and (allowed is None or used <= set(allowed.split()))
    return ok, "derivation computed, uses " + (" ".join(sorted(used)) or "only the premises")

def chain(p, q):
    """A->B, B->C (as they stand) give A->C"""
    return ("imp", p[1], q[2]) if p and q and p[0] == q[0] == "imp" and p[2] == q[1] else None
def inst(f, schema): 
    b = {}
    def go(p, g):
        if p[0] == "var": return b.setdefault(p[1], g) == g
        return p[0] == g[0] and all(go(x, y) for x, y in zip(p[1:], g[1:]))
    return {k: sh(v) for k, v in b.items()} if f and go(schema, f) else None

# ---- exact values in [0,1]: expressions ("num",q) ("var",x) ("sub",a,b) ("max",a,b) ("min",a,b); linear pieces + vertices
ZERO = ("num", Q(0))
def val(f, imp=lambda a, b: ("max", ("sub", b, a), ZERO)):
    """expression for the value of a formula under the tables of page 29 (imp may be replaced)"""
    k = f[0]
    if k == "var": return f
    a, b = val(f[1], imp), val(f[2], imp)
    if k == "imp": return imp(a, b)
    if k == "and": return ("max", a, b)
    if k == "or": return ("min", a, b)
    if k == "iff": return ("max", ("sub", a, b), ("sub", b, a))
    raise ValueError(k)
VARS = "ABC"
def at(e, v):
    k = e[0]
    if k == "num": return e[1]
    if k == "var": return v[e[1]]
    a, b = at(e[1], v), at(e[2], v)
    return a - b if k == "sub" else max(a, b) if k == "max" else min(a, b)
def pieces(e):
    """[(linear form (cA,cB,cC,c0), conditions 'form >= 0')]"""
    k = e[0]
    if k == "num": return [((0, 0, 0, e[1]), ())]
    if k == "var": return [(tuple(int(x == e[1]) for x in VARS) + (0,), ())]
    out = []
    for a, ca in pieces(e[1]):
        for b, cb in pieces(e[2]):
            d = tuple(x - y for x, y in zip(a, b)); n = tuple(-x for x in d); c = tuple(dict.fromkeys(ca + cb))
            if k == "sub": out.append((d, c)); continue
            hi, lo = (a, b) if k == "max" else (b, a)
            if not any(d[:3]): out.append((hi if d[3] >= 0 else lo, c)); continue
            out += [(hi, c + (d,)), (lo, c + (n,))]
    return list(dict.fromkeys(out))
CUBE = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (-1, 0, 0, 1), (0, -1, 0, 1), (0, 0, -1, 1))
def det(r): 
    (a, b, c), (d, e, f), (g, h, i) = r
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
def vertices(cons):
    cs = list(dict.fromkeys(CUBE + tuple(cons))); out = set()
    for t in itertools.combinations(cs, 3):
        D = det([x[:3] for x in t])
        if D == 0: continue
        p = []
        for j in range(3): p.append(Q(det([tuple(-x[3] if i == j else x[i] for i in range(3)) for x in t]), 1) / D)
        if all(c[0] * p[0] + c[1] * p[1] + c[2] * p[2] + c[3] >= 0 for c in cs): out.add(tuple(p))
    return out
def maximum(e, cons=()):
    """exact maximum of e over the cube [0,1]^3 under linear conditions, and where (a proof: a linear form is greatest at a corner)"""
    best = None
    for l, c in pieces(e):
        for p in vertices(tuple(cons) + c):
            x = sum(l[i] * p[i] for i in range(3)) + l[3]
            if best is None or x > best[0]: best = (x, dict(zip(VARS, map(str, p))))
    return best
