"""python -I -B checks/run_all.py : one line a claim.  Formulas are given as the pages have them AS READ.
Names: fA fB = the arbitrary formulas (fraktur A, B); FF = fraktur F, opaque where only its shape matters; L = the abbreviation
(fraktur C); U V C D A B = variables.  S(...) = simultaneous substitution, sign for sign; mp = detachment, sign for sign."""
import os, sys, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import parse, show, taut, equiv, follows, instance_of, mp, atoms, counter, from_tex

def P(s): return parse(s) if isinstance(s, str) else s
def S(s, m):                                   # simultaneous substitution on the tree
    m = {k: P(v) for k, v in m.items()}
    def go(f):
        if f[0] == "var": return m.get(f[1], f)
        return (f[0],) + tuple(go(x) if isinstance(x, tuple) else x for x in f[1:])
    return go(P(s))
def eq(a, b): return P(a) == P(b)
def names(f):
    f = P(f)
    return {f[1]} if f[0] == "var" else set().union(*(names(x) for x in f[1:]))
def I(a, b): return ("imp", P(a), P(b))
def det(a, ab):                                # what detachment yields, or None
    a, ab = P(a), P(ab)
    return ab[2] if ab[0] == "imp" and ab[1] == a else None

K = "A -> (B -> A)"
F17 = "(fA -> (fB -> U)) -> U"                                             # p17 r19
G = "((C -> (D -> C)) -> (FF -> V)) -> (U -> V)"                           # p19 r06
R = {                                                                      # the rows as read
 "18.4": "(fA -> (fB -> fA)) -> fA", "18.5": "fA -> (fB -> fA)",
 "18.9": "C -> (A -> (B -> A))", "18.11": "(A -> (B -> A)) -> (C -> (A -> (B -> A)))",
 "18.15": "fA -> (fB | (fA -> fB))", "18.17": "(fA -> (fB -> (fA -> fB))) -> (fA -> fB)",
 "19.9": "((C -> (FF -> C)) -> (FF -> C)) -> (U -> C)", "19.10": "C -> (D -> ~C)",
 "19.11": "((L -> (FF -> L)) -> (FF -> L)) -> (U -> L)", "19.14": "(L -> (FF -> L)) -> (FF -> L)",
 "19.15": "U -> L", "19.17": "C -> (D -> C)", "19.18": "U -> (A -> (B -> ~A))",
 "19.19": "(C -> (D -> C)) -> (FF -> (V -> FF))",
 "20.0": "((C -> (D -> C)) -> (FF -> (V -> FF))) -> (U -> (V -> FF))",
 "20.1": "U -> (V -> FF)", "20.3": "L -> (L -> FF)"}
FIX = {"18.15": "fA -> (fB -> (fA -> fB))", "19.10": "C -> (D -> C)", "19.18": "U -> (A -> (B -> A))"}   # as the ink has them
KC = FIX["19.10"]

def variants(s):
    """all formulas that differ from s by one connective, or by one negation bar taken away"""
    f = P(s); out = []
    def go(f, wrap):
        if f[0] in ("and", "or", "imp", "iff"):
            for c in ("and", "or", "imp", "iff"):
                if c != f[0]: out.append(wrap((c, f[1], f[2])))
            go(f[1], lambda x: wrap((f[0], x, f[2]))); go(f[2], lambda x: wrap((f[0], f[1], x)))
        elif f[0] == "not":
            out.append(wrap(f[1])); go(f[1], lambda x: wrap(("not", x)))
    go(f, lambda x: x); return out
def repairs(s, test): return [show(v) for v in variants(s) if test(v)]

def derive_AB(FA, FB, u):
    """page 18 from (FA -> (FB -> u)) -> u and K; returns the two formulas reached"""
    Fm = I(I(FA, I(FB, u)), u)
    a = det(S(K, {"A": FA, "B": FB}), S(Fm, {u: FA}))
    k3 = det(K, S(K, {"A": K, "B": "C"}))                                  # C -> (A -> (B -> A))
    s15 = S(k3, {"C": FA, "B": FA, "A": FB})
    ab = det(s15, S(Fm, {u: I(FA, FB)}))
    return a, (det(a, ab) if a and ab else None)
def derive_FK(F, c, d, u, v):
    """pages 19-20 from the one formula G made of F with the variables c d u v; returns what is reached for F and for K"""
    kc = I(c, I(d, c)); g = I(I(kc, I(F, v)), I(u, v))
    s9 = S(g, {d: F, v: c}); s11 = S(s9, {c: kc}); s14 = S(g, {v: kc, u: F})
    ukc = det(s14, s11)
    if ukc is None: return None, None
    l = det(g, S(ukc, {u: g}))
    if l is None: return None, None
    k = S(l, {c: "A", d: "B"}) if (c, d) != ("A", "B") else l
    s18 = S(ukc, {c: "A", d: "B"}); s19 = S(s18, {u: kc, "A": F, "B": v})
    s20 = S(g, {v: I(v, F)}); s1 = det(s19, s20)
    if s1 is None: return None, k
    s3 = S(s1, {u: l, v: l}); x = det(l, s3)
    return (det(l, x) if x else None), k

T, X, N = "PASS", "FAIL", "not checkable"
def r(ok, t): return (T if ok else X, t)
def L01():
    t = open(os.path.join(ROOT, "whole.md"), encoding="utf-8").read(); p = t.split("## Page 16\n")[1].split("## Page 17")[0]
    return r("System von Frege" in p, "the heading of the system stands on page 16 of whole.md")
def L02():
    lv = [[P("A"), P("B")]]; pool = list(lv[0])
    for _ in range(2):
        pool = list(dict.fromkeys(pool + [("not", x) for x in pool] + [("imp", x, y) for x in pool for y in pool]))
        if len(pool) > 700: pool = pool[:700]
    tt = [f for f in pool if taut(show(f))]; small = pool[:12]
    ok1 = all(taut(show(S(f, {"A": x, "B": y}))) for f in tt[:40] for x in small for y in small)
    ok2 = follows(["A", "A -> B"], "B")
    return r(ok1 and ok2, f"detachment sound by table; {len(tt[:40])} identities x {len(small)**2} substitutions, all identical")
NAND = "~(A & ~(B & C))"
def L03(): return r(equiv(NAND, "A -> (B & C)"), "A|(B|C) equivalent to A -> B&C; (A|B)|C is " + ("" if equiv("~(~(A & B) & C)", "A -> (B & C)") else "not"))
def L04():
    con = lambda gone: [c for c in "ABC" if c not in gone and follows(["A", NAND], c)]     # what may stand below the line
    return r(bool(con("ABC")), f"valid conclusions left if A, B, C are eliminated: {con('ABC')}; if A, B are eliminated: {con('AB')}")
def L05():
    bad = S("((U -> A) -> (fB -> U)) -> U", {"U": "U -> A"}); want = I(I("U -> A", I("fB", "U -> A")), "U -> A")
    return r(eq(S(F17, {"U": "fA"}), R["18.4"]) and bad != want, "without U in fA the step goes through; with fA = U -> A it does not")
def L06(): return r(taut(K), "truth table")
def L07(): return r(eq(S(F17, {"U": "fA"}), R["18.4"]), "U := fA in F, sign for sign")
def L08(): return r(eq(S(K, {"A": "fA", "B": "fB"}), R["18.5"]), "A := fA, B := fB in A -> (B -> A)")
def L09(): return r(eq(det(R["18.5"], R["18.4"]), "fA"), "detachment r05, r04")
def L10(): return r(eq(S(K, {"A": K, "B": "C"}), R["18.11"]), "A := A->(B->A), B := C, simultaneous")
def L11(): return r(eq(det(K, R["18.11"]), R["18.9"]), "detachment gives r09")
def t15(f): return eq(f, S(R["18.9"], {"C": "fA", "B": "fA", "A": "fB"}))
def L12(): return r(t15(R["18.15"]), "substitution gives another formula; single changes that pass: " + "; ".join(repairs(R["18.15"], t15)))
def L13():
    c = {"F": F17, "G": G, "K": K, "r15": R["18.15"], "r09": R["18.9"]}
    return r(eq(S(F17, {"U": "fA -> fB"}), R["18.17"]), "only candidate that gives r17: " + ",".join(k for k, f in c.items() if eq(S(f, {"U": "fA -> fB"}), R["18.17"])))
def L14():
    t = lambda f: det(f, R["18.17"]) == P("fA -> fB")
    return r(t(R["18.15"]), "r15 as read is not the antecedent of r17; single changes that pass: " + "; ".join(repairs(R["18.15"], t)))
def L15(): return r(eq(det("fA", "fA -> fB"), "fB"), "detachment")
CONC = [("A -> A", "B -> (A -> B)"), ("(A -> B) -> ((B -> C) -> (A -> C))", "((A -> B) -> A) -> A"), ("A", "C -> D")]
def L16(): return r(all(derive_AB(a, b, "U") == (P(a), P(b)) for a, b in CONC), "derivation run for 3 pairs of formulas; both reached")
def L17(): return r(names(G) - {"FF"} == {"C", "D", "U", "V"}, "variables of the displayed formula: " + ",".join(sorted(names(G) - {"FF"})))
def L18():
    ok = "U" not in names(F17); f, k = derive_FK(F17, "C", "D", "U", "V"); f2, k2 = derive_FK(S(F17, {"U": "W"}), "C", "D", "U", "V")
    return r(ok, "U occurs in page 17's F; run with it, last row = F: %s; with U renamed in F: %s" % (f == P(F17), f2 == S(F17, {"U": "W"})))
def L19(): return r(eq(S(G, {"D": "FF", "V": "C"}), R["19.9"]), "D := F, V := C in G")
def L20(): return r(eq(S(R["19.9"], {"C": "L"}), R["19.11"]), "C := L in r09, L unanalysed")
def L21():
    t = lambda f: eq(f, R["19.17"]); return r(t(R["19.10"]), f"differs from r17; identity: {taut(R['19.10'])}; single changes that pass: " + "; ".join(repairs(R["19.10"], t)))
def L22():
    c = {"F": F17, "G": G, "K": K, "r09": R["19.9"], "r11": R["19.11"]}
    go = lambda d: [k for k, f in c.items() if S(f, {"V": d, "U": "FF"}) == S(R["19.14"], {"L": d})]
    return r(bool(go(R["19.10"])), f"with r10 as read: {go(R['19.10'])}; with r10 without the bar: {go(KC)}")
def L23(): return r(eq(det(R["19.14"], R["19.11"]), R["19.15"]), "detachment r14, r11")
def L24(): return r(eq(det(G, S(R["19.15"], {"U": G})), "L"), "U := G, then detachment with G")
def L25(): return r(eq(S(R["19.17"], {"C": "A", "D": "B"}), K), "C := A, D := B")
def t18(f): return eq(f, S(R["19.15"], {"L": S(KC, {"C": "A", "D": "B"})}))
def L26(): return r(t18(R["19.18"]), f"not obtained from r15; identity for true U: {taut(show(S(R['19.18'], {'U': 'A -> A'})))}; single changes that pass: " + "; ".join(repairs(R["19.18"], t18)))
def t19(f): return eq(S(f, {"U": KC, "A": "FF", "B": "V"}), R["19.19"])
def L27(): return r(t19(R["19.18"]), "from r18 as read not obtained; single changes of r18 that pass: " + "; ".join(repairs(R["19.18"], t19)))
def L28(): return r(eq(S(G, {"V": "V -> FF"}), R["20.0"]), "V := V -> F in G")
def L29(): return r(eq(det(R["19.19"], R["20.0"]), R["20.1"]), "detachment p19 r19, p20 r00")
def L30(): return r(eq(S(R["20.1"], {"U": "L", "V": "L"}), R["20.3"]), "U := L, V := L in r01")
def L31(): x = det("L", R["20.3"]); return r(eq(x, "L -> FF") and eq(det("L", x), "FF"), "two detachments with L")
def one(a, b, i):                               # one formula for two; fresh variables throughout
    u = f"W{i}"; F = I(I(a, I(b, u)), u); return F, (f"C{i}", f"D{i}", f"U{i}", f"V{i}"), u
def back(fs):
    F, vs, u = None, None, None; g = P(fs[0]); st = []
    for i, b in enumerate(fs[1:]):
        F, vs, u = one(g, P(b), i); st.append((g, P(b), F, vs, u)); c, d, U, V = vs
        g = I(I(I(c, I(d, c)), I(F, V)), I(U, V))
    for a, b, F, vs, u in reversed(st):
        f, k = derive_FK(F, *vs)
        if f != F or k != P(K) or derive_AB(a, b, u) != (a, b): return False
    return True
def L32(): return r(all(back(list(p)) for p in CONC), "G -> F, K -> both formulas, 3 pairs, variables of G fresh")
def L33(): return r(back([CONC[0][0], CONC[0][1], CONC[1][0]]) and back([CONC[0][0], CONC[0][1], CONC[1][0], CONC[1][1]]), "construction iterated: one formula for 3 and for 4, all recovered")
def tt(s): return lambda: r(taut(s), "truth table")
def L34(): return (N, "-")
L35 = tt("(A <-> B) -> (A -> B)"); L36 = tt("(A <-> B) -> (B -> A)")
def L37(): return (N, "-")
L38 = tt("(A -> B) <-> (~A | B)"); L39 = tt("(A <-> B) -> (~A <-> ~B)")
def L40(): return r(equiv("A -> B", "~A | B"), "truth table")
L41 = tt("(A <-> B) -> ((A & C) <-> (B & C))"); L42 = tt("(A | ~A) | B")
L43 = tt("(A <-> B) -> ((C & A) <-> (C & B))"); L44 = tt("A -> (B -> (A & B))")
def L45():
    fs = ["(A <-> B) -> ((A %s C) <-> (B %s C))", "(A <-> B) -> ((C %s A) <-> (C %s B))"]
    return r(all(taut(f % (o, o)) for f in fs for o in ("|", "->")), "4 formulas by truth table")
L46 = tt("((A -> B) & (B -> A)) -> (A <-> B)")
def L47(): return (N, "-")

ALL = ["L%02d" % i for i in range(1, 48)]
if __name__ == "__main__":
    for n in ALL: print(n, *globals()[n](), sep="\t")
