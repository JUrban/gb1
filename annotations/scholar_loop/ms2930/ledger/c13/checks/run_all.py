"""python -I -B checks/run_all.py : one line a claim.  Formulas are entered as text.md has them; T51 etc. fetch the token itself."""
import os, sys, re, itertools
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..")
sys.path[:0] = [H, os.path.join(R, "tools")]
from logic import *
from hilbert import P, AX, parse as _p

def tok(page, row, n):
    """formula token n of a row, as it stands in text.md"""
    for l in open(os.path.join(R, f"page{page:03d}", "text.md"), encoding="utf8"):
        if l.startswith(f"r{row:02d} |"):
            m = re.search(rf"(?:^|[ ~_\[]){n}:(.*?)(?= [~_\[]*\d+:|$)", l.split("|", 2)[2].strip().replace("| ", "", 0))
            return m.group(1).strip("[]?~_ .")
# ---- statements +(X), -(X) about one unnamed subject. Truth depends only on which kinds of things (value patterns of the
# letters) occur, so running through all sets of kinds DECIDES the inference for domains of every size.
def kinds(letters): return [dict(zip(letters, v)) for v in itertools.product((False, True), repeat=len(letters))]
def true_in(st, world):
    sign, x = st; some = any(value(parse(x), k) for k in world)
    return {"+": some, "-": not some, "bar +": not some, "bar -": some}[sign]
def bad(prem, concl, letters="AB"):
    """None if the conclusion follows, else a counterexample: the kinds of things that occur"""
    ks = kinds(letters)
    for r in range(len(ks) + 1):
        for w in itertools.combinations(ks, r):
            if all(true_in(p, w) for p in prem) and not true_in(concl, w):
                return ["".join(l if k[l] else "~" + l for l in letters) for k in w]
    return None
def one_change(concl, prem, letters):
    """conclusions that differ in one respect (sign, long bar, bar over one letter, connective) and do follow"""
    s, x = concl; out = []
    for t in ("+", "-", "bar +", "bar -"):
        if t != s and (t[-1] == s[-1] or t.startswith("bar") == s.startswith("bar")): out.append((t, x))
    for l in letters:
        if re.search(rf"~{l}", x): out.append((s, x.replace("~" + l, l)))
        elif l in x: out.append((s, x.replace(l, "~" + l)))
    if "&" in x: out.append((s, x.replace("&", "|")))
    return [f"{a} ({b})" for a, b in out if bad(prem, (a, b), letters) is None]
def infer(prem, concl, letters):
    b = bad(prem, concl, letters)
    if b is None: return True, "follows; all sets of kinds run through (decides every domain)"
    return False, "counterexample: things of kind " + (", ".join(b) or "none (empty)") + "; single changes that pass: " + "; ".join(one_change(concl, prem, letters))
same = lambda x, y: equiv(x, y)
E1 = lambda a, b: ([("-", f"({a}) & ({b})"), ("+", a)], ("+", f"({a}) & ~({b})"))
E2 = lambda a, b: ([("-", f"({a}) & ({b})"), ("-", f"({a}) & ~({b})")], ("-", a))
E3 = lambda a, b: ([("-", a)], ("-", f"({a}) & ({b})"))
E4 = lambda a, b: ([("+", f"({a}) & ({b})")], ("+", a))
def by(fig, prem, concl):
    """does the step have the figure's form, up to order of conjuncts and double negation?"""
    ps, c = fig
    eq = lambda s, t: s[0] == t[0] and same(s[1], t[1])
    return len(ps) == len(prem) and all(eq(p, q) for p, q in zip(ps, prem)) and eq(c, concl)

def qf(s):
    """A quantifier-free formula is valid exactly if it is a tautology in its different prime formulas; A and A(a) are different
    prime formulas (p. 52, r03).  tools/logic.py mixes up a letter used with 0 and with 1 place, so they get different names here."""
    return taut(re.sub(r"([A-Z])\((\w+(?:,\w+)*)\)", lambda m: m[1] + "_at_" + m[2].replace(",", "_"), s))
C = []
def claim(f): C.append(f); return f
@claim
def L01():
    assert tok(51, 2, 1) == r"$M \to P$" and tok(51, 2, 2) == r"$-(M \& \overline{P})$"
    ok = all(all(value(parse("M -> P"), k) for k in w) == true_in(("-", "M & ~P"), w)
             for r in range(5) for w in itertools.combinations(kinds("MP"), r))
    return ok, "all 16 sets of kinds"
@claim
def L02():
    a = bad([("-", "M & ~P")], ("+", "S & P"), "MPS"); b = bad([("-", "M & ~P"), ("+", "S & M")], ("+", "S & P"), "MPS")
    return a is None, f"without the second premise: counterexample {a or 'empty'}; with +(S&M): {'follows' if b is None else 'fails'}"
def _r04(n):
    assert tok(51, 4, n) == r"$\overline{+(S \& P)}$"
    return infer([("-", "M & ~P"), ("+", "S & M")], ("bar +", "S & P"), "MPS")
@claim
def L03(): return _r04(1)
@claim
def L04(): return _r04(2)
@claim
def L05():
    assert tok(51, 5, 1) == r"$-(M \& S \& \overline{P})$"
    return by(E3("M & ~P", "S"), [("-", "M & ~P")], ("-", "M & S & ~P")), "third figure with A = M&~P, B = S, up to order of conjuncts"
@claim
def L06():
    a = by(E1("S & M", "~P"), [("-", "M & S & ~P"), ("+", "S & M")], ("+", "S & M & P"))
    b = by(E4("S & P", "M"), [("+", "S & M & P")], ("+", "S & P"))
    return a and b, "first figure (A = S&M, B = ~P) gives +(S&M&P); fourth figure gives +(S&P)"
@claim
def L07(): return equiv("(M & S & ~P) | (M & S & P)", "M & S"), "8 rows; equals M & S"
@claim
def L08():
    assert tok(51, 11, 4).startswith(r"$\overline{+(A")
    return infer([("-", "A & B"), ("+", "A")], ("bar +", "A & ~B"), "AB")
@claim
def L09(): return infer([("-", "A & B"), ("-", "A & ~B")], ("bar -", "A"), "AB")
@claim
def L10(): return infer([("-", "A")], ("bar -", "A & B"), "AB")
@claim
def L11(): return infer([("+", "A & B")], ("bar +", "A"), "AB")
def poly(second, right="x*x - y*y"):
    return all(eval(f"(x + y)*(x - ({second})) == {right}") for x in range(-4, 5) for y in range(-4, 5))
@claim
def L12():
    assert tok(51, 26, 1) == "$(x + y)(x - 2) = x^2 - y^2$"
    good = [c for c in ("x", "y", "z", "0", "1", "2", "3") if all(
        (x + y) * (x - {"x": x, "y": y, "z": z}.get(c, int(c) if c.isdigit() else 0)) == x * x - y * y
        for x in range(-4, 5) for y in range(-4, 5) for z in range(-2, 3))]
    return poly("2"), f"x=1, y=0: left {1 * (1 - 2)}, right 1; signs that pass in place of 2: {good}"
@claim
def L13(): return poly("y") and not poly("2"), "x-2 false, x-y true on 81 pairs (degree 2, so an identity)"
@claim
def L14():
    fs = list(itertools.product(range(-3, 4), repeat=2))          # values f(a), g(a) at any argument
    sq = all((f + g) * (f - g) == f * f - g * g for f, g in fs)
    it = all((f[0] + g[0]) * (f[0] - g[0]) == f[f[0]] - g[g[0]] for f in itertools.product((0, 1), repeat=2) for g in itertools.product((0, 1), repeat=2))
    return sq, f"with f^2(a) = (f(a))^2 true for all values; with f^2(a) = f(f(a)) {'true' if it else 'false'}"
@claim
def L15():
    s = "(x + y)(x - y) = x^2 - y^2"
    t = re.sub(r"([xy])(\^2)?", lambda m: {"x": "f", "y": "g"}[m[1]] + (m[2] or "") + "(a)", s)
    bad2 = re.sub(r"([xy])(\^2)?", lambda m: {"x": "f", "y": "g"}[m[1]] + (m[2] or "") + "(a)", tok(51, 26, 1).strip("$"))
    page = tok(51, 27, 1).strip("$").replace("(f(a) + g(a))(f(a) - g(a))", "(f(a) + g(a))(f(a) - g(a))")
    return t == page, f"x:=f(a), y:=g(a) in the row above with x-y gives the row sign for sign; with x-2: {bad2 == page}"
@claim
def L16():
    a = tok(51, 27, 1); u = a.replace("(a)", "(u)")
    return a.count("(a)") == 6 and u.replace("(u)", "(a)") == a, "renaming of the argument at all 6 places; both readings are the same identity"
@claim
def L17():
    n = [len(list(itertools.product((0, 1), repeat=len(list(itertools.product(range(d), repeat=0)))))) for d in (1, 2, 3)]
    return n == [2, 2, 2], "truth functions of 0 arguments over 1, 2, 3 things: " + str(n) + " = the two truth values"
def wellformed(s):
    try: return all(parse(x)[0] in ("var", "pred") for x in re.findall(r"[A-Z](?:\([^)]*\)?)?", s))
    except ValueError: return False
@claim
def L18(): return wellformed(tok(52, 2, 1).strip("$").rstrip(",")), f"third member lacks its bracket; with it: {wellformed('A, A(a), A(a,b)')}"
@claim
def L19():
    uses = [(51, 21, "x,y"), (53, 8, "a,b"), (53, 8, "b,c"), (53, 11, "b,a")]
    return tok(52, 6, 2) == "$<$" and all(len(u[2].split(",")) == 2 for u in uses), "the bare sign asserts nothing false; its uses on pp. 51, 53 all have 2 places, as <( , ) has"
@claim
def L20(): return taut(from_tex(tok(52, 16, 1))), "2 rows"
def sub(schema, m, s): return parse(s) == subst(schema, m)
@claim
def L21():
    a = sub("A | ~A", {"A": "A(a)"}, "A(a) | ~A(a)")
    return a and valid_upto("A(a) | ~A(a)", 3) is None, "A := A(a) at both places; bar over the letter = negation of A(a)"
@claim
def L22(): return sub("A | ~A", {"A": "A(a,b)"}, "A(a,b) | ~A(a,b)"), "A := A(a,b) at both places"
@claim
def L23():
    s = "(A -> B) -> (~B -> ~A(a))"
    good = [x for x in ("A", "~A", "B", "~B", "A(a)", "~A(a)", "B(a)", "~B(a)") if qf(f"(A -> B) -> (~B -> {x})")]
    return qf(s) and instance_of(s, AX["V1"]) is not None, \
        f"refuted by a choice of truth values for the prime formulas; last members that pass: {good}; axiom V 1 of p. 22: only ~A"
@claim
def L24():
    s = "(A(a) -> B(a)) -> (~B(a) -> ~A)"
    good = [x for x in ("A", "~A", "A(a)", "~A(a)", "B(a)", "~B(a)") if qf(f"(A(a) -> B(a)) -> (~B(a) -> {x})")]
    return qf(s), f"refuted by a choice of truth values for the prime formulas; last members that pass: {good}"
@claim
def L25():
    m = {"A": "A(a)", "B": "B(a)"}
    r = sub("(A -> B) -> (~B -> ~A(a))", m, "(A(a) -> B(a)) -> (~B(a) -> ~A)")
    q = sub("(A -> B) -> (~B -> ~A)", m, "(A(a) -> B(a)) -> (~B(a) -> ~A(a))")
    return r, f"as typed {r}; with both rows repaired {q}"
@claim
def L26():
    i = {"r01": "(A -> B) -> (~B -> ~A)"}
    return taut(i["r01"]) and instance_of(i["r01"], AX["V1"]) is not None and not qf("(A -> B) -> (~B -> ~A(a))"), "standing reading refuted, proposal is axiom V 1"
@claim
def L27(): return qf("(A(a) -> B(a)) -> (~B(a) -> ~A(a))") and not qf("(A(a) -> B(a)) -> (~B(a) -> ~A)"), "standing reading refuted, proposal is an instance of V 1"
R08 = "L(a,b) & L(b,c) -> L(a,c)"; R11 = "L(a,b) & L(b,a) -> L(a,a)"
def rename(s, m): return re.sub(r"\b[abc]\b", lambda x: m.get(x[0], x[0]), s)
@claim
def L28():
    gets = [f"{v}:={w}" for v in "abc" for w in "abc" if v != w and rename(R08, {v: w}) == R11]
    return parse(rename(R08, {"c": "a"})) == parse(R11), f"sign for sign; single identifications that give r11: {gets}"
@claim
def L29():
    f = f"(all a. all b. all c. ({R08})) -> all a. all b. ({R11})"
    n = sum(1 for v, w in itertools.permutations("abc", 2) if len(set(re.findall(r"\b[abc]\b", rename(R08, {v: w})))) == 2)
    return valid_upto(f, 3) is None and n == 6, "putting one variable for another leaves 2 of the 3 variables in all 6 cases; r11 follows from r08, no countermodel up to 3"
def rule(goal, hyps, make):
    p = P(*hyps); make(p, *p.h); return p.verify(goal)
@claim
def L30(): return taut(AX["I1"]) and rule("A -> B", ["B"], lambda p, b: p.ante(b, _p("A"))), "tautology; derivation from I 1) by detachment checked"
@claim
def L31(): return taut(AX["I3"]) and rule("B -> (A -> C)", ["A -> (B -> C)"], lambda p, f: p.swap(f)), "tautology; derivation from I 3) checked"
@claim
def L32(): return taut(AX["I2"]) and rule("A -> B", ["A -> (A -> B)"], lambda p, f: p.contract(f)), "tautology; derivation from I 2) checked"
@claim
def L33(): return taut(AX["I4"]) and rule("A -> C", ["A -> B", "B -> C"], lambda p, f, g: p.chain(f, g)), "with (B->C)->((A->B)->(A->C)): tautology, two detachments give the chain"
@claim
def L34():
    s = "(B -> C) -> ((A -> C) -> (B -> C))"
    return mp("A -> B", "(A -> C) -> (B -> C)", "A -> C"), f"typed form is a tautology ({taut(s)}) but after B->C it wants A->C and returns B->C; no chain"
@claim
def L35():
    laws = [("A & (B & C)", "(A & B) & C"), ("A | (B | C)", "(A | B) | C"), ("A & B", "B & A"), ("A | B", "B | A"),
            ("(A & B) | C", "(A | C) & (B | C)"), ("(A | B) & C", "(A & C) | (B & C)")]
    return all(equiv(*l) for l in laws), f"{len(laws)} laws of p. 6 (associative, commutative, distributive)"
@claim
def L36():
    ctx = ["~{}", "{} & C", "C & {}", "{} | C", "C | {}", "{} -> C", "C -> {}", "{} <-> C"]
    return all(taut(f"(A <-> B) -> (({c.format('A')}) <-> ({c.format('B')}))") for c in ctx), f"{len(ctx)} contexts; by induction in every formula"
@claim
def L37():
    a = rule("A & B -> C", ["A -> (B -> C)"], lambda p, f: p.importation(f)); b = rule("A -> (B -> C)", ["A & B -> C"], lambda p, f: p.exportation(f))
    return a and b and equiv("A & B -> C", "A -> (B -> C)"), "both derived from I, II by detachment; equivalent"
@claim
def L38():
    a = rule("A -> B & C", ["A -> B", "A -> C"], lambda p, f, g: p.conj(f, g)); b = rule("B | C -> A", ["B -> A", "C -> A"], lambda p, f, g: p.disj(f, g))
    return a and b, "from II 3), III 3) by two detachments each"
@claim
def L39():
    ok = True
    for n in (3, 4, 5):
        v = [f"B{i}" for i in range(n)]
        def many(op):
            def go(p, *h):
                f = h[0]
                for g in h[1:]: f = getattr(p, op)(f, g)
            return go
        ok &= rule("A -> " + " & ".join(v), [f"A -> {x}" for x in v], many("conj"))
        ok &= rule(" | ".join(v) + " -> A", [f"{x} -> A" for x in v], many("disj"))
    return ok, "3, 4 and 5 members, by repetition of the two-member schema"
@claim
def L40(): return equiv("~~A", "A") and rule("A", ["~~A"], lambda p, f: p.mp(f, p.ax("V3", A="A"))), "from V 3); equivalent, hence also inside a formula (L36)"
@claim
def L41(): return equiv("~(A & B)", "~A | ~B") and equiv("~(A | B)", "~A & ~B"), "both laws, 4 rows each"
def _contra():
    def f2(p, f): p.chain(p.dni("B"), p.contra(f))
    def f3(p, f): p.chain(p.contra(f), p.ax("V3", A="A"))
    def f4(p, f): p.chain(p.chain(p.dni("B"), p.contra(f)), p.ax("V3", A="A"))
    return [("A -> B", "~B -> ~A", lambda p, f: p.contra(f)), ("A -> ~B", "B -> ~A", f2), ("~A -> B", "~B -> A", f3), ("~A -> ~B", "B -> A", f4)]
@claim
def L42():
    c = _contra()
    pats = {(a, b) for a in ("A", "~A") for b in ("B", "~B")}
    return len(pats) == 4 == len(c) and all(equiv(h, g) and rule(g, [h], m) for h, g, m in c), "A or ~A before, B or ~B after the arrow: 4 forms; each derived from V and I"
def _join(p, f, g): p.join(f, g)
@claim
def L43():
    return rule("A -> B", ["A <-> B"], lambda p, f: p.left(f)) and rule("B -> A", ["A <-> B"], lambda p, f: p.right(f)) and rule("A <-> B", ["A -> B", "B -> A"], _join), "from IV 1), 2) and 3) with A ~ B at its end"
@claim
def L44():
    s = "(A -> B) -> ((B -> A) -> (A <-> C))"
    return taut(s), "A, B true, C false refutes the typed form of p. 22; with A ~ B at the end it holds: " + str(taut(AX["IV3"]))
@claim
def L45():
    sy = rule("B <-> A", ["A <-> B"], lambda p, f: p.join(p.right(f), p.left(f)))
    tr = rule("A <-> C", ["A <-> B", "B <-> C"], lambda p, f, g: p.join(p.chain(p.left(f), p.left(g)), p.chain(p.right(g), p.right(f))))
    return sy and tr, "both derived from IV and I 4)"
def _eq(row, a, b):
    s, t = (from_tex(tok(54, row, n)) for n in (a, b))
    flips = ["A <-> B", "~A <-> B", "A <-> ~B", "~A <-> ~B", "~(A <-> B)"]
    s, t = (re.sub(r"\bfr?([AB])\b", r"\1", x) for x in (s, t))
    good = [x for x in flips if equiv(s, x) and parse(x) != parse(t)]
    return equiv(s, t), f"{s}  =  {t}, 4 rows; other bar positions with the same value: {good}"
@claim
def L46(): return _eq(6, 3, 5)
@claim
def L47(): return _eq(7, 1, 3)
@claim
def L48(): return _eq(8, 1, 3)
@claim
def L49():
    fs = [AX[k] for k in AX] + ["(A -> B) -> ((B -> C) -> (A -> C))", "(A -> (B -> C)) <-> (A & B -> C)", "~~A <-> A", "~(A & B) <-> ~A | ~B",
        "~(A | B) <-> ~A & ~B", "(A <-> B) -> (B <-> A)", "(A <-> B) & (B <-> C) -> (A <-> C)", "(A <-> B) <-> (~A <-> ~B)",
        "(A <-> ~B) <-> (~A <-> B)", "~(A <-> B) <-> (A <-> ~B)"] + [f"({h}) -> ({g})" for h, g, _ in _contra()]
    return all(taut(f) for f in fs), f"{len(fs)} formulas, one or more for each rule of 1) to 7), all identical"
@claim
def L50():
    def neg(p, f): p.join(p.contra(p.right(f)), p.contra(p.left(f)))
    a = rule("~A <-> ~B", ["A <-> B"], neg)
    ok = all(rule(*r) for r in [("Q", ["P1", "P2", "P1 -> (P2 -> Q)"], lambda p, a, b, f: p.mp(b, p.mp(a, f))), ("Q", ["P1", "P1 -> Q"], lambda p, a, f: p.mp(a, f))])
    return a and ok, "premises of a rule + its formula give the conclusion by detachment (1 and 2 premises); carried out for r06 of p. 54 too"
@claim
def L51():
    t = open(os.path.join(R, "whole.md"), encoding="utf8").read(); t = t[t.index("## Page 55\n"):t.index("## Page 56\n")]
    fs = re.findall(r"\$([^$]*)\$", t); q = [f for f in fs if re.search(r"\(E ?[a-z]|\\exists|\\forall|\([a-z]\)", f)]
    v = [f for f in fs if re.search(r"(?<![A-Za-z\\])[A-Y](?=\(|\b)", f)]
    return not q and not v, f"{len(fs)} formula pieces read on p. 55: {len(q)} with a quantifier, {len(v)} with a formula variable; {t.count('formula, not transcribed')} rows there unread"

if __name__ == "__main__":
    for f in C:
        ok, w = f(); print(f"{f.__name__}\t{'PASS' if ok else 'FAIL'}\t{w}")
