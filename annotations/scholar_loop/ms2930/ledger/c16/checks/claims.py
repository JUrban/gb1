"""Claims of pages 63, 65, 66, 67.  C(...) registers one claim; the function returns (ok, what was computed).
Propositional formulas are taken from text.md by program (tok), so they are checked as read.
Predicate formulas: a hole r (his neutral variable) marks the argument place: B(a) is B[r:=a]."""
import sys, os, re, random, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import *
P = parse
CL = []


def C(page, place, kind, says, given, repair="-", ink="-", status="holds as read", earlier="-", note="-"):
    def deco(fn):
        CL.append(dict(page=page, place=place, kind=kind, says=says, given=given, repair=repair, ink=ink,
                       status=status, earlier=earlier, note=note, fn=fn)); return fn
    return deco


def tok(page, ref):
    row, n = ref.split("."); n = int(n)
    for l in open(os.path.join(ROOT, f"page{page}", "text.md"), encoding="utf-8"):
        if l.startswith(row + " |"):
            m = re.search(rf"(?:^| ){n}:(.*?)(?= {n + 1}:|$)", l.rstrip("\n").split("|", 2)[2])
            return m.group(1)


def rd(page, ref):
    """the token as read, in the checker's syntax"""
    t = tok(page, ref); s = from_tex(t.rstrip(". ,").replace("\\,", " "))
    if s is None:
        raise ValueError(f"{ref}: {t}")
    return s


# ---------- syntax of predicate formulas ----------
def names(f, bound=()):
    """(free, bound) letters of f"""
    k = f[0]
    if k == "pred": return set(f[2]) - set(bound), set()
    if k == "eq": return set(f[1:]) - set(bound), set()
    if k == "var": return set(), set()
    if k in ("all", "ex"):
        a, b = names(f[2], bound + (f[1],)); return a, b | {f[1]}
    a, b = set(), set()
    for g in f[1:]:
        c, d = names(g, bound); a |= c; b |= d
    return a, b


def letters(f):
    a, b = names(f); return a | b


def sb(f, m):
    """put letters for FREE letters"""
    k = f[0]
    if k == "pred": return ("pred", f[1], tuple(m.get(t, t) for t in f[2]))
    if k == "eq": return ("eq",) + tuple(m.get(t, t) for t in f[1:])
    if k == "var": return f
    if k in ("all", "ex"): return (k, f[1], sb(f[2], {u: v for u, v in m.items() if u != f[1]}))
    return (k,) + tuple(sb(g, m) for g in f[1:])


def swap(f, u, v):
    """exchange the letters u and v everywhere (renaming of the bound variables)"""
    w = {u: v, v: u}; k = f[0]
    if k == "pred": return ("pred", f[1], tuple(w.get(t, t) for t in f[2]))
    if k == "eq": return ("eq",) + tuple(w.get(t, t) for t in f[1:])
    if k == "var": return f
    if k in ("all", "ex"): return (k, w.get(f[1], f[1]), swap(f[2], u, v))
    return (k,) + tuple(swap(g, u, v) for g in f[1:])


BOUND = set("xyz")


def wf(f, inside=()):
    """is it a formula: letters x, y, z only bound, and no quantifier with a letter already bound around it (63.r21)"""
    k = f[0]
    if k in ("all", "ex"): return f[1] not in inside and wf(f[2], inside + (f[1],))
    if k == "pred": return all(t not in BOUND or t in inside for t in f[2])
    if k == "eq": return all(t not in BOUND or t in inside for t in f[1:])
    if k == "var": return True
    return all(wf(g, inside) for g in f[1:])


def gen(rng, depth, free):
    """a random formula, built as 63.r17-r21 says"""
    c = rng.random()
    if depth == 0 or c < .15:
        return ("pred", "P", (rng.choice(free),)) if rng.random() < .4 else ("pred", "R", (rng.choice(free), rng.choice(free)))
    if c < .55:
        b = gen(rng, depth - 1, free + ["h", "h"]); av = sorted(BOUND - letters(b))
        if av and "h" in letters(b): return (rng.choice(("all", "ex")), v := rng.choice(av), sb(b, {"h": v}))
        return sb(b, {"h": free[0]})
    if c < .68: return ("not", gen(rng, depth - 1, free))
    return (rng.choice(("imp", "and", "or")), gen(rng, depth - 1, free), gen(rng, depth - 1, free))


def structs(n):
    d = list(range(n)); T = list(itertools.product(d, repeat=2))
    for p in itertools.product((0, 1), repeat=n):
        for r in itertools.product((0, 1), repeat=len(T)):
            yield d, {"P": {(i,) for i in d if p[i]}, "R": {t for t, b in zip(T, r) if b}}


ST = [s for n in (1, 2) for s in structs(n)]


def clos(f, s):
    fr = sorted(names(f)[0])
    return all(holds(f, s[0], s[1], dict(zip(fr, e))) for e in itertools.product(s[0], repeat=len(fr)))


def broken(prem, concl):
    """a structure where the premise holds for all values of its free variables and the conclusion does not, or None"""
    return next((s for s in ST if clos(prem, s) and not clos(concl, s)), None)


def samples(n, seed, freeA, freeB, okB=lambda b: True, depth=3):
    rng = random.Random(seed); out = []
    while len(out) < n:
        A = gen(rng, 2, list(freeA)); B = gen(rng, depth, list(freeB) + ["r", "r"])
        if "r" in names(B)[0] and wf(A) and okB(B): out.append((A, B))
    return out


imp = lambda a, b: ("imp", a, b)
B_ = lambda B, t: sb(B, {"r": t})
Q = lambda k, v, B: (k, v, sb(B, {"r": v}))
nox = lambda B: "x" not in letters(B)
N = 300


def rule(prem, concl, sm):
    bad = 0; some = 0
    for A, B in sm:
        p, c = prem(A, B), concl(A, B); assert wf(p) and wf(c), show(c)
        some += any(clos(p, s) for s in ST); bad += broken(p, c) is not None
    return bad == 0, f"{len(sm)} random cases, {len(ST)} structures of 1-2 things: {bad} violations ({some} premises satisfiable)"


def refute(p, c):
    s = broken(P(p), P(c)); return s is not None, f"from {p} not to {c}: counterexample with {len(s[0])} things" if s else "no counterexample"


def eqv(page, l, r):
    a, b = rd(page, l), rd(page, r); return equiv(a, b), f"[{a}] <-> [{b}] identical: {equiv(a, b)}"


# ================= page 63 =================
@C("063", "r04.1, r05.2", "step", "Schema: from A and A -> B one infers what stands under the line.", "premises A, A -> B; conclusion: the formula under the line in r05.2 as read", "r05.2: \\underline{A -> B} with nothing below -> A -> B over the line, B under it", "shown 98", "holds with a change the ink shows", "-", "as read the schema has no conclusion; the first reader names the B in argument.md S3 but entered no change")
def _():
    t = tok("063", "r05.2"); u = re.search(r"underline\{(.*)\}(.*)\$", t); rest = u.group(2).strip()
    return bool(rest), f"under the line as read: {rest or 'nothing'}; with B follows={follows(['A','A -> B'],'B')}, B is the only one of A,B,~A,~B new and following"


@C("063", "r07.1", "axiom", "Both initial formulas for the all-sign and the being-sign are valid.", "(all x. A(x)) -> A(a);  A(a) -> ex x. A(x)")
def _():
    r = [valid_upto(f, 4) for f in ("(all x. A(x)) -> A(a)", "A(a) -> ex x. A(x)")]; return r == [None, None], "no countermodel up to 4"


@C("063", "r08.2-r09.1", "step", "The two schemata lead from a formula with free a to the quantified formula; r10 demands a in the first formula.", "first formulas A -> B(x), B(x) -> A as read: are they formulas by r21 (x only bound), and does a occur in them?", "r08.2: B(x) twice -> B(a) twice", "shown 98", "holds with a change the ink shows", "required", "the reading is computed in the next line; closed loop with tail in both brackets, crosses only in r09")
def _():
    a, b = P("P(d) -> Q(x)"), P("Q(x) -> P(d)"); ok = wf(a) and wf(b) and "a" in letters(a)
    return ok, f"formula by r21: {wf(a)}, {wf(b)}; a occurs in it: {'a' in letters(a)}; with a for x: {wf(P('P(d) -> Q(a)'))}"


@C("063", "r08.2", "reading", "Proposal: the upper line has B(a) in both schemata.", "text: B(x) not a formula; proposal: rule applied to random A, B with a only at the marked place", "-", "shown 98", "holds as read", "required", "first and asked (both readers, 98 and 97): same proposal; standing reading fails in the line before")
def _():
    sm = samples(N, 1, "d", "d", nox)
    x = rule(lambda A, B: imp(A, B_(B, "a")), lambda A, B: imp(A, Q("all", "x", B)), sm)
    y = rule(lambda A, B: imp(B_(B, "a"), A), lambda A, B: imp(Q("ex", "x", B), A), sm)
    return x[0] and y[0], "all-schema: " + x[1] + "; being-schema: " + str(y[0])


@C("063", "r10-r11", "other", "Condition: a may occur in the first formula only at the marked place (or places).", "the schemata with a also in A, and with a also elsewhere in B: counterexamples wanted; two marked places: rule sound", note="so the condition cannot be dropped in either form; the plural insertion (r11) is harmless: the samples have several marked places")
def _():
    r = [refute("P(a) -> P(a)", "P(a) -> all x. P(x)"), refute("P(a) -> P(a)", "(ex x. P(x)) -> P(a)"),
         refute("P(d) | ~P(d) -> (P(a) -> P(a))", "P(d) | ~P(d) -> all x. (P(x) -> P(a))"),
         refute("(P(a) & ~P(a)) -> P(d)", "(ex x. (P(x) & ~P(a))) -> P(d)")]
    two = [b for a, b in samples(N, 1, "d", "d", nox) if show(b).replace(" ", "").count("r") >= 2]
    return all(x[0] for x in r) and len(two) > 20, "4 of 4 violations of the condition give a false conclusion in 2 things; rule sound with 2 or more marked places"


@C("063", "r10, r21", "other", "The condition of r10 names only a; that x must not occur in B(a) is not said there.", "A -> B(a) with x bound in B(a), schema applied: is the result a formula by r21, and is it sound?", note="r21 supplies the condition: the conclusion would not be a formula; page 67 r06 says it outright.  A gap in r10, not an error")
def _():
    p, c = P("P(d) | ~P(d) -> (ex x. ~R(a,x)) | ~ex y. ~R(a,y)"), P("P(d) | ~P(d) -> all x. ((ex x. ~R(x,x)) | ~ex y. ~R(x,y))")
    return (not wf(c)) and broken(p, c) is not None, "the conclusion is no formula by r21; read all the same it fails in 2 things"


@C("063", "r13", "step", "For a free individual variable another free variable may be put.", "random formula F(a) with F(b), F(d): premise true for all values, result too", note="proper names: a fixed value is a special case")
def _():
    rng = random.Random(3); fs = [gen(rng, 3, ["a", "b", "d"]) for _ in range(N)]
    return all(broken(f, sb(f, {"a": t})) is None for f in fs for t in "bd"), f"{N} random formulas, 2 substitutions each: 0 violations"


def putpred(f, name, C_):
    """for name(t) put C_[r:=t]"""
    k = f[0]
    if k == "pred": return sb(C_, {"r": f[2][0]}) if f[1] == name else f
    if k in ("all", "ex"): return (k, f[1], putpred(f[2], name, C_))
    if k in ("var", "eq"): return f
    return (k,) + tuple(putpred(g, name, C_) for g in f[1:])


@C("063", "r14-r15", "step", "For a formula variable a formula with the marked arguments may be put.", "A(r) := C(r), C random without x, in the two initial formulas of r07: result valid", note="with x in C the result can fail or be no formula; r14 does not say so (as r10, by r21)")
def _():
    ok = 0; cs = [b for a, b in samples(N, 4, "d", "ad", nox)]
    for b in cs:
        ok += all(clos(putpred(P(f), "A", b), s) for f in ("(all x. A(x)) -> A(a)", "A(a) -> ex x. A(x)") for s in ST)
    return ok == N, f"{ok} of {N} random substitutions valid in all structures of 1-2 things"


@C("063", "r21", "other", "If A(a) is a formula without x, then (x)A(x) and (Ex)A(x) are formulas.", "wf of the quantified formula for random A without x; and for A with x", note="the restriction is needed: with x in A(a) one gets a double binding")
def _():
    sm = samples(N, 5, "d", "d"); w = [wf(Q("all", "x", B)) and wf(Q("ex", "x", B)) for A, B in sm if nox(B)]
    v = [wf(Q("all", "x", B)) for A, B in sm if not nox(B)]
    return all(w) and not all(v), f"without x: {sum(w)} of {len(w)} formulas; with x: {len(v) - sum(v)} of {len(v)} are not"


@C("063", "r16", "other", "An exact account of substitution introduces a neutral variable.", "-", status="not checkable", note="a remark on method; the checks here use exactly such a variable (r)")
def _(): return None, "remark on method"


# ================= page 65 =================
@C("065", "r04.4", "equivalence", "Laws of computation for & and v allow replacement.", "commutative, associative, two distributive, idempotent, absorption laws", note="the page names the laws and writes out only A & A; the list is mine")
def _():
    L = [("A&B", "B&A"), ("A|B", "B|A"), ("A&(B&C)", "(A&B)&C"), ("A|(B|C)", "(A|B)|C"), ("A&(B|C)", "(A&B)|(A&C)"), ("A|(B&C)", "(A|B)&(A|C)"), ("A|A", "A"), ("A&(A|B)", "A"), ("A|(A&B)", "A")]
    return all(equiv(*x) for x in L), f"{len(L)} equivalences identical"


@C("065", "r04.5, r04.8", "equivalence", "A & A is replaceable by A.", "A & A <-> A")
def _(): return eqv("065", "r04.5", "r04.8")


@C("065", "r05.4", "equivalence", "The negations of A & B and of A v B can be replaced (de Morgan).", "~(A & B) <-> ~A | ~B;  ~(A | B) <-> ~A & ~B", note="the replacing formulas are not written on the page")
def _(): return equiv("~(A&B)", "~A|~B") and equiv("~(A|B)", "~A&~B"), "both identical"


@C("065", "r05.5, r05.8", "equivalence", "Double negation of A is replaceable by A.", "~~A <-> A")
def _(): return eqv("065", "r05.5", "r05.8")


@C("065", "r06", "equivalence", "Exchange of the antecedents, importation, exportation.", "(A->(B->C)) <-> (B->(A->C));  (A->(B->C)) <-> (A&B->C)", note="as r06.3-6 stand; the first reader's plural (von Vordergliedern) does not change the claim. Exchange of antecedent and consequent, the other sense, is refuted")
def _(): return equiv("A->(B->C)", "B->(A->C)") and equiv("A->(B->C)", "A&B->C") and not equiv("A->B", "B->A"), "both identical; A->B, B->A not equivalent"


for ref, says in (("r07.3 r07.5", "A -> (A -> B) by A -> B."), ("r08.3 r08.5", "A -> (B & C) by (A -> B) & (A -> C)."),
                  ("r09.2 r09.4", "A -> (B v C) by (A -> B) v (A -> C)."), ("r10.2 r10.4", "A v B -> C by (A -> C) & (B -> C)."),
                  ("r11.4 r11.6", "A -> B by not-A v B."), ("r13.2 r13.4", "A ~ B by (A -> B) & (B -> A).")):
    u, v = ref.split()
    C("065", f"{u}, {v}", "equivalence", "Replacement of " + says, f"{u} <-> {v} (from text.md)",
      note={"r10.2": "with v in the replacing formula it would fail (computed)"}.get(u, "-"))(
        lambda u=u, v=v: (eqv("065", u, v)[0] and (u != "r10.2" or not equiv("A|B->C", "(A->C)|(B->C)")), eqv("065", u, v)[1]))

R14 = r"$(\overline{\frA} \lor \frB) \& (\overline{\frB} \lor \frA)$"


@C("065", "r13.2, r14.3", "equivalence", "A ~ B may also be replaced by (not-A v B) & (not-B v A).", "A <-> B against r14.3 as read", "r14.3: last closing bracket missing -> added", "shown 98", "holds with a change the ink shows", "-", "as read not a formula (three brackets open, two close)")
def _():
    s = tok("065", "r14.3"); bal = s.count("(") == s.count(")")
    if bal: return eqv("065", "r13.2", "r14.3")
    return False, f"brackets {s.count('(')} open, {s.count(')')} closed; with the bracket equivalent: {equiv('fA <-> fB', from_tex(R14))}"


@C("065", "r14.3", "reading", "Proposal: closing bracket at the end of the line, bars over the first A and second B only.", "A <-> B against (~A | B) & (~B | A); the other 15 ways of placing bars tried too", "-", "shown 98", "holds as read", "required", "first; the standing reading is no formula, and the calculation leaves two placings of the bars, of which the ink shows this one")
def _():
    ok = [b for b in itertools.product(("", "~"), repeat=4) if equiv("A <-> B", "(%sA|%sB)&(%sB|%sA)" % b)]
    return equiv("fA<->fB", from_tex(R14)), f"equivalent; of 16 placings of bars {len(ok)} pass: {[''.join(x or '.' for x in b) for b in ok]}"


@C("065", "r13.2, r15.1", "equivalence", "or by (A & B) v (not-A & not-B).", "r13.2 <-> r15.1 (from text.md)")
def _(): return eqv("065", "r13.2", "r15.1")


@C("065", "r16.3, r16.5", "equivalence", "Replacement of A ~ B by B ~ A.", "r16.3 <-> r16.5 (from text.md)")
def _(): return eqv("065", "r16.3", "r16.5")


@C("065", "r16.8, r16.10, r16.12", "equivalence", "Replacement of A ~ not-B by not-(A ~ B) or by not-A ~ B.", "r16.8 <-> r16.10 and r16.8 <-> r16.12 (from text.md)")
def _():
    a, b = eqv("065", "r16.8", "r16.10"), eqv("065", "r16.8", "r16.12"); return a[0] and b[0], a[1] + "; " + b[1]


@C("065", "r17.2, r18.5, r18.8", "equivalence", "Contraposition: replacement of A -> B by not-B -> not-A.", "r18.5 <-> r18.8 (from text.md)", note="r17 and r18 are divided wrongly in the text: these formulas belong to 5), not to 6). The first reader's open word r18.6 (die | für) is no formula and does not touch the claim")
def _(): return eqv("065", "r18.5", "r18.8")


@C("065", "r18-r20", "equivalence", "Adding or dropping A v not-A, or any identical formula, as conjunction member; A & not-A, or any identically false one, as disjunction member.", "X & (A | ~A) <-> X;  X | (A & ~A) <-> X; also for T, F any formula identical / identically false", note="the words in r20.8-11 belong to r19 by the note; with true and false, or conjunction and disjunction, exchanged it fails (computed)")
def _():
    a, b = rd("065", "r19.2"), rd("065", "r19.11")
    ok = taut(a) and contradiction(b) and equiv(f"X & ({a})", "X") and equiv(f"X | ({b})", "X")
    return ok and not equiv(f"X | ({a})", "X") and not equiv(f"X & ({b})", "X"), "r19.2 identical, r19.11 identically false, both replacements identical"


@C("065", "r03, r04-r20", "step", "Part I are replacement rules: equivalent formulas may be put for each other inside any formula.", "X <-> Y |= S(X) <-> S(Y) for every context S of depth 1 and 2")
def _():
    c1 = ["~(H)", "(H)&Z", "Z&(H)", "(H)|Z", "Z|(H)", "(H)->Z", "Z->(H)", "(H)<->Z", "Z<->(H)"]
    c2 = [a.replace("H", b.replace("Z", "V")) for a in c1 for b in c1]
    ok = all(follows(["X<->Y"], f"({c.replace('H', 'X')})<->({c.replace('H', 'Y')})") for c in c1 + c2)
    return ok, f"{len(c1 + c2)} contexts"


@C("065", "r20.3-r20.7", "step", "Part II 1): antecedents and disjunction members may be added.", "A |= B -> A;  A |= A | B, B | A; not conversely", note="the converse fails, which is why a new part II begins. Adding a conjunction member would fail")
def _():
    f = follows
    return f(["A"], "B->A") and f(["A"], "A|B") and f(["A"], "B|A") and not f(["B->A"], "A") and not f(["A|B"], "A") and not f(["A"], "A&B"), "all three follow, no converse"


for row, op, nm in (("r22", "(%s & C)", "conjunction member"), ("r23", "(%s | C)", "disjunction member"), ("r24", "(C -> %s)", "antecedent")):
    C("065", f"r21, {row}", "step", f"Part II 2): the same {nm} may be added on both sides of an implication.", f"A -> B |= {op % 'A'} -> {op % 'B'}",
      note="added as a consequent on both sides (A->C, B->C) it fails (computed): the word Vorderglied is needed" if row == "r24" else "-")(
        lambda op=op, row=row: (follows(["A->B"], f"{op % 'A'} -> {op % 'B'}") and not follows([f"{op % 'A'} -> {op % 'B'}"], "A->B")
                                and (row != "r24" or not follows(["A->B"], "(A->C)->(B->C)")), "follows; not conversely"))


@C("065", "r25", "step", "Part II 3): conjunction members may be dropped in a whole formula or in the consequent of an implication.", "A & B |= A, B;  A -> B & C |= A -> B, A -> C; in the antecedent: A & B -> C |= A -> C ?", note="in the antecedent it fails: his restriction to the consequent is right")
def _():
    f = follows
    return f(["A&B"], "A") and f(["A&B"], "B") and f(["A->B&C"], "A->B") and f(["A->B&C"], "A->C") and not f(["A&B->C"], "A->C") and not f(["A|B"], "A"), "follows in the two places named, fails in the antecedent"


# ================= page 66 =================
@C("066", "r03-r04", "step", "Part III 1): from A and B follows A & B; so also with several members.", "2 to 5 members")
def _(): return all(follows(list("ABCDE"[:k]), " & ".join("ABCDE"[:k])) for k in range(2, 6)), "follows for 2, 3, 4, 5 members"


@C("066", "r03.4-r03.7", "step", "The schema of the disjunction is named beside that of the conjunction.", "A -> C, B -> C |= A | B -> C, also with 3 and 4 members", note="the schema is not written out here; form taken from r10 of page 65")
def _(): return all(follows([f"{x}->Z" for x in "ABCD"[:k]], " | ".join("ABCD"[:k]) + " -> Z") for k in (2, 3, 4)), "follows for 2, 3, 4 members"


@C("066", "r05", "step", "Part III 2): chain inference of the implication.", "A -> B, B -> C |= A -> C")
def _(): return follows(["A->B", "B->C"], "A->C"), "follows"


@C("066", "r06.2", "step", "Part III 3): from the first two equivalences the third (order as transcribed).", "A <-> B, B <-> C |= A <-> C", note="passes, so the calculation gives no ground for a change; the ink has another order, see the next line")
def _(): return follows(["A<->B", "B<->C"], "A<->C"), "follows"


@C("066", "r06.2", "reading", "Proposal: A ~ B, A ~ C; B ~ C with a semicolon before the conclusion.", "A <-> B, A <-> C |= B <-> C", "-", "shown 97", "holds as read", "allowed", "first and asked (both readers): same proposal. Both orders are valid rules (any two of the three give the third), so only the ink decides; seen on the overview: second formula ends in C, semicolon, third begins with B")
def _():
    t = ["A<->B", "A<->C", "B<->C"]; return all(follows([x for x in t if x != z], z) for z in t), "any two of the three give the third"


@C("066", "r11-r13", "step", "By substitution one gets (x)A(x) -> A(b) from the initial formula.", "sb((x)A(x) -> A(a), a := b) = r13.1")
def _(): return sb(P("(all x. A(x)) -> A(a)"), {"a": "b"}) == P("(all x. A(x)) -> A(b)"), "equal sign for sign"


@C("066", "r13.3-r14.1", "step", "By renaming one gets r14 from r13.", "swap(x, y) in (x)A(x) -> A(b) compared with (y)A(y) -> A(c) as read", "r14.1: A(c) -> A(b)", "shown 97", "holds with a change the ink shows", "required", "as a formula A(c) is valid too, but it does not come from r13 by renaming; ink: tall loop and closed bowl, same letter as in r13")
def _():
    f = swap(P("(all x. A(x)) -> A(b)"), "x", "y"); return f == P("(all y. A(y)) -> A(c)"), f"renaming gives {show(f)}, not A(c)"


@C("066", "r14.1", "reading", "Proposal: A(b) at the end of r14.", "swap(x, y) in (x)A(x) -> A(b) = (y)A(y) -> t for t = A(a), A(b), A(c)", "-", "shown 97", "holds as read", "required", "first; b is the only letter that passes")
def _():
    f = swap(P("(all x. A(x)) -> A(b)"), "x", "y"); ok = [t for t in "abc" if f == P(f"(all y. A(y)) -> A({t})")]
    return ok == ["b"] and valid_upto(f, 3) is None, f"passing letters: {ok}"


def theta(A, B, dual=False, insert="B", exchange=True, newc="c"):
    """the derivation of 66.r15-r25 and 62; B has the hole r; the premise is A -> B(b) (dual: B(b) -> A).
    Returns (dict of steps, reason it stops or None)"""
    mk = (lambda a, b: ("imp", b, a)) if dual else imp; q = "ex" if dual else "all"; st = {}
    S = mk(A, B_(B, "b")); st["prem"] = S
    S1 = sb(S, {"a": newc}); S2 = sb(S1, {"b": "a"}); st["r20"] = S2
    As = sb(sb(A, {"a": newc}), {"b": "a"}); Bs = sb(sb(B, {"a": newc}), {"b": "a"})
    st["As"], st["Bs"] = As, Bs; st["r21"] = "a" not in letters(As) | letters(Bs)
    if mk(As, B_(Bs, "a")) != S2: return st, "r20 has not the form named"
    if exchange:
        Bss = swap(Bs, "x", "y")
        if insert == "all": As = swap(As, "x", "y")
        if insert == "A": Bss, As = Bs, swap(As, "x", "y")
    else: Bss = Bs
    st["Bss"] = Bss
    if not st["r21"]: return st, "a stands elsewhere: the schema is not allowed"
    if "x" in letters(Bss): return st, "x occurs in the formula: the schema is not allowed"
    st["r25"] = mk(As, Q(q, "x", Bss))
    back = sb(st["r25"], {newc: "a"}); k = 1 if dual else 2
    back = list(back); back[k] = swap(back[k], "x", "y"); back = tuple(back)
    st["end"] = back; st["target"] = mk(A, Q(q, "y", B)); return st, None


noy = lambda B: "y" not in letters(B) and "b" not in letters(B)
SM = samples(N, 7, "ade", "ad", noy)
HASX = [(A, B) for A, B in SM if "x" in letters(B)]
AX = [(A, B) for A, B in SM if letters(A) & {"x", "y"}]


@C("066", "r15.1", "step", "Under 'Ferner:' a statement for other variables is proved; as transcribed it has no hypothesis on b.", "the derivation r16-r25 with b also in A, or also elsewhere in B(b)", "r15.1+: nothing -> es kommt in A -> B(b) die Variable b nur an der Argumentstelle", "shown 88", "holds with a change the ink shows", "required", "the token Ferner is right; the rest of the row is untranscribed. y foreign to B(b) stands in r17")
def _():
    st, why = theta(P("P(b)"), P("P(r)")); r = refute("P(b) -> P(b)", "P(b) -> all y. P(y)")
    return not (why and r[0]), f"without the hypothesis: {why}; and the result is false in 2 things"


@C("066", "r15.1+", "reading", "Proposal: in A -> B(b) the variable b occurs only at the argument place.", "the whole derivation, b only at the marked place, a and x allowed anywhere", "-", "shown 88", "holds as read", "required", "first and asked (both readers): same proposal. This is the condition used at r21")
def _():
    r = [theta(A, B) for A, B in SM]; return all(w is None and s["end"] == s["target"] for s, w in r), f"{len(r)} random cases: derivation goes through in all"


@C("066", "r16.7, r21, r18.3-r18.7", "step", "If a occurs it is first replaced by a variable c that does not occur otherwise.", "a in A or B without this step: is the schema still allowed at r21? and with a c that already occurs?", note="both parts of the clause are needed; if a does not occur the step is empty, as sofern says")
def _():
    st, why = theta(P("P(a)"), P("R(a,r)"), newc="a"); s2, w2 = theta(P("P(c)"), P("R(a,r)"))
    s3, w3 = theta(P("P(d)"), P("R(d,r)"))
    return bool(why) and s2["end"] != s2["target"] and w3 is None and s3["end"] == s3["target"], f"without c: {why}; with an old c the end is {show(s2['end'])}, not {show(s2['target'])}"


@C("066", "r17.1-r17.6", "step", "y does not occur in B(b).", "the derivation with y in B(b)", note="the renaming then leaves x in B**; the final formula would be a double binding")
def _():
    st, why = theta(P("P(d)"), P("ex y. R(r,y)")); return bool(why) and not wf(Q("all", "y", P("ex y. R(r,y)"))), f"stops: {why}"


@C("066", "r19-r20", "step", "Putting a for b gives A* -> B*(a).", "A -> B(b), a := c, then b := a, has the form A* -> B*(a) with A* = A[c/a], B*(a) = B[c/a](a)")
def _(): return all(s["r20"] == imp(s["As"], B_(s["Bs"], "a")) for s, w in (theta(A, B) for A, B in SM)), f"{N} random cases, equal sign for sign"


@C("066", "r21", "step", "In it a occurs only at the argument place.", "a not in A* and not in B* outside the marked places")
def _(): return all(theta(A, B)[0]["r21"] for A, B in SM), f"{N} random cases"


@C("066", "r22 (cancelled)", "step", "Cancelled: A* -> (x)B*(x) directly from r20.", "derivation without the exchange, for B* with x and for B* without x", note="as a general step it fails, so the cancellation is right; row 22 carries strokes in the text already. FAIL here confirms the cancelling, nothing to repair", status="fails on the paper")
def _():
    w = [theta(A, B, exchange=False)[1] for A, B in HASX]; o = [theta(A, B, exchange=False)[1] for A, B in SM if nox(B)]
    return not any(w), f"x in B*: refused in {sum(map(bool, w))} of {len(w)} cases; x not in B*: allowed in {sum(x is None for x in o)} of {len(o)}"


@C("066", "r23-r24.6, r25.1", "step", "Exchange of x and y by renaming inside the formula named in the insertion leads from r20 to r25.", "unread formula in r24.2; candidates A*, the whole formula A* -> B*(a), B*(a): which gives A* -> (x)B**(x) with A* unchanged?", "r24.2: unread -> B*(a)", "shown 92", "holds with a change the ink shows", "required", "as read (nothing named, so the whole row) A* changes when it has bound x or y")
def _():
    def good(ins): return all((lambda t: t[1] is None and t[0]["r25"] == imp(t[0]["As"], Q("all", "x", swap(t[0]["Bs"], "x", "y"))))(theta(A, B, insert=ins)) for A, B in SM)
    r = {k: good(k) for k in ("A", "all", "B")}; return r["all"], f"named A*: {r['A']}; the whole formula: {r['all']}; B*(a): {r['B']} ({len(AX)} cases with x or y in A*)"


@C("066", "r24.2, r23.4", "reading", "Proposal: the insertion reads innerhalb B*(a); no formula stands in r23.", "exchange of x and y in B*(a) only", "-", "shown 92", "holds as read", "required", "first; B, star, a in brackets, encircled. The B*(a) of r23.4 is the same formula typed in the wrong row: with it the claim passes too, but it must be counted once")
def _(): return all(theta(A, B)[1] is None for A, B in SM), f"{N} random cases ({len(HASX)} with x in B*): r25 reached in all"


@C("066", "r24.7-r24.11", "step", "Then x occurs in B* (as read).", "after the exchange: does x occur in the formula?", "r24.10-11: in B* -> in B* nicht vor", "not shown 95", "fails on the paper", "-", "slip: the sentence breaks off after B*, no sign for nicht or vor, the rest of the row is empty. He means: then x does not occur in it (which the schema needs)")
def _():
    n = sum("x" in letters(theta(A, B)[0]["Bss"]) for A, B in SM); return n > 0, f"x occurs after the exchange in {n} of {N} cases; before it in {len(HASX)}"


@C("066", "r25.1", "step", "By the schema A* -> (x)B**(x).", "a only at the marked place and x not in B**: schema allowed; result true wherever the premise is")
def _():
    ok = all(broken(s["prem"], s["r25"]) is None for s, w in (theta(A, B) for A, B in SM)); return ok, f"{N} random cases: allowed, 0 violations in structures of 1-2 things"


@C("066", "r25.2-r25.4", "step", "Continued on page 62: a back for c, x and y exchanged in (x)B**(x), gives A -> (y)B(y); the same for the being-schema.", "end of the derivation = A -> (y)B(y); dual: (Ey)B(y) -> A", note="uses page 62 as it stands in whole.md; the reference to 62 is right")
def _():
    r = [theta(A, B, dual=d) for A, B in SM for d in (False, True)]
    return all(w is None and s["end"] == s["target"] and broken(s["prem"], s["end"]) is None for s, w in r), f"{len(r)} cases (both schemata): end equal sign for sign, sound"


def noY(f):
    """an interpretation in which every (y)F and (Ey)F counts as true"""
    k = f[0]
    if k in ("all", "ex"): return P("P(d) | ~P(d)") if f[1] == "y" else (k, f[1], noY(f[2]))
    return f if k in ("pred", "eq", "var") else (k,) + tuple(noY(g) for g in f[1:])


@C("066", "r13.3-r14.1", "other", "Renaming is used as a rule; it is not in the survey of page 63.", "reading every (y)F as true: do the axioms and schemata of page 63 (with the letter x) stay sound while (y)A(y) -> A(b) fails?", note="shows that renaming cannot be derived from the rules of page 63 alone, taken literally with the letter x. It is a rule of page 59; page 64, held back, may repeat it")
def _():
    sm = samples(N, 1, "d", "d", nox); ok = True
    for A, B in sm:
        for p, c in ((imp(A, B_(B, "a")), imp(A, Q("all", "x", B))), (imp(B_(B, "a"), A), imp(Q("ex", "x", B), A))):
            ok &= broken(noY(p), noY(c)) is None
        ok &= all(clos(noY(f), s) for f in (imp(Q("all", "x", B), B_(B, "a")), imp(B_(B, "a"), Q("ex", "x", B))) for s in ST)
    bad = not all(clos(noY(P("(all y. P(y)) -> P(b)")), s) for s in ST)
    return ok and bad, f"{N} random cases: axioms and schemata sound under the reading; (y)A(y) -> A(b) fails: {bad}"


# ================= page 67 =================
@C("067", "r01.11", "step", "In place of the thing named there may be several antecedents.", "is the letter named (a, as read) something that can stand as antecedent of the schema A -> B(a)?", "r01.11: a -> Fraktur A", "shown 88", "holds with a change the ink shows", "required", "a mismatch of kinds, not a computed countermodel: a is the free individual variable, it has no place as an antecedent")
def _():
    sch = P("X -> P(a)"); return "a" in letters(sch[1]) or sch[1] == ("var", "a"), "a is an individual letter and stands only inside B(a); the antecedent is the formula letter"


@C("067", "r01.11", "reading", "Proposal: statt A (Fraktur): the schema with several antecedents.", "A1 -> (A2 -> B(a)) / A1 -> (A2 -> (x)B(x)), a only at the marked place; proof by importation, schema, exportation", "-", "shown 88", "holds as read", "required", "first; open loop with separate downstroke, unlike the closed a of r05")
def _():
    sm = samples(N, 11, "d", "d", nox); rng = random.Random(12); sm = [(imp(gen(rng, 1, ["d", "e"]), A), B) for A, B in sm]
    cur = lambda A, X: imp(A[1], imp(A[2], X))
    r = rule(lambda A, B: cur(A, B_(B, "a")), lambda A, B: cur(A, Q("all", "x", B)), sm)
    return r[0] and equiv("A->(B->C)", "A&B->C"), r[1]


@C("067", "r03.4-r06", "step", "No antecedent is needed: from B(a) to (x)B(x), if a occurs only at the argument place and x not in B(a).", "B(a) / (x)B(x); proof with an identical T = D v not-D as antecedent (added by 65 II 1, dropped by detachment)")
def _():
    sm = samples(N, 13, "d", "d", nox); T = P("P(d) | ~P(d)")
    r = rule(lambda A, B: B_(B, "a"), lambda A, B: Q("all", "x", B), sm)
    return r[0] and follows(["B"], "(D|~D)->B") and follows(["(D|~D)->B"], "B") and "a" not in letters(T), r[1]


@C("067", "r05-r06", "other", "The two conditions of r05-r06 (a only there, x not in B(a)).", "each condition dropped", note="both needed")
def _():
    a = refute("P(a) -> P(a)", "all x. (P(x) -> P(a))"); b = broken(P("(ex x. ~R(a,x)) | ~ex y. ~R(a,y)"), P("all x. ((ex x. ~R(x,x)) | ~ex y. ~R(x,y))")) is not None
    return a[0] and b, "each dropped condition gives a false conclusion in 2 things"


@C("067", "r07", "step", "The same with b, y.", "B(b) / (y)B(y), b only at the marked place, y not in B(b): derivation of page 66 without antecedent")
def _():
    sm = [(A, B) for A, B in SM]; T = P("P(e) | ~P(e)")
    return all((lambda t: t[1] is None and t[0]["end"] == imp(T, Q("all", "y", B)))(theta(T, B)) for A, B in sm) and rule(lambda A, B: B_(B, "b"), lambda A, B: Q("all", "y", B), sm)[0], f"{N} random cases: derivation goes through, sound"


SA = samples(N, 17, "ad", "ad", nox)   # a may stand anywhere
@C("067", "r08-r09", "step", "From (x)A(x), or (y)A(y), to A(a) without special condition.", "(x)A(x) / A(a) and (y)A(y) / A(a) with a also elsewhere in A")
def _():
    n = sum("a" in letters(B) for A, B in SA); r = rule(lambda A, B: Q("all", "x", B), lambda A, B: B_(B, "a"), SA)
    q = rule(lambda A, B: Q("all", "y", B), lambda A, B: B_(B, "a"), [(A, B) for A, B in SA if "y" not in letters(B)]); return r[0] and q[0] and n > 50, r[1] + f"; a also elsewhere in {n}"


@C("067", "r10", "step", "Proof: substitution in (x)A(x) -> A(a) and the inference schema.", "putpred(A(r) := A(r)) then mp((x)A(x), that, A(a)), sign for sign")
def _(): return all(mp(show(Q("all", "x", B)), show(putpred(P("(all x. A(x)) -> A(a)"), "A", B)), show(B_(B, "a"))) for A, B in SA), f"{N} random cases: detachment fits sign for sign"


@C("067", "r11-r12", "step", "From A(a) to (Ex)A(x) if x does not occur in A(a); nothing assumed about a.", "A(a) / (Ex)A(x) with a also elsewhere; by substitution in A(a) -> (Ex)A(x) and mp")
def _():
    r = rule(lambda A, B: B_(B, "a"), lambda A, B: Q("ex", "x", B), SA)
    return r[0] and all(mp(show(B_(B, "a")), show(putpred(P("A(a) -> ex x. A(x)"), "A", B)), show(Q("ex", "x", B))) for A, B in SA), r[1] + "; detachment fits"


@C("067", "r11.6-r12.1, r14.5-r14.10", "other", "x must not occur in A(a).", "A(a) = (Ex) not R(a,x) or its negation with y: the step with x in A(a)", note="needed in r11 and in r14")
def _():
    p = "(ex x. ~R(a,x)) | ~ex y. ~R(a,y)"; c = "ex x. ((ex x. ~R(x,x)) | ~ex y. ~R(x,y))"
    return broken(P(p), P(c)) is not None and broken(P(f"P(d) | ~P(d) -> {p}"), P(f"P(d) | ~P(d) -> {c}")) is not None, "with x in A(a) the conclusion can be false in 2 things"


@C("067", "r13-r14", "step", "From B -> A(a) to B -> (Ex)A(x) by chain inference, only x restricted.", "a allowed in the antecedent and elsewhere in A(a); chain with A(a) -> (Ex)A(x)")
def _():
    r = rule(lambda A, B: imp(A, B_(B, "a")), lambda A, B: imp(A, Q("ex", "x", B)), SA); return r[0] and follows(["B->A", "A->E"], "B->E"), r[1]


@C("067", "r15-r17", "step", "From A(a) -> B to (Ex)A(x) -> B only under the sharper condition.", "with a in B, and with a elsewhere in A(a): counterexamples; with a only at the marked place: sound", note="the sharper condition is that of page 63 r10")
def _():
    a = refute("P(a) -> P(a)", "(ex x. P(x)) -> P(a)"); b = refute("(P(a) & ~P(a)) -> P(d)", "(ex x. (P(x) & ~P(a))) -> P(d)")
    r = rule(lambda A, B: imp(B_(B, "a"), A), lambda A, B: imp(Q("ex", "x", B), A), samples(N, 1, "d", "d", nox)); return a[0] and b[0] and r[0], "2 counterexamples without it; with it " + r[1]


F4 = dict(r191="A(a) -> ex x. A(x)", r192="(all x. A(x)) -> A(a)", r201="(ex x. A(x)) -> A(a)", r202="A(a) -> all x. A(x)")


@C("067", "r19.1", "provable", "A(a) -> (Ex)A(x) can be taken (from A(a) -> A(a)).", "valid; r13 with B := A(a)")
def _(): return valid_upto(F4["r191"], 4) is None, "no countermodel up to 4"


@C("067", "r19.2", "provable", "(x)A(x) -> A(a) can be taken.", "valid; chain (x)A(x) -> A(a) -> A(a)", note="the dual of r13 is not stated on the page")
def _(): return valid_upto(F4["r192"], 4) is None and follows(["U->A", "A->B"], "U->B"), "no countermodel up to 4"


for k, ref, nm in (("r201", "r20.3", "(Ex)A(x) -> A(a)"), ("r202", "r20.4", "A(a) -> (x)A(x)")):
    C("067", ref, "domain", f"But not: {nm}.", F4[k] + ": countermodel wanted", note="refuted, so not derivable (derivable formulas hold in every domain). In a domain of one thing it holds. The slanting strokes mark it as not allowed")(
        lambda k=k: ((lambda c: (c is not None and c[0] == 2, f"countermodel with {c[0]} things: A = {sorted(c[1]['A'])}, a = {c[2]['a']}"))(valid_upto(F4[k], 3))))


@C("067", "r18.1+", "reading", "Proposal: the four formulas are taken from A(a) -> A(a).", "all premises U -> V, U and V among A(a), A(b), (x)A(x), (Ex)A(x): which gives r19.1 by r13, r19.2 by its dual, r20.3 by r16 and r20.4 by the all-schema (condition on a left out)?", "-", "shown 88", "holds as read", "allowed", "first and asked (both readers): same proposal, seen in the ink. The transcription leaves the premise out; r19 is valid without it, so nothing fails; but if the four come from one premise, only this one fits")
def _():
    X = [P(s) for s in ("A(a)", "A(b)", "all x. A(x)", "ex x. A(x)")]; ex, al = P("ex x. A(x)"), P("all x. A(x)"); g = P("A(a)"); hit = []
    for U, V in itertools.product(X, X):
        out = set()
        if V == g: out |= {imp(U, ex), imp(U, al)}
        if U == g: out |= {imp(al, V), imp(ex, V)}
        if {P(f) for f in F4.values()} <= out: hit.append(show(imp(U, V)))
    return len(hit) == 1 and valid_upto(hit[0], 2) is None, f"only premise that fits all four: {hit}"


def results():
    for i, c in enumerate(CL, 1):
        ok, what = c["fn"](); yield f"L{i:02d}", {True: "PASS", False: "FAIL", None: "not checkable"}[ok], what, c
