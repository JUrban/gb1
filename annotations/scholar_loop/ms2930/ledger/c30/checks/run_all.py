"""python -I -B checks/run_all.py : one line a claim.  Formulas come from text.md / whole.md as they stand (checks/page.py)."""
import itertools, os, sys
from math import factorial
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import page as P
from page import comp, parse, rels, rows, subsets, wf, free
R3, R4, R5 = rows(123), rows(124), rows(125)
C = []
def claim(n): return lambda f: C.append((n, f)) or f
def rel(r): return lambda x, y: (x, y) in r
def whole(page, *starts):
    t = open(f"{P.ROOT}/whole.md", encoding="utf8").read().split(f"## Page {page}\n")[1].split("\n## Page")[0]
    return [next(l for l in t.split("\n") if s in l).split("$")[1] for s in starts]
def sub(s, m): return "".join(m.get(c, c) for c in s)
def cat(R, *rs): return " ".join(R[r][0] for r in rs)

ORDc = R4["r01"][0].split("=", 1)[1]
W = R4["r17"][0]
CONN = R4["r05"][0].replace(r"\&", "", 1)
TOTAL = "(x)(Ey) Y(x,y)"; NOVAL = r"(Ey)(x) \overline{Y(x,y)}"
CUT = [r"Ord_{x,y} A(x,y)", CONN, "(Ex) B(x)", "(Ex) C(x)", r"(x)(B(x) \sim \overline{C(x)})",
       r"(x)(y)(B(x) \& C(y) \to A(x,y))", r"(x)(y)(C(x) \& A(x,y) \to C(y))"]
D2 = cat(R4, "r12", "r13")
WEAK = f"(EY)({W} \\& {TOTAL} \\& {NOVAL})"

def between(s):
    """A relation between the predicates A and B: free signs exactly A, B; its truth depends on each of them."""
    e = wf(s)
    if e: return False, "not a formula: " + e
    f = parse(s)
    if free(f) != {"A", "B"}: return False, f"free signs {sorted(free(f))}"
    g = comp(f, "A", "B"); D = range(2); ks = [P.arity(f, "A"), P.arity(f, "B")]
    A, B = [list(subsets(D, k)) for k in ks]
    dA = any(len({g(D, a, b) for a in A}) == 2 for b in B); dB = any(len({g(D, a, b) for b in B}) == 2 for a in A)
    return dA and dB, "a formula in A and B only, depending on both (domain of 2)"

def blow(r): return frozenset(((a, i), (b, j)) for a, b in r for i in (0, 1) for j in (0, 1))
def invariant(s, n=2):
    """Is s unchanged when every thing is doubled?  Every formula without = is."""
    g = comp(s, "Y")
    for k in range(1, n + 1):
        D2_ = [(a, i) for a in range(k) for i in (0, 1)]
        for r in rels(k):
            if g(range(k), r) != g(D2_, blow(r)): return False
    return True

@claim("L01")
def _():
    g = comp(R3["r05"][0], "a", "b")
    return all(g(range(n), a, b) == (a == b) for n in range(1, 6) for a in range(n) for b in range(n)), "same as a=b in domains 1..5, X over all predicates"
@claim("L02")
def _(): return between(R3["r09"][0])
@claim("L03")
def _(): return between(R3["r10"][0])
@claim("L04")
def _(): return between(R3["r11"][0])
def onY(s): return s.replace("A(", "Y(")
@claim("L06")
def _():
    t = [invariant(onY(R3[r][0])) for r in ("r14", "r15")] + [invariant("Umkeind_{x,y} Y(x,y)")]
    return t == [True, False, False], "doubling the things keeps Trans, changes Eind and Umkeind: these two need ="
@claim("L07")
def _():
    f = parse(R3["r16"][0]); assert f[0] == "~"; g = comp(f[2], "A")
    one = lambda r: all((a == c) == (b == d) for a, b in r for c, d in r)
    ok = all(g(range(n), r) == one(r) for n in range(1, 5) for r in rels(n))
    return ok and f[1][1] == "Umkeind", "right side = one-to-one for all relations, domains 1..4"
@claim("L08")
def _():
    e = wf(R3["r17"][0] + R3["r18"][0]); return e is None, f"not a formula: {e}"
FR = R3["r17"][0] + r"\sim \mathfrak{F}_{(x,y)}A(x,y)"
def fproof():
    f = parse(FR); q = parse(whole(121, "(EY)[(x)(Ey) Y(x,y)")[0])[2]
    g, h, k = comp(f[1], "A"), comp(f[2], "A"), comp(q, "Y")
    ok = all(g(range(n), r) == h(range(n), r) == k(range(n), r) == all(sum(a == x for a, _ in r) == 1 for x in range(n)) for n in range(1, 5) for r in rels(n))
    ok = ok and free(parse(r"F(x,y)")) - free(f[1]) == {"F", "x", "y"}      # reading F(x,y) alone: x, y free on one side only
    return ok, "a definition; left side = body of p.121 r09 = 'exactly one y for each x', domains 1..4"
B11 = r"(x)(y)(B(x,y) \sim A(x))"; B10 = r"(x)(y)(A(x,y) \sim B(y,x))"
def r10():
    ok, t = between(B10); g, h = comp(B10, "A", "B"), comp(R3["r10"][0], "A", "B")
    d = any(g(range(2), a, b) != h(range(2), a, b) for a in rels(2) for b in rels(2))
    return ok and d, "converse relation; standing reading also passes, says something else"
def r11():
    ok, t = between(B11); triv = between(r"(x)(y)(A(x,y) \sim A(x,y))")[0]
    same = parse(r"(x)(y)(B(x,y) \sim A(x,y))")[2][2]; r = parse(R3["r10"][0])[2][2]
    return ok and not triv and (same[1], same[2]) == (r[2], r[1]), t + "; A(x,y)~A(x,y) fails, B(x,y)~A(x,y) only repeats r10"
for n, f in (("L10", r10), ("L11", r11), ("L12", fproof), ("L13", r10), ("L14", r11), ("L15", fproof)): claim(n)(f)

@claim("L16")
def _():
    g = comp(ORDc, "A"); c = []
    for n in range(1, 5):
        k = 0
        for r in rels(n):
            v = g(range(n), r); k += v
            if v != (all((b, a) not in r for a, b in r) and P.Trans(range(n), rel(r))): return False, str(r)
        c.append(k)
    return c == [1, 3, 19, 219], f"= asymmetric and transitive; number of such relations {c}"
@claim("L17")
def _(): return wf(ORDc + r"\&") is None, "with the lone & at the end: " + str(wf(ORDc + r"\&"))
ORDS = {n: [r for r in rels(n) if P.Ord(range(n), rel(r))] for n in range(1, 5)}
@claim("L18")
def _():
    g = comp(CONN, "A"); c = [sum(g(range(n), r) for r in ORDS[n]) for n in ORDS]
    return c == [factorial(n) for n in ORDS], f"with r05 {c} of {[len(v) for v in ORDS.values()]} orders remain (n! linear ones): r05 not implied by Ord"
def cuts(parts, D, As):
    gs = [comp(p, *sorted(free(parse(p)))) for p in parts]; ns = [sorted(free(parse(p))) for p in parts]
    for a in As:
        if not all(g(D, a) for g, m in zip(gs, ns) if m == ["A"]): continue
        for b in subsets(D, 1):
            for c in subsets(D, 1):
                e = {"A": a, "B": b, "C": c}
                if all(g(D, *[e[x] for x in m]) for g, m in zip(gs, ns) if m != ["A"]): yield a, b, c
@claim("L19")
def _():
    s = cat(R4, "r06", "r07", "r08"); i = s.index(r"A(x,y)") + 6
    full = parse(s[:i].replace(r"\sim", "", 1) + R4["r05"][0] + s[i:]); parts = parse(r" \& ".join(CUT))
    c = [len(list(cuts(CUT, range(n), ORDS[n]))) for n in ORDS]
    return full == parts and c == [factorial(n) * (n - 1) for n in ORDS], f"brackets close; cuts in domains 1..4: {c} = n!(n-1)"
@claim("L20")
def _():
    ok = all(set(cuts(CUT[:6], range(n), ORDS[n])) == set(cuts(CUT, range(n), ORDS[n])) for n in ORDS)
    return ok, "last member dropped: the same cuts, domains 1..4 (proof in proofs.md)"
@claim("L21")
def _():
    def same(*drop):
        p = [m for i, m in enumerate(CUT, 1) if i not in drop]
        return all(len(list(cuts(p, range(n), rels(n)))) == factorial(n) * (n - 1) for n in (1, 2, 3))
    t = [same(i) for i in range(1, 8)] + [same(6, 7)]
    return t == [False] * 5 + [True, True, False], "over all relations, domains 1..3: members 1-5 needed; 6 or 7 may be dropped, not both"
@claim("L22")
def _():
    a, b = whole(122, "(U(x) \\& V(y)", "(x = y"); f = parse(sub(a, {"U": "B", "V": "C", "Y": "A"}).replace(r"\&", "", 1))
    return f == parse(CUT[5] + r"\&" + CUT[6]) and parse(sub(b, {"Y": "A"}).replace(r"\&", "", 1)) == parse(CONN), "same three members sign for sign as p.122 with Y,U,V for A,B,C"
def nomodel(s, n): return [k for k in range(1, n + 1) if comp(s)(range(k))]
@claim("L23")
def _(): m = nomodel(R4["r10"][0], 4); return not m, f"no model in domains 1..4 {m or ''}"
@claim("L25")
def _():
    f = parse(D2)[2]; g, h = comp(f[1], "Y"), comp(f[2], "Y")
    for n in range(1, 5):
        for r in rels(n):
            fun = all(sum(a == x for a, _ in r) == 1 for x in range(n)); im = {b for _, b in r}
            if g(range(n), r) != (fun and len(im) == n) or h(range(n), r) != (len(im) < n): return False, str(r)
    return True, "first two members = one-one mapping of the domain, third = image is a proper part, domains 1..4"
@claim("L26")
def _(): m = nomodel(D2, 4); return not m, f"no model in domains 1..4 {m or ''}"
@claim("L28")
def _():
    t = [invariant("Umkeind Y(x,y)"), invariant(W), invariant(TOTAL), invariant(NOVAL)]
    return t == [False, True, True, True], "Umkeind changes when things are doubled, so no formula without = says it; r17 has no = and does not"
def umk_w(w=W, n=4):
    g = comp(w, "Y"); return all(g(range(k), r) for k in range(1, n + 1) for r in rels(k) if P.Umkeind(range(k), rel(r)))
@claim("L29")
def _():
    g = comp(W, "Y"); c = next((k, sorted(r)) for k in (1, 2, 3) for r in rels(k) if g(range(k), r) and not P.Umkeind(range(k), rel(r)))
    return umk_w(), f"Umkeind implies r17 in domains 1..4; converse fails: {c}"
def weak_big(n):
    """r17, total, thing 0 no value: search row by row (row x = successors of x)."""
    def ok(R, x):
        for y in range(x + 1):
            for a, b in ((x, y), (y, x)):
                if R[a] & R[b] and any((R[v] >> a & 1) > (R[v] >> b & 1) for v in range(x + 1)): return False
        return all(not (R[a] & R[b]) or (R[x] >> a & 1) <= (R[x] >> b & 1) for a in range(x) for b in range(x))
    def go(R):
        if len(R) == n: return True
        return any(ok(R + [m], len(R)) and go(R + [m]) for m in range(2, 1 << n, 2))
    return go([])
@claim("L30")
def _():
    m = nomodel(WEAK, 4); b = [n for n in range(1, 7) if weak_big(n)]
    return not m and not b, "no model in domains 1..4 (all relations), 1..6 (search by rows)"
@claim("L31")
def _():
    D = [(k, i) for k in range(5) for i in (0, 1)]; Y = frozenset((a, b) for a in D for b in D if b[0] == a[0] + 1)
    w = comp(W, "Y")(D, Y); u = P.Umkeind(D, rel(Y)); t = all(any((x, y) in Y for y in D) for x in D if x[0] < 4)
    return w and t and not u and not any((x, (0, 0)) in Y for x in D), "Y joins (n,i) to all (n+1,j): r17, total, (0,0) no value, not Umkeind; window of 5 levels, clauses reach 3"
@claim("L32")
def _():
    base = [("Y", 0, 1)]; pairs = [["x", "u"], ["y", "u"], ["v", "x"], ["v", "y"]]; good = []
    mk = lambda p: "(x)(y)(u)(v)(" + r" \& ".join(f"Y({a},{b})" for a, b in p[:3]) + rf" \to Y({p[3][0]},{p[3][1]}))"
    for i in range(4):
        for j in (0, 1):
            for c in "xyuv":
                if c == pairs[i][j]: continue
                q = [list(z) for z in pairs]; q[i][j] = c; s = mk(q)
                if umk_w(s, 3) and not nomodel(f"(EY)({s} \\& {TOTAL} \\& {NOVAL})", 3): good.append(f"{i + 1}{'ab'[j]}={c}")
    ok = parse(mk(pairs)) == parse(W) and umk_w(W, 3) and not nomodel(WEAK, 3)
    return ok, f"as read passes both tests; of 24 one-letter variants {len(good)} pass too {good}"
@claim("L33")
def _():
    g = comp(W, "Y"); T = {"Umkeind": P.Umkeind, "Eind": P.Eind, "Trans": P.Trans, "Ord": P.Ord, "F": P.fF}
    imp = [k for k, f in T.items() if all(g(range(n), r) for n in (1, 2, 3) for r in rels(n) if f(range(n), rel(r)))]
    return imp == ["Umkeind"], f"of his five named properties only {imp} implies r17"
@claim("L34")
def _():
    g = comp(rf"(Ex)(y)\overline{{Y(y,x)}} \& Trans_{{x,y}} Y(x,y) \& {TOTAL}", "Y"); h = comp(f"{W} \\& {TOTAL} \\& {NOVAL}", "Y")
    c = [sum(g(range(n), r) for r in rels(n)) for n in (2, 3, 4)]; d = [sum(h(range(n), r) for r in rels(n)) for n in (2, 3, 4)]
    return c == [2, 33, 804] and d == [0, 0, 0], f"models with transitivity {c}, with r17 {d} (domains 2,3,4)"
def reach(r, a):
    s = {a}
    while True:
        t = s | {y for x, y in r if x in s}
        if t == s: return s
        s = t
def less(r, D): return frozenset((x, y) for x in D for z in D if (x, z) in r for y in reach(r, z))
@claim("L35")
def _():
    k = 0
    for n in range(1, 6):
        for p in itertools.permutations(range(n)):       # e = p[0], one-one, e no value, all in the chain of e
            r = frozenset(zip(p, p[1:])); l = less(r, range(n)); k += 1
            if l != frozenset((p[i], p[j]) for i in range(n) for j in range(i + 1, n)): return False, str(p)
    for n in range(1, 5):
        for r in rels(n):
            if P.Umkeind(range(n), rel(r)):
                for e in range(n):
                    if all(b != e for _, b in r):
                        N = reach(r, e); l = less(r, N)
                        if not P.Ord(N, rel(l)) or not all((x, y) in l for x, y in r if x in N): return False, str(r)
    return True, "on the chain of a non-value the relation 'y in chain of f(x)' is Ord and contains Y; finite pieces up to 5"
@claim("L36")
def _():
    r = frozenset({(0, 1), (1, 2), (2, 3), (4, 4)}); l = less(r, range(5)); N = reach(r, 0)
    m = frozenset((x, y) for x, y in l if x in N) | {(4, y) for y in N}
    return not P.Ord(range(5), rel(l)) and P.Ord(range(5), rel(m)), "a loop outside the chain of e spoils irreflexivity; put below the chain it is repaired"
KD = cat(R5, "r06", "r07").replace(r"\sim", "", 1)
@claim("L37")
def _():
    f = parse(R5["r05"][0] + cat(R5, "r06", "r07")); g = comp(f[2], "a", "b", "A")
    ok = free(f[1]) == free(f[2]) == {"a", "b", "A"}
    ok = ok and all(g(range(n), a, b, r) == (b in reach(r, a)) for n in (1, 2, 3) for r in rels(n) for a in range(n) for b in range(n))
    return ok, "brackets close, free signs a,b,A on both sides; = 'b reached from a in 0 or more steps', all relations, domains 1..3"
@claim("L38")
def _():
    s = whole(117, "Z(a) \\sim")[0].split(r"\sim", 1)[1]
    t = KD.replace("A(u,v)", "Sq(u,v)").replace("X(b)", "X(@)").replace("X(a)", "X(0)").replace("X(@)", "X(a)").replace("u", "x").replace("v", "y")
    return parse(s) == parse(t), "r06-r07 with 0,a,Sq for a,b,A is the formula Z(a) of p.117 sign for sign"
@claim("L39")
def _():
    g = comp(KD, "a", "b", "A"); D = range(2)
    return g(D, 0, 1, frozenset({(0, 1)})) and not g(D, 0, 1, frozenset()), "whether b is in the chain of a depends on the relation, which has to be named"
import re
R9 = re.search(r"r09 \| . \| (.*)", open(P.ROOT + "/page125/text.md", encoding="utf8").read()).group(1)
R9 = re.sub(r"(?<= )\d:|^1:", "", R9).strip("[]?$ ").rstrip("$?]")
@claim("L40")
def _():
    g = comp(R9); return all(g(range(n)) for n in (1, 2, 3, 4)), "true in the domains 1..4"
@claim("L41")
def _():
    f = parse(R9); k = f[2][2][2]; g = comp(k, "x", "Y")
    ok = all(g(range(n), 0, frozenset(itertools.product(range(n), repeat=2))) for n in range(1, 5))
    return ok and f[2][2][1][1] == "Eind", "with Y = all pairs the chain member always holds: without Eind the formula would be true of every domain"
@claim("L43")
def _():
    s = r"(EY)(Ex)(Eind_{u,v} Y(u,v) \& (y) \mathfrak{K}_{u,v}(x,y; Y(u,v)))"
    return parse(s) == parse(R9), "the same formula, sign for sign, as the six tokens that stand there"
def third(n):
    Pr = list(subsets(range(n), 1)); r15 = comp(R5["r15"][0], "A", "B")
    return all((not any(m >> i & 1 and not m >> j & 1 for m in range(1 << len(Pr)))) == r15(range(n), A, B)
               for i, A in enumerate(Pr) for j, B in enumerate(Pr))
@claim("L45")
def _(): return all(third(n) for n in (1, 2, 3)), "over all properties of predicates equivalent to r15, domains 1..3 (extensional)"
claim("L46")(lambda: (third(3), "proposal contains the formula of the page's note unchanged; only words are added"))
def put(neg):                                              # M(C) := C(a)  or  not C(a)
    f = lambda c: rf"\overline{{{c}(a)}}" if neg else f"{c}(a)"
    s = R5["r13"][0]; return s.replace("M(A)", f("A")).replace("M(B)", f("B"))
L14, R14 = R5["r14"][0].split("),", 1); L14 += ")"
@claim("L47")
def _():
    s = r"X(A) \to X(B)".replace("X(", "M("); return s.replace(" ", "") == R5["r13"][0].replace(" ", ""), "r13 = struck formula of r12 without its quantifier, M for the variable"
@claim("L48")
def _(): return parse(put(0)) == parse(L14) and parse(put(1)) == parse(R14), "M(C):=C(a) gives the first, M(C):=not C(a) the second formula, sign for sign"
@claim("L49")
def _():
    g = comp(f"({L14}) \\& ({R14}) \\to (A(a) \\sim B(a))", "A", "B", "a")
    ok = all(g(range(n), A, B, a) for n in (1, 2) for A in subsets(range(n), 1) for B in subsets(range(n), 1) for a in range(n))
    h = comp(f"({L14}) \\to (A(a) \\sim B(a))", "A", "B", "a"); one = not h(range(1), frozenset(), frozenset({(0,)}), 0)
    return ok and one and parse(R5["r15"][0]) == ("all", "x", parse(r"A(x) \sim B(x)")), "both formulas of r14 give A(a)~B(a) by truth table, the first alone does not; then a generalised"

if __name__ == "__main__":
    import time
    for n, f in C:
        t = time.time(); ok, msg = f()
        print(n, "PASS" if ok else "FAIL", msg, sep="\t", flush=True)
        if "-t" in sys.argv: print(round(time.time() - t, 1), file=sys.stderr)
