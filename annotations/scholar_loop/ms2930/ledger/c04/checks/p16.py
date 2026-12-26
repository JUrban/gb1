from common import *
v = lambda x: ("var", x)
def fml(r, k=0): return P(maths(16, r, k))
def frege():
    a, b = [P(x) for x in maths(16, 9).split(",")]
    return [fml(5), fml(6), fml(7), fml(8), a, b]
one = lambda: fml(11)

# --- proofs by substitution and detachment only: a theorem is its formula, made only by ax() and D() ---
class Sys:
    def __init__(s, names, forms): s.ax_ = dict(zip(names, map(parse, forms)))
    def ax(s, n, A="A", B="B", C="C"):
        return subst(s.ax_[n], {"A": A, "B": B, "C": C})
    def D(s, major, minor):
        assert major[0] == "imp" and major[1] == minor, "detachment does not apply"; return major[2]
    def syl(s, p, q):                       # X->Y, Y->Z / X->Z   from 1, 2
        X, Y, Z = p[1], p[2], q[2]
        return s.D(s.D(s.ax("2", X, Y, Z), s.D(s.ax("1", q, X), q)), p)
    def idt(s, X): return s.D(s.D(s.ax("2", X, I(X, X), X), s.ax("1", X, I(X, X))), s.ax("1", X, X))
    def three(s, A="A", B="B", C="C"):      # F3 from 1, 2 (first/unit.md, D2)
        A, B, C = [parse(x) if isinstance(x, str) else x for x in (A, B, C)]
        X, Y, Z = I(I(A, B), I(A, C)), I(B, I(A, B)), I(B, I(A, C))
        HX = s.ax("2", A, B, C); H = HX[1]
        HBX = s.syl(HX, s.ax("1", X, B)); HYZ = s.syl(HBX, s.ax("2", B, I(A, B), I(A, C)))
        a = s.D(s.ax("2", H, Y, Z), HYZ); HY = s.D(s.ax("1", Y, H), s.ax("1", B, A))
        return s.D(a, HY)
    def perm(s, p): return s.D(s.three(p[1], p[2][1], p[2][2]), p)
    def contr(s, p): return s.D(s.D(s.ax("2", p[1], p[1], p[2][2]), p), s.idt(p[1]))
    def pre(s, H, f):                       # f: X->Y;  (H->X)->(H->Y)
        return s.D(s.ax("2", H, f[1], f[2]), s.D(s.ax("1", f, H), f))
    def suf(s, f, Z):                       # f: X->Y;  (Y->Z)->(X->Z)
        X, Y = f[1], f[2]
        g = s.syl(s.ax("1", I(Y, Z), X), s.ax("2", X, Y, Z))      # (Y->Z)->((X->Y)->(X->Z))
        return s.D(s.perm(g), f)
    # with N = the one formula of r11
    def efq(s, A, B): return s.syl(s.ax("1", N(A), N(B)), s.ax("N", A, B))          # ~A->(A->B)
    def f6(s, A): return s.contr(s.syl(s.efq(N(A), N(N(N(A)))), s.ax("N", N(N(A)), A)))
    def f5(s, A): return s.D(s.ax("N", A, N(N(A))), s.f6(N(A)))
    def f4(s, A, B):
        g = s.syl(s.suf(s.f6(A), B), s.pre(N(N(A)), s.f5(B)))     # (A->B)->(~~A->~~B)
        return s.syl(g, s.ax("N", N(B), N(A)))
A, B, C = map(v, "ABC")

def refutes(imp, neg, des, vals, valid, invalid):
    t = {"not": neg, "imp": imp}
    closed = all(y in des for x in vals for y in vals if x in des and imp[x, y] in des)
    return closed and all(matrix_taut(f, t, des, vals) is None for f in valid) and matrix_taut(invalid, t, des, vals) is not None
VAL = (0, 1, 2)
LUK = ({(x, y): min(2, 2 - x + y) for x in VAL for y in VAL}, {x: 2 - x for x in VAL}, {2})          # Lukasiewicz, three values
RM3 = ({(x, y): max(2 - x, y) if x <= y else min(2 - x, y) for x in VAL for y in VAL}, {x: 2 - x for x in VAL}, {1, 2})  # Sobocinski/RM3

def L36():
    r = [taut(f) for f in frege()]; return ok(all(r) and len(r) == 6, f"six tautologies: {r}")
def L37():
    F = frege(); s = Sys("12", F[:2]); got = s.three()
    return ok(got != parse(F[2]), "'not derivable from the others' tested: a proof from the first two by substitution and detachment ends in " + show(got) + ", the third formula")
def L38():
    F = frege(); s = Sys("12", F[:2]); return ok(s.three() == parse(F[2]), "proof from formulas 1, 2 checked step by step, ends in formula 3")
def L39():
    F = frege(); s = Sys("12N", F[:2] + [one()]); r = [s.f4(A, B) == parse(F[3]), s.f5(A) == parse(F[4]), s.f6(A) == parse(F[5])]
    return ok(all(r), f"from 1, 2 and the one formula: proofs of formulas 4, 5, 6 checked, {r}")
def L40():
    # back: the one formula from 1, 2, 4, 5, 6
    F = frege(); s = Sys("12456", F[:2] + F[3:])
    c = s.ax("4", N(B), N(A)); f5, f6 = s.ax("5", A), s.ax("6", B)
    g = s.syl(s.suf(f5, N(N(B))), s.pre(A, f6))
    return ok(s.syl(c, g) == parse(one()), "from 1, 2, 4, 5, 6: proof of the one formula checked, so nothing stronger is put in")
def L41():
    F = frege(); n = one()
    a = refutes(*RM3, VAL, F[1:] + [n], F[0]); b = refutes(*LUK, VAL, [F[0]] + F[2:] + [n], F[1])
    return ok(a and b, f"three-valued tables: 1 not derivable from the one and 2-6: {a}; 2 not from the one and 1, 3-6: {b}")
def L42():
    F = frege(); T = (0, 1); imp = {(x, y): int(x <= y) for x in T for y in T}
    r = [refutes(*RM3, VAL, F[1:], F[0]), refutes(*LUK, VAL, [F[0]] + F[2:], F[1])]
    for k, neg in ((3, {0: 0, 1: 1}), (4, {0: 0, 1: 0}), (5, {0: 1, 1: 1})):
        r.append(refutes(imp, neg, {1}, T, F[:k] + F[k + 1:], F[k]))
    return ok(all(r), f"tables show 1, 2, 4, 5, 6 each not derivable from the other five: {r}; so the third is the only dispensable one")
def L43():
    return ok(taut(one()), one() + " : tautology")
def L44():
    return ok(taut(fml(12)), "tautology")
def L45():
    f = fml(13); return ok(f is not None and taut(f), "row as typed: " + ("not well formed" if f is None else f))
def L46():
    t = maths(16, 13); f = P(t.replace(r"\seq ", r"\seq (", 1)); alt = P("(" + t)
    return ok(taut(f), f"'(' before ~A: {f} tautology; '(' in front of the row: {alt} tautology {taut(alt)}")
def L47():
    return ok(taut(fml(14)), "tautology")
def bracketings(x):
    if len(x) == 1: return [x[0]]
    return [("s", a, b) for i in range(1, len(x)) for a in bracketings(x[:i]) for b in bracketings(x[i:])]
def sval(f, e): return e[f] if isinstance(f, str) else not (sval(f[1], e) and sval(f[2], e))
def staut(f): return all(sval(f, dict(zip("ABCDE", b))) for b in itertools.product((0, 1), repeat=5))
def L48():
    S = lambda a, b: ("s", a, b); D3 = S("D", S("D", "D")); AE = S("A", "E")
    assert maths(16, 17).replace(" ", "") == r"(A/B/C)/\{(D/(D/D))/(E/B/(A/E/A/E))\}"
    ink = S(S("A", S("B", "C")), S(D3, S(S("E", "B"), S(AE, AE))))
    all_ = [(l, S(l, S(D3, r))) for l in bracketings(list("ABC")) for m in bracketings(list("AEAE")) for r in bracketings(["E", "B", m])]
    good = [f for l, f in all_ if staut(f)]
    left = S(S(S("A", "B"), "C"), S(D3, S(S("E", "B"), S(AE, AE))))
    return ok(staut(ink), f"nesting by stroke length: tautology; {len(good)} of {len(all_)} ways to fill in the brackets are tautologies; (A/B)/C in the first bracket: {staut(left)}")
def L49():
    r = [fml(18), fml(20), fml(20, 1), fml(21)]; w = ["A | A -> A", "A -> B | A", "A | B -> B | A", "(A -> B) -> (C | A -> C | B)"]
    return ok(all(taut(x) for x in r) and all(equiv(a, b) for a, b in zip(r, w)), "four tautologies, = the Principia forms with -> written out")
def L50():
    a = row(16, 19).replace("$", "").replace("[", "", 1).rstrip("?]").strip(); b = maths(16, 22)
    a = re.sub(r"\\to$", "", a.strip()).strip()
    f = P(a + " " + b)
    want = "((A->(B->A)) -> (((~C->(Q->~P)) -> ((C->(Q->R)) -> ((P->Q)->(P->R)))) -> T)) -> (U->T)"
    return ok(f is not None and taut(f) and parse(f) == parse(want), "r19+r22, arrow at the line break taken once: brackets close, tautology; " +
              f"{len(re.findall('[A-Z]', f or ''))} letters")
def L51():
    # each bar and each single letter of the long formula: does the claim notice a misreading?
    want = "((A->(B->A)) -> (((~C->(Q->~P)) -> ((C->(Q->R)) -> ((P->Q)->(P->R)))) -> T)) -> (U->T)"
    bars = [want.replace("~C", "C"), want.replace("~P", "P"), want.replace("(C->(Q->R))", "(~C->(Q->R))")]
    ls = [m.start() for m in re.finditer("[A-Z]", want)]; n = k = 0
    for i in ls:
        for x in "ABCPQRTU":
            if x != want[i]: n += 1; k += taut(want[:i] + x + want[i + 1:])
    return ok(not any(taut(b) for b in bars), f"either bar left out, or a bar put on the second C: no tautology; of {n} single-letter changes {k} stay tautologies")
