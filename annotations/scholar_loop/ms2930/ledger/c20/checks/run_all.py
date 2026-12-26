import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calc import *
from logic import valid_upto, equiv, follows, subst, taut, counter

ASS = "al(a,b,c) & al(c,d,r) & al(b,d,s) -> al(a,s,r)"
KOM = "al(a,b,c) -> al(b,a,c)"
EX = "all x. all y. ex z. al(x,y,z)"
THM = "(ex x. al(a,x,b)) & (ex y. al(b,y,c)) -> ex z. al(a,z,c)"
R13 = "al(a,r,b) & al(b,s,c) & al(r,s,d) -> al(a,d,c)"
R15 = "al(r,s,d) -> (al(a,r,b) & al(b,s,c) -> al(a,d,c))"
QD = "(al(a,r,b) & al(b,s,c) -> al(a,d,c))"
R20 = "ex z. (al(a,r,b) & al(b,s,c) -> al(a,z,c))"
R18 = "ex z. al(r,s,z)"
R03 = "al(a,r,b) & al(b,s,c) -> ex z. al(a,z,c)"
C = "(ex z. al(a,z,c))"

def true_in(f, n, interp):
    f = P(f); fr = sorted(free(f))
    return all(holds(f, list(range(n)), interp, dict(zip(fr, v))) for v in itertools.product(range(n), repeat=len(fr)))
def op(n, g): return {"al": {(i, j, g(i, j)) for i in range(n) for j in range(n)}}
ADD = [(n, op(n, lambda i, j: (i + j) % n)) for n in (1, 2, 3, 4)]
def models(n):
    trip = list(itertools.product(range(n), repeat=3))
    for bits in itertools.product((0, 1), repeat=len(trip)): yield {"al": {t for t, b in zip(trip, bits) if b}}

def L01():
    ok = all(true_in(ASS, n, i) for n, i in ADD)
    nat = all(a + s == r for a in range(6) for b in range(6) for d in range(6) for c in [a + b] for r in [c + d] for s in [b + d])
    e = true_in("al(a,b,c) & al(c,d,e) & al(b,d,s) -> al(a,s,r)", 3, ADD[2][1])
    return ok and nat, f"true for + on numbers 0-5 and mod 1-4; with the cancelled e for r: {'true' if e else 'false'}"
def L02(): return all(true_in(KOM, n, i) for n, i in ADD), "true for + mod 1-4"
def L03(): return all(true_in(EX, n, i) for n, i in ADD), "true for + mod 1-4"
def L04():
    lt = lambda a, c, v: f"(ex {v}. al({a},{v},{c}))"
    ok = same(lt("a", "b", "x") + " & " + lt("b", "c", "y") + " -> " + lt("a", "c", "z"), THM)
    return ok, "r10 with < replaced by the definition is r11/r12 up to names of bound variables"
def L05():
    good = bad = 0
    for i in [m for n in (1, 2) for m in [(n, x) for x in models(n)]]:
        if true_in(ASS, *i) and true_in(EX, *i):
            good += 1; bad += not true_in(THM, *i)
    noex = next((1 for x in models(2) if true_in(ASS, 2, x) and not true_in(THM, 2, x)), 0)
    noass = next((1 for x in models(2) if true_in(EX, 2, x) and not true_in(THM, 2, x)), 0)
    irr = true_in("~(ex x. al(a,x,a))", 1, op(1, lambda i, j: 0))
    return good > 0 and bad == 0, f"{good} models of Ass, Ex on 1-2 things, {bad} counterexamples; without Ex: {'fails' if noex else 'none'}, without Ass: {'fails' if noass else 'none'}; a<a refutable: {irr}"
def L06():
    m = dict(b="r", c="b", d="s", r="c", s="d")
    return sub(P(ASS), m) == P(R13), "substitution b:=r c:=b d:=s r:=c s:=d gives r13/r14 sign for sign"
def L07(): return pc([R13], R15) and pc([R15], R13), "r13/14 and r15/16 are interderivable in the propositional calculus"
def L08():
    a = ax_ex(f"{QD} -> {R20}", "d"); b = pc([R15, f"{QD} -> {R20}"], f"al(r,s,d) -> {R20}")
    c = bind_ex(f"al(r,s,d) -> {R20}", "d", f"({R18}) -> {R20}")
    return a and b and c, "derived: axiom for (Ex), chain inference, schema; d does not remain free"
def L09():
    s1 = "(all y. ex z. al(r,y,z))"
    return ax_all(f"({EX}) -> {s1}", "r") and ax_all(f"{s1} -> {R18}", "s"), "two uses of (x)A(x) -> A(a): x:=r, y:=s"
def L10(): return pc([f"({R18}) -> {R20}", R18], R20), "detachment"
def L11():
    a = ax_ex(f"al(a,d,c) -> {C}", "d"); p = "(al(a,r,b) & al(b,s,c))"
    b = pc([f"al(a,d,c) -> {C}"], f"{QD} -> ({p} -> {C})"); c = bind_ex(f"{QD} -> ({p} -> {C})", "d", f"({R20}) -> ({p} -> {C})")
    return a and b and c and pc([R20, f"({R20}) -> ({p} -> {C})"], R03), "derived; antecedent does not contain z"
def L12():
    x, y = "(ex x. al(a,x,b))", "(ex y. al(b,y,c))"
    s = [pc([R03], f"al(a,r,b) -> (al(b,s,c) -> {C})"),
         bind_ex(f"al(a,r,b) -> (al(b,s,c) -> {C})", "r", f"{x} -> (al(b,s,c) -> {C})"),
         pc([f"{x} -> (al(b,s,c) -> {C})"], f"al(b,s,c) -> ({x} -> {C})"),
         bind_ex(f"al(b,s,c) -> ({x} -> {C})", "s", f"{y} -> ({x} -> {C})"),
         pc([f"{y} -> ({x} -> {C})"], THM)]
    return all(s), "exportation, schema for r, exchange, schema for s, importation: 5 steps checked"
def L13():
    left = op(2, lambda i, j: i)
    ok = true_in(ASS, 2, left) and true_in(EX, 2, left) and true_in(THM, 2, left) and not true_in(KOM, 2, left)
    return ok and all(f()[0] for f in (L06, L07, L08, L09, L10, L11, L12)), "derivation L06-L12 starts from Ass and Ex only; Ass, Ex and theorem hold in a 2-thing model where Kom fails"

# geometry: triangle (3 points, 3 lines) and Fano plane; things are points followed by lines
def plane(lines, np):
    n = np + len(lines)
    return n, {"Pu": {(i,) for i in range(np)}, "Gr": {(i,) for i in range(np, n)},
               "Inc": {(p, np + j) for j, l in enumerate(lines) for p in l}}
TRI = plane([(0, 1), (1, 2), (0, 2)], 3)
FANO = plane([(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5)], 7)
G1 = "all x. all y. (Inc(x,y) -> Pu(x) & Gr(y))"
def g2(p="Pu", q="Pu", v="z", k=""): return f"all x. all y. ({p}(x) & {q}(y) -> ex {v}. ({k}Inc(x,z) & Inc(y,z)))"
def g3(neq="~ x = y & "): return f"all x. all y. all z. all u. ({neq}Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z = u)"
def geo(f): return true_in(f, *TRI) and true_in(f, *FANO)

def L14(): return geo(G1), "true in the triangle and in the Fano plane"
def L15():
    ok = geo(g2(q="Gr", v="x"))
    return ok, f"free variables of the formula as transcribed: {sorted(free(P(g2(q='Gr', v='x'))))}; closed by (z) it is {'true' if ok else 'false'} in triangle and Fano plane; brackets as transcribed do not close"
def L16():
    c = {(p, q, v): geo(g2(p, q, v)) and not free(P(g2(p, q, v))) for p in ("Pu", "Gr") for q in ("Pu", "Gr") for v in "xyz"}
    good = [" ".join(k) for k, x in c.items() if x]
    return good == ["Pu Pu z"], f"12 variants of (first predicate, second predicate, bound letter); true and closed: {good}"
def L17():
    f = "all x. all y. all z. all u. (~ x = y & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z = u"
    try: P(f); return True, "well formed"
    except ValueError as e: return False, "bracket opened before x is never closed: not a formula"
def L18(): return geo(g3()) and not geo(g3("")), "with the closing bracket true in triangle and Fano plane; without x /= y false"
def L19():
    a, b = P(g2()), P(g2(k="Gr(z) & ")); n = d = 0
    for k in (1, 2):
        for pu in itertools.product((0, 1), repeat=k):
            for gr in itertools.product((0, 1), repeat=k):
                for bits in itertools.product((0, 1), repeat=k * k):
                    i = {"Pu": {(j,) for j in range(k) if pu[j]}, "Gr": {(j,) for j in range(k) if gr[j]},
                         "Inc": {t for t, w in zip(itertools.product(range(k), repeat=2), bits) if w}}
                    if true_in(G1, k, i): n += 1; d += true_in(a, k, i) != true_in(b, k, i)
    return d == 0, f"name of the relation does not matter; with Gr(z) or without it the axiom says the same in all {n} structures of 1-2 things with r13"
def L20():
    fs = ["(all x. A(x)) -> A(a)", "A(a) -> ex x. A(x)", "A & ~A", "all x. A(x)", "ex x. ~A(x)", "A(a) | ~A(a)"]
    ok = all(not (taut(delete(f)) and taut(("not", delete(f)))) and delete(("not", P(f))) == ("not", delete(f)) for f in fs)
    return ok and L24()[0], "the image of the negation is the negation of the image; axioms and rules keep the image identical (L24); induction by hand"
def L21():
    a, b = delete("all x. A(x)"), delete("all x. ex y. A(x,y)")
    return a[0] == b[0] == "var" and a != b, f"images are single propositional variables, {show(a)} and {show(b)}, kept different"
def L22(): f = delete("(all x. A(x)) -> A(a)"); return f == ("imp", ("var", "A_1"), ("var", "A_1")) and taut(f), "image is A -> A, identical"
def L23(): return delete("G -> B(a)") == delete("G -> all x. B(x)") and delete("B(a) -> G") == delete("(ex x. B(x)) -> G"), "premiss and conclusion have the same image; same for the schema of (Ex)"
def L24():
    ax = all(taut(delete(f)) for f in ("(all x. A(x)) -> A(a)", "A(a) -> ex x. A(x)"))
    mp = follows(["A", "A -> B"], "B")
    su = all(taut(subst(t, {"A": u, "B": w})) for t in ("A -> A", "A -> (B -> A)", "~(A & B) <-> ~A | ~B") for u in ("A", "~B", "A & C") for w in ("A", "C -> A"))
    weak = taut(delete("(ex x. A(x)) -> all x. A(x)")) and valid_upto("(ex x. A(x)) -> all x. A(x)", 2) is not None
    return ax and L23()[0] and mp and su, f"both axioms, both schemata, detachment, 18 substitutions; the map also passes (Ex)A(x) -> (x)A(x), which fails for 2 things: {weak}"
F7 = "(all x. A(x)) | ~A(a)"
F10 = "(all x. A(x)) | (all x. (~A(x) | B(x))) | (all x. (~A(x) | ~B(x)))"
def L25(): return ident(F7, 1), "one-valued image is a tautology"
def L26():
    r = [counter(g) for g in images(F7, 2)]
    return not ident(F7, 2) and valid_upto(F7, 2) is not None, f"two-valued images for a=1, a=2 false at {r}"
def L27(): return ident(F10, 2) and ident(F10, 1) and valid_upto(F10, 2) is None, "image over 2 (and 1) things is a tautology"
def L28(): return not ident(F10, 3) and valid_upto(F10, 3)[0] == 3, f"false over 3 things at {counter(images(F10, 3)[0])}"
def in_domain(f, k):
    from logic import _structures
    return all(holds(P(f), *s) for s in _structures(P(f), k, 10 ** 6))
def L29():
    fs = [F7, F10, "(ex x. all y. A(x,y)) -> all y. ex x. A(x,y)", "(all y. ex x. A(x,y)) -> ex x. all y. A(x,y)", "(all x. A(x)) -> A(a)", "A(a) -> all x. A(x)", "(ex x. A(x)) -> all x. A(x)"]
    ok = all(ident(f, k) == in_domain(f, k) for f in fs for k in (1, 2))
    return ok, "for 7 test formulas and k = 1, 2 the image is identical exactly when the formula is true in the domain of k things"
F = "(ex x. all y. A(x,y)) -> all y. ex x. A(x,y)"
F8 = "((all y. A(e1,y)) | (all y. A(e2,y))) -> ((ex x. A(x,e1)) & (ex x. A(x,e2)))"
F9 = "(A11 & A12) | (A21 & A22) -> (A11 | A21) & (A12 | A22)"
def L30():
    cand = {}
    for p in itertools.product(("all", "ex"), repeat=4):
        for order in ("xy/yx", "xy/xy", "yx/yx", "yx/xy"):
            l, r = order.split("/")
            f = f"({p[0]} {l[0]}. {p[1]} {l[1]}. A(x,y)) -> {p[2]} {r[0]}. {p[3]} {r[1]}. A(x,y)"
            if expand(P(f), 2, depth=1) == P(F8): cand[f] = 1
    text = None   # what text.md has after the colon
    return text in cand, f"no formula in the text; of 64 prefix forms the outer expansion equals r08 only for: {list(cand)}"
def L31(): return expand(P(F), 2, depth=1) == P(F8), "outer expansion of the formula seen in the ink of r07, sign for sign"
def L32(): return index(expand(P(F8), 2)) == P(F9) == images(F, 2)[0], "expansion of the inner signs, sign for sign"
def L33(): return taut(F9), "tautology (16 assignments); the converse is one: " + str(taut("(A11 | A21) & (A12 | A22) -> (A11 & A12) | (A21 & A22)"))
def L34(): f = "~(all x. A(x)) <-> ex x. ~A(x)"; return valid_upto(f, 4) is None, "no countermodel up to 4 (bar over the sign alone taken as negation of the whole)"
def L35(): return images("~(all x. A(x)) <-> ex x. ~A(x)", 2)[0] == P("~(A1 & A2) <-> ~A1 | ~A2") and taut("~(A1 & A2) <-> ~A1 | ~A2"), "is the image of r11 and a tautology"
def L36(): return valid_upto("(all x. (A | B(x))) <-> A | (all x. B(x))", 4) is None, "no countermodel up to 4"
def L37(): g = "(A | B1) & (A | B2) <-> A | (B1 & B2)"; return images("(all x. (A | B(x))) <-> A | (all x. B(x))", 2)[0] == P(g) and taut(g), "is the image of r13 and a tautology"
def L38(): i = images("(all x. A(x)) -> A(a)", 2); return i[0] == P("A1 & A2 -> A1") and taut(i[0]), "image for a = 1, identical"
def L39(): i = images("(all x. A(x)) -> A(a)", 2); return i[1] == P("A1 & A2 -> A2") and taut(i[1]), "image for a = 2, identical"
def L40():
    ok = follows(["G -> B1", "G -> B2"], "G -> B1 & B2")
    one = follows(["G -> B1"], "G -> B1 & B2")
    return ok, f"follows from the two premisses; from one of them alone: {one}"
def L41():
    a = images("(all x. A(x)) | ~A(a)", 2); return len(a) == 2 and not follows(["G -> B1"], "G -> B1 & B2") and [taut(g) for g in images("A(a) -> A(b)", 2)] == [True, False, False, True], "A(a) -> A(b) becomes identical for 2 of its 4 replacements: every one must be asked, one is not enough"
def L42():
    names = lambda s: set(s.split()); two = {f"{l}{i}" for l in "AB" for i in (1, 2)} | {"A", "B"}
    return names("A B A1 B1 B2") <= two and names("A B A1 A2 B2") <= two, "both lists contain only variables that occur in two-valued images"
def L43(): return delete("~A(a)") == ("not", delete("A(a)")), "sign between the two formulas carries no calculation"

if __name__ == "__main__":
    for name in sorted(k for k in globals() if k[0] == "L" and k[1:].isdigit()):
        try: ok, what = globals()[name]()
        except Exception as e: ok, what = False, f"ERROR {e!r}"
        print(name, "PASS" if ok else "FAIL", what, sep="\t")
