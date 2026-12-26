"""All claims of pages 94-97.  F, G, H: his Gothic letters; A, B, C: roman formula variables.
Run: python -I -B checks/run_all.py     prints  L..<TAB>PASS/FAIL/not checkable<TAB>what was computed"""
import sys, os, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
C = []
def claim(n):
    def d(f): C.append((n, f)); return f
    return d
T3 = list(itertools.product((1, 2), repeat=3))
ROWS = [(1,1,1),(2,2,2),(1,2,2),(2,1,2),(2,2,1),(1,1,2),(1,2,1),(2,1,1)]      # p. 94 r10-r12 as read
VS = ["x", "y", "u", "v", "w"]; PRE = list(zip("AAEEE", VS))
def corpus(seed=1, N=400):
    rg = random.Random(seed); return [rmatrix(rg, VS, rg.randint(2, 6), 2) for _ in range(N)]
R1, R2, R3 = allR(1), allR(2), allR(3)
R4 = np.random.default_rng(3).random((300, 4, 4)) < np.random.default_rng(4).random((300, 1, 1))

# ------------------------------------------------------------------ page 94
@claim("L01")
def _():
    a = [bool(evR(PRE, f, R2).all()) for f in corpus()]; b = [bool(evR(PRE, f, R3).all()) for f in corpus()]
    c = [bool(evR(PRE, f, R4).all()) for f, x in zip(corpus(), a) if x]
    ok = a == b and all(c); return ok, f"400 random matrices in a two-place letter: {sum(a)} valid on 2 things, the same {sum(b)} on 3 (all relations), all of them true in 300 relations on 4"
@claim("L02")
def _():
    f = "all x. all y. ex u. (~A(x) | A(y))"; return cm(f, 1) is None and cm(f, 2) is not None, "valid on 1 thing, countermodel on 2: two things are needed for two all-signs"
def blind(n, m):  # relations on n things that cannot tell the things m..n-1 (from 0) apart
    q = [min(i, m) for i in range(n)]; R = allR(m + 1); return R[:, q][:, :, q]
@claim("L03")
def _():
    t = lambda Rs: [bool(evR(PRE, f, Rs).all()) for f in corpus()]
    two = t(R2); a = t(blind(4, 1)); b = t(blind(4, 2)); return a == two and b == two, "functions blind to all things but one, and to all but two, decide the 400 matrices exactly as two things do"
def corpus2():
    rg = random.Random(7); out = []
    for _ in range(300):
        q = rg.randint(1, 4); out.append((list(zip([rg.choice("AE") for _ in range(q)], VS)), rmatrix(rg, VS[:q], rg.randint(1, 5), 2)))
    return out
@claim("L04")
def _():
    ok = True; conv = 0; cnt = 0
    for p, f in corpus2():
        v = [bool(evR(p, f, R).all()) for R in (R1, R2, R3)]
        ok &= (v[0] or not v[1]) and (v[1] or not v[2]); conv += (v[0] and not v[1]) + (v[1] and not v[2]); cnt += v[1] + v[2]
        q = [0, 1, 1]; ok &= bool((evR(p, f, R2) == evR(p, f, R2[:, q][:, :, q])).all())     # doubling a thing changes no truth value
    return ok and conv > 0, f"300 random formulas, k=1,2: no exception among {cnt} premises; doubling a thing keeps every truth value; the converse fails {conv} times"
@claim("L05")
def _():
    ok = True; cnt = conv = 0
    for p, f in corpus2():
        s = [bool(evR(p, f, R).any()) for R in (R1, R2, R3)]
        ok &= (s[1] or not s[0]) and (s[2] or not s[1]); cnt += s[0] + s[1]; conv += (s[1] and not s[0]) + (s[2] and not s[1])
    return ok and conv > 0, f"satisfiable by k things implies satisfiable by k+1 (k=1,2; {cnt} premises); the direction is reversed: the converse fails {conv} times"
@claim("L06")
def _(): return sorted(ROWS) == sorted(T3) and len(ROWS) == 8, "the eight written triples are all of {1,2}^3, none twice"
@claim("L07")
def _():
    ok = True; k = 0
    for f in corpus():
        g = [("E", "u"), ("E", "v"), ("E", "w")]
        def at(a, b):      # truth of (Eu)(Ev)(Ew)F(a,b,u,v,w) for every R on {0,1}
            v = np.zeros(len(R2), bool)
            for t in itertools.product((0, 1), repeat=3):
                e = dict(zip(VS, (a, b) + t)); w = np.zeros(len(R2), bool)
                for c in f:
                    x = np.ones(len(R2), bool)
                    for s, p, q in c: x &= R2[:, e[p], e[q]] == s
                    w |= x
                v |= w
            return bool(v.all())
        full = bool(evR(PRE, f, R2).all()); ok &= at(0, 1) == full; k += full
    return ok, f"400 matrices: the disjunction for the pair (1,2) alone is a tautology exactly when the formula is valid on 2 things ({k} times)"
@claim("L08")
def _():
    s = ["H(o,t,o,t,t)", "H(o,t t,o,t)", "H(o,t,t,t,o)", "H(o,t,o,o,t)", "H(o,t,o,t o)", "H(o,t,t,o,o)"]; bad = []
    for x in s:
        try: parse(x)
        except ValueError: bad.append(x)
    return not bad, f"{len(bad)} of the 6 members in r11, r12 lack a comma between two arguments; with it all have five places"
@claim("L09")
def _(): return cm("G(a,b,a) -> ex u. ex v. ex w. G(u,v,w)", 2) is None, "F(a,b,.,.,.) as three-place G: no countermodel on 1, 2 things; exhaustive for a, b, so a proof (a, b fill at most 2 things)"
@claim("L10")
def _():
    nm = {1: "a", 2: "b"}; E = "(ex u. ex v. ex w. G(u,v,w))"; m = ["G(%s)" % ",".join(nm[i] for i in t) for t in ROWS]
    a = all(cm(f"{x} -> {E}", 2) is None for x in m); b = follows([f"p{i} -> q" for i in range(8)] + [" | ".join(f"p{i}" for i in range(8))], "q")
    c = not follows([f"p{i} -> q" for i in range(7)] + [" | ".join(f"p{i}" for i in range(8))], "q")
    return a and b and c, "each of the 8 implications valid; the 8 with the disjunction give r15 by the calculus of propositions, 7 do not"
@claim("L11")
def _():
    return monadic("(all x. (q -> A(x))) <-> (q -> all x. A(x))") is None, "the schema behind the rule, (x)(q -> A(x)) ~ (q -> (x)A(x)), decided for one-place letters; with q provable it is the binding of a free variable"
r20 = "(all x. all y. A(x,y)) -> all x. A(x,x)"; r23 = "all z. ex x. ex y. (~A(x,y) | A(z,z))"
@claim("L12")
def _(): return cm(r20, 3) is None, "no countermodel up to 3; decided by L13 and L14"
@claim("L13")
def _(): return canon(r20) == canon(r23) and cm(f"({r20}) <-> ({r23})", 3) is None, "both reduce by the decided rules of L27 to the same form; also no countermodel up to 3"
@claim("L14")
def _(): return taut("~A11 | A11") and cm(r23, 1) is None and cm(r23, 3) is None, "a tautology; r23 valid on 1 thing, and no countermodel up to 3, as the theorem for one all-sign says"

# ------------------------------------------------------------------ page 95
r08 = "(all x. (F(x) -> A(x))) -> all x. A(x)"
r12 = "(all x. (F(x) -> A(x))) -> ((all x. F(x)) -> all x. A(x))"
@claim("L15")
def _(): return monadic(r12) is None, "one-place letters: decided, valid"
def forallA(f, g, n, Fs, As):
    """for every F: (f for all A) iff g"""
    return all(all(ev(f, n, {"F": F, "A": A}) for A in As) == ev(g, n, {"F": F}) for F in Fs)
def every(n, ar): return [np.array([(b >> i) & 1 for i in range(n ** ar)], bool).reshape((n,) * ar) for b in range(2 ** (n ** ar))]
@claim("L16")
def _():
    ok = all(forallA(r08, "all x. F(x)", n, every(n, 1), every(n, 1)) for n in (1, 2, 3, 4))
    return ok and monadic(f"({r08}) <-> (all x. F(x))") is not None, "for each F on 1-4 things: r08 for all A iff (x)F(x); the two are not equivalent for a single A, so deduktionsgleich, not ueberfuehrbar"
@claim("L17")
def _():
    f = "(all x. (~A(x) -> A(x))) -> all x. A(x)"; return monadic(f) is None and monadic("all x. ~A(x)") is not None, "with F = not-A the formula r08 is valid and (x)F(x) is not: without the proviso the lemma is false"
@claim("L18")
def _():
    s = "(p -> (q -> r)) -> (q -> (p -> r))"; w = f"(all x. F(x)) -> ({r08})"
    return taut(s) and parse(f"({r12}) -> ({w})") == subst(s, {"p": "all x. (F(x) -> A(x))", "q": "all x. F(x)", "r": "all x. A(x)"}) and mp("all x. F(x)", w, r08), "interchange is a tautology, r12 an instance of its antecedent; detachment of (x)F(x) leaves r08"
@claim("L19")
def _():
    s = parse(r08); put = lambda f: ("pred", "F", f[2]) if f[0] == "pred" and f[1] == "A" else f if f[0] in ("pred", "var") else tuple(put(g) if isinstance(g, tuple) else g for g in f)
    return mp("all x. (F(x) -> F(x))", put(s), "all x. F(x)"), "F(c) for A(c) in r17 gives (x)(F->F) -> (x)F; detachment leaves (x)F(x)"
@claim("L20")
def _(): return monadic("all x. (F(x) -> F(x))") is None, "valid (decided)"
r21 = "ex x. all u. all v. F(x,u,v)"; r24 = "(all x. all u. all v. (F(x,u,v) -> A(x,u,v))) -> ex x. all u. all v. A(x,u,v)"
@claim("L21")
def _():
    # for given F the consequent grows with A and the antecedent asks A to contain F, so A = F is the hardest case; on 2 things a sample of all A as well
    rg = np.random.default_rng(5); Fs = every(2, 3); As = every(2, 3)
    a = forallA(r24, r21, 2, Fs[::5], As); b = True
    for n in (2, 3, 4):
        for F in (Fs if n == 2 else [rnd(rg, n, 3, .9) | (rg.random((n, 1, 1)) < .3) for _ in range(200)]):
            g = ev(r21, n, {"F": F}); b &= ev(r24, n, {"F": F, "A": F}) == g and (not g or all(ev(r24, n, {"F": F, "A": rnd(rg, n, 3)}) for _ in range(5)))
    return a and b, "2 things: r23-r24 for all 256 A iff r21 (52 F), and for all 256 F with A=F; 3 and 4 things: 200 random F each, no exception"
@claim("L22")
def _(): return follows(["F1 -> A1", "F1"], "A1") and cm("(all x. all y. (F(x,y) -> A(x,y))) -> ((ex x. all y. F(x,y)) -> ex x. all y. A(x,y))", 2) is None, "take the x of the existence premise and any u, v: one instance of each premise and a tautology; hence valid; two-place analogue has no countermodel up to 2"
@claim("L23")
def _():
    f = r24.replace("F(x,u,v)", "~A(x,u,v)"); return canon(f) == canon("(ex x. ex u. ex v. (~A(x,u,v) & ~A(x,u,v))) | ex x. all u. all v. A(x,u,v)") and cm(f, 2) is None and cm("ex x. all u. all v. ~A(x,u,v)", 1) is not None, "with F = not-A the formula r23-r24 is valid (no countermodel up to 2) and r21 is not: the proviso is needed"
def step(p):
    """prefix as a word in E and A: the first block of all-signs that stands before an existence sign goes over"""
    i = p.find("A")
    if i < 0 or "E" not in p[i:]: return None
    j = p.index("E", i); return p[:i] + "E" * (j - i) + p[j:] + "A" * (j - i)
def run(p):
    n = 0
    while True:
        q = step(p)
        if q is None: return p, n
        p, n = q, n + 1
@claim("L24")
def _():
    r = run("EAAEEA")[0]; return r.count("E") <= 1, f"the procedure of p. 96 gives {r}: {r.count('E')} existence signs in front, not one"

# ------------------------------------------------------------------ page 96
B3 = "(ex y. ex z. all w. B(x,u,v,y,z,w))"
b03 = f"ex x. all u. all v. {B3}"; b05 = f"(all x. all u. all v. ({B3} -> A(x,u,v))) -> ex x. all u. all v. A(x,u,v)"
b08 = "(ex x. ex u. ex v. ex y. ex z. all w. (B(x,u,v,y,z,w) & ~A(x,u,v))) | ex x. all s. all t. A(x,s,t)"
b10 = "ex x. ex u. ex v. ex y. ex z. all w. all s. all t. ((B(x,u,v,y,z,w) & ~A(x,u,v)) | A(x,s,t))"
@claim("L25")
def _(): return free(parse(B3)) == {"x", "u", "v"}, "the free variables under the brace are x, u, v"
def putpred(f, name, vs, g):
    f = P(f); g = P(g)
    def ren(h, m):
        k = h[0]
        if k == "pred": return ("pred", h[1], tuple(m.get(a, a) for a in h[2])) if isinstance(h[2], tuple) else ("pred", h[1], [m.get(a, a) for a in h[2]])
        if k in ("all", "ex"): return (k, h[1], ren(h[2], m))
        return (k,) + tuple(ren(x, m) for x in h[1:])
    def go(h):
        if h[0] == "pred": return ren(g, dict(zip(vs, h[2]))) if h[1] == name else h
        if h[0] in ("all", "ex"): return (h[0], h[1], go(h[2]))
        return (h[0],) + tuple(go(x) for x in h[1:]) if h[0] != "var" else h
    return go(f)
def randB(rg, n, ar=6, k=3):
    p = rg.choice([.0, .5, .8, .95, 1.], size=(n,) * k + (1,) * (ar - k), p=[.1, .1, .2, .2, .4]); return rg.random((n,) * ar) < p
@claim("L26")
def _():
    a = putpred(r21, "F", ("x", "u", "v"), B3) == parse(b03) and putpred(r24, "F", ("x", "u", "v"), B3) == parse(b05)
    rg = np.random.default_rng(6); As = every(2, 3); ok = True; k = 0
    for _ in range(60):
        B = randB(rg, 2); g = ev(b03, 2, {"B": B}); k += g; ok &= all(ev(b05, 2, {"B": B, "A": A}) for A in As) == g
    return a and ok, f"r03 and r05-r06 are r21 and r23-r24 of p. 95 with the braced formula for F, sign for sign; also 60 random B on 2 things with all 256 A ({k} true)"
def rules(): return [r for r in RULES if monadic(r) is not None]
def agree(f, g, sizes, N, arB=6, arA=3, seed=8):
    rg = np.random.default_rng(seed); seen = [0, 0]
    for n in sizes:
        for t in range(N):
            B = randB(rg, n, arB); I = {"B": B, "A": rnd(rg, n, arA, rg.choice([.3, .6, .9]))}
            if t % 2: I["A"] = B.all(axis=5).any(axis=4).any(axis=3) if arA == 3 else np.moveaxis(B.all(axis=5).any(axis=4), 3, 1)
            a, b = ev(f, n, I), ev(g, n, I); seen[a] += 1
            if a != b: return None
    return seen
@claim("L27")
def _():
    s = agree(b05, b08, (2, 3), 200); return not rules() and canon(b05) == canon(b08) and s is not None, f"a proof: both go by 13 schemata, each decided, into the same form; 400 random structures on 2, 3 things agree (false/true {s})"
@claim("L28")
def _():
    s = agree(b08, b10, (2, 3), 200); return not rules() and canon(b08) == canon(b10) and s is not None, f"a proof by the same schemata; 400 random structures agree ({s})"
@claim("L29")
def _():
    toks = ["(ex x. ex u. ex v. ex y. ex z. all w. all s. all t. ((B(x,u,v,y,z,w)", "& ", "~A(x,u,v)) ", "| ", "A(x,s,t)))"]
    return parse("".join(toks)) == parse(b10), "the pieces of r10 joined are one well-formed formula, the one computed in L28"
G4 = "(ex z. all w. B(x,u,v,y,z,w))"
b12 = f"ex x. ex y. all u. all v. {G4}"
b12a = f"(all x. all y. all u. all v. ({G4} -> A(x,y,u,v))) -> ex x. ex y. all u. all v. A(x,y,u,v)"
b14 = "ex x. ex y. ex u. ex v. ex z. all w. all s. all t. ((B(x,u,v,y,z,w) & ~A(x,y,u,v)) | A(x,y,s,t))"
@claim("L30")
def _():
    s = agree(b12a, b14, (2,), 300, arA=4); rg = np.random.default_rng(9); ok = True; k = 0
    for _ in range(300):
        n = 2; B = randB(rg, n); Gx = np.moveaxis(B.all(axis=5).any(axis=4), 3, 1)          # G(x,y,u,v)
        g = ev(b12, n, {"B": B}); k += g; ok &= ev(b14, n, {"B": B, "A": Gx}) == g and (not g or all(ev(b14, n, {"B": B, "A": rnd(rg, n, 4)}) for _ in range(5)))
    return canon(b12a) == canon(b14) and s is not None and ok, f"by the schemata r14/r17 equals the implication of the lemma for (Ex)(Ey)(u)(v); 300 random B on 2 things: r14/r17 for A=G iff r12 ({k} true), other A sampled"
@claim("L31")
def _():
    try: parse("(B(x,u,v,y,z,w) & ~A(x,y,u,v)) | (A x,y,s,t)"); return True, "well-formed"
    except ValueError: return False, "not well-formed: the bracket stands before the letter; with A(x,y,u1,v1) it is the formula of L30"
@claim("L32")
def _():
    f = b14.replace("A(x,y,u,v)", "A(x,u,v)").replace("A(x,y,s,t)", "A(x,s,t)")
    B = np.zeros((2,) * 6, bool); B[:, 0, :, 0] = True; B[:, 1, :, 1] = True          # G holds iff u = y
    a = all(ev(f, 2, {"B": B, "A": A}) for A in every(2, 3)); b = ev(b12, 2, {"B": B})
    return a and not b, "with the struck-out three-place A(x,u,v): a B on 2 things for which the new formula holds for all 256 A and r12 is false, so the y is required"
@claim("L33")
def _():
    ok = True; mx = 0; c = 0
    for n in range(1, 13):
        for p in itertools.product("EA", repeat=n):
            r, k = run("".join(p)); blocks = sum(1 for i in range(n - 1) if p[i] == "A" and p[i + 1] == "E"); c += 1
            ok &= "AE" not in r and k == blocks
    ok &= step("EAAEEA") == "EEEEEAAA" and step("EEAAEA") == "EEEEEAAA"
    return ok, f"all {c} prefixes of length 1 to 12 end with every all-sign behind the existence signs, after as many steps as there are blocks of all-signs before an existence sign; the two examples come out as in r10 and r14"
@claim("L34")
def _():
    rg = np.random.default_rng(11); sw = lambda s: nnf(("not", P(s))); f, h = sw(b03), sw(b10); ok = True; seen = 0
    pf = lambda t: ("A" if t[0] == "all" else "E") + pf(t[2]) if t[0] in ("all", "ex") else ""
    for _ in range(60):
        B = randB(rg, 2); s = any(ev(h, 2, {"B": B, "A": A}) for A in every(2, 3)); t = ev(f, 2, {"B": B}); seen += t; ok &= s == t
    return ok and pf(f) == "AEEAAE" and pf(h) == "AAAAAEEE", f"negation of the first example: prefix AEEAAE goes to AAAAAEEE; 60 random B on 2 things: some A satisfies the new formula iff the old one holds ({seen} true)"
# ------------------------------------------------------------------ page 97
@claim("L35")
def _(): return None, "needs infinite domains; argument on p. 98"
@claim("L36")
def _():
    good = monadic(RULES[3]) is None and monadic(RULES[2]) is None and monadic(RULES[4]) is None and monadic(RULES[5]) is None
    bad = monadic("(all x. (A(x) | B(x))) <-> ((all x. A(x)) | all x. B(x))") is not None and monadic("(ex x. (A(x) & B(x))) <-> ((ex x. A(x)) & ex x. B(x))") is not None
    return good and bad, "(x) goes over &, (Ex) over v (decided); (x) over v and (Ex) over & fail: conjunctive and disjunctive stand in the right places, exchanged they would fail"
@claim("L37")
def _(): return monadic("(all x. (F(x) & q)) <-> ((all x. F(x)) & q)") is None, "decided, valid (also when F and q are false or true throughout)"
@claim("L38")
def _(): return monadic("(all x. (F(x) & G(x))) <-> ((all x. F(x)) & all x. G(x))") is None, "decided, valid"
@claim("L39")
def _(): return monadic(RULES[3]) is None and monadic("(all x. (F(x) & q)) <-> ((all x. F(x)) & q)") is None, "in r08 and r09 left ~ right is provable, which is ueberfuehrbar as defined on p. 71"
@claim("L40")
def _():
    f = "(all x. ((A(x) | ~B(x)) & (~A(x) | C(x)))) <-> ((all x. (A(x) | ~B(x))) & all x. (~A(x) | C(x)))"
    g = "(all x. (A(x) | ~B(x))) <-> ((all x. A(x)) | all x. ~B(x))"; return monadic(f) is None and monadic(g) is not None, "a conjunctive form behind (x) splits into parts of the form r10; such a part does not split further"
@claim("L41")
def _(): return monadic("~(all x. (A(x) | ~B(x) | C(x))) <-> ex x. (~A(x) & (B(x) & ~C(x)))") is None, "the negation of r10 is a formula of the form r11, first member not-A(x)"
BAR = "((all x. (A(x) -> B(x))) & all x. (B(x) -> C(x))) -> all x. (A(x) -> C(x))"; DAR = "((all x. (A(x) -> B(x))) & ex x. (A(x) & C(x))) -> ex x. (B(x) & C(x))"
@claim("L42")
def _():
    def parts(f): return [f] if f[0] in ("all", "ex") else [p for g in f[1:] for p in parts(g)]
    el = lambda q: free(q[2]) == {q[1]} and depth(q[2]) == 0 and all(g[0] in ("pred", "not") for g in flat("or" if q[0] == "all" else "and", nnf(q[2])))
    return all(el(q) for f in (BAR, DAR) for q in parts(parse(f))) and monadic(BAR) is None and monadic(DAR) is None, "in both formulas of p. 78 each quantifier stands before an elementary part of its own kind (v behind (x), & behind (Ex)); both formulas decided valid"
@claim("L43")
def _():
    rg = random.Random(2); U = [("all x. (A(x) | ~B(x))"), "all x. ~A(x)", "ex x. (A(x) & B(x))", "ex x. ~B(x)", "ex x. (~A(x) & B(x))", "all x. (A(x) | B(x))"]
    cnf = dnf = True; k = v = 0
    for _ in range(300):
        D = [" | ".join(("~" if rg.random() < .4 else "") + f"({rg.choice(U)})" for _ in range(rg.randint(2, 4))) for _ in range(2)]
        w = [monadic(d) is None for d in D]; both = monadic("(" + ") & (".join(D) + ")") is None; cnf &= both == all(w); k += both; v += sum(w)
    d2 = monadic("(all x. A(x)) | ~all x. A(x)") is None and monadic("all x. A(x)") is not None
    return cnf and d2, f"300 random pairs of disjunctions of elementary parts: the conjunction valid iff both are ({k} times); for a disjunctive form it is not necessary (P or not-P)"
@claim("L44")
def _():
    f = "((all x. A(x)) & (all y. B(y)) & (ex v. C(v)) & ex v. ~C(v)) <-> all x. all y. ex v. (A(x) & B(y) & C(v) & ~C(v))"
    return monadic(f) is None, "taken as a member of the disjunctive form (a conjunction of units): uniting the existence signs into one (Ev) gives a non-equivalent formula"
@claim("L45")
def _():
    f = "((all x. (A(x) | ~B(x))) | (all x. C(x)) | (ex x. (A(x) & B(x))) | (ex x. (~A(x) & C(x))) | ~(all x. (B(x) | C(x)))) <-> all x. all y. ex v. ((A(x) | ~B(x)) | C(y) | (A(v) & B(v)) | (~A(v) & C(v)) | (~B(v) & ~C(v)))"
    return monadic(f) is None, "taken as a member of the conjunctive form, itself a disjunction: two all-units, two existence units and a negated all-unit give the form (x)(y)(Ev), decided"
@claim("L46")
def _():
    rg = random.Random(4); ok = True; k = 0
    def lit(v): return ("~" if rg.random() < .5 else "") + rg.choice("AB") + f"({v})"
    for _ in range(300):
        m = " | ".join("(" + " & ".join(lit(rg.choice("xyv")) for _ in range(rg.randint(1, 2))) + ")" for _ in range(rg.randint(2, 6))); f = f"all x. all y. ex v. ({m})"
        a = cm(f, 2) is None; b = monadic(f) is None; ok &= a == b; k += b
    return ok, f"300 random one-place formulas (x)(y)(Ev)..: valid on 2 things iff valid at all, by the exact decision ({k} valid)"

@claim("L47")
def _():
    f = "~((all x. ex y. R(x,y)) & (all x. ~R(x,x)) & all x. all y. all z. ((R(x,y) & R(y,z)) -> R(x,z)))"
    fin = cm(f, 3) is None
    return False if fin else True, "without a restriction to one-place letters: a formula with a two-place letter has no countermodel up to 3 things (indeed none on any finite number), but < on the whole numbers refutes it; formulas (x)..(Ev).. with a finite test cannot replace it"

if __name__ == "__main__":
    for n, f in C:
        try: r, s = f()
        except Exception as e: r, s = False, f"ERROR {type(e).__name__}: {e}"
        print(n, "not checkable" if r is None else "PASS" if r else "FAIL", s, sep="\t", flush=True)
