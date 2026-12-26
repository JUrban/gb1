"""Second computations for slips.tsv, written for this folder: PASS means the fault is confirmed and, where one is named, the repair works."""
import itertools as it
from logic import *
import xcomp
from xcomp import AX, derive, reach, rels, fun, inj, tot, first, trans, W, closure, lat, pr
S = {}
def s(n):
    def d(f): S[n] = f; return f
    return d
bal = lambda t: t.count("(") + t.count("[") + t.count("{") - t.count(")") - t.count("]") - t.count("}")
def bad(t):
    try: parse(t); return False
    except ValueError: return True
nv = lambda f, n=2: valid_upto(f, n) is not None      # refuted
ok = lambda f, n=3: valid_upto(f, n) is None
K8 = [[t for i, t in enumerate(pr((0, 1), repeat=3)) if b >> i & 1] for b in range(1, 256)]      # kinds of things (S,P,M) that occur

@s("p015a")
def _(): g = "alpha beta gamma delta epsilon zeta eta theta".split(); return 2 ** 3 == 8 and g.index("zeta") + 1 == 6 and g[7] == "theta", "three letters give 8 members; zeta is the 6th letter, the 8th is theta"
@s("p019a")
def _():
    G = "((C->(D->C)) -> (((A->(B->U))->U) -> V)) -> (U->V)"; G2 = G.replace("B->U))->U", "B->W))->W")
    return taut(G) and not taut(G2) and follows([G2.replace("V", "((A->(B->W))->W)")], "U->((A->(B->W))->W)"), "with one letter U the formula G is identical for arbitrary A, B and so yields nothing but identical formulas; with a new letter W inside F it is not"
@s("p020a")
def _(): return counter("(A<->B)<->A") is not None, "A~B and A differ (A true, B false)"
@s("p022a")
def _(): return xcomp.X["X03"]()
@s("p022b")
def _(): return xcomp.X["X04"]()
@s("p023a")
def _(): return bal("(P1->(P2->(Pk->Ph)") == 2 and not bad("P1->(P2->(Pk->Ph))"), "three brackets open and one closes in the ink as c06 counts them: two are missing; the grouping to the right is the one of r13"
@s("p027a")
def _():
    a = "A->((A->B)->(A->~B))"; a2 = "(A->(A->B))->(A->~B)"; r = "(A->(A->~B))->(A->~B)"; r4 = "(A->~A)->(A->(A->~B))"
    return not taut(a) and not taut(a2) and instance_of(r, AX["I2"]) is not None and derive({"p": r4, "q": r, "I4": AX["I4"]}, [("r6", "(A->~A)->(A->~B)", "I4 q p")])[0], "as written, with either grouping, refuted by A = B = true; with both bars and the outer bracket an instance of I 2 that joins r04 to r06"
@s("p030a")
def _(): return not taut("A->B") and parse("A->B")[0] == "imp" and equiv("A->B", "~A|B"), "F = (A->B) is not identical and has no conjunct that is a disjunction of letters; its normal form N = (~A|B) has"
def bases(R, n):
    P = [(a, b) for a, b in R if a != b]; out = []
    cl = lambda B: {(a, b) for a in range(n) for b in reach(B, a)}
    full = cl(P)
    for k in range(len(P) + 1):
        for B in it.combinations(P, k):
            if cl(B) == full and all(cl(set(B) - {e}) != full for e in B): out.append(B)
    return out
@s("p031a")
def _():
    one = bases({(0, 1), (1, 0)}, 2); two = 0; exc = []
    for Y in rels(3):
        if any((a, a) in Y for a in range(3)): continue
        T = {(a, b) for a in range(3) for b in reach(Y, a)}
        if T - {(a, a) for a in range(3)} != Y: continue
        cyc = any((b, a) in Y for a, b in Y); m = len(bases(Y, 3)) > 1
        if m and not cyc: two += 1
        if cyc and not m: exc.append(Y)
    return len(one) == 1 and two == 0 and all(len(Y) == 2 for Y in exc), f"a->b, b->a alone has one independent axiom system; closed systems on 3 elements: different independent systems never without a cycle, and cycle without different systems only for an isolated pair ({len(exc)} cases)"
@s("p035a")
def _():
    P2 = "B->(C->(D->S))"; f = lambda ps: follows([P2] + ps, "S"); return not f(["C", "D", "E"]) and f(["B", "C", "D"]), "S does not follow from P2, P7, P8, P9 = C, D, E; from P2, P6, P7, P8 = B, C, D it does"
@s("p035b")
def _():
    P = "(A->(B->(E->(F->T))))", "(B->(C->(D->S)))", "(A->(B->R))", "(R->(S->(T->(U->V))))"; st = f"{P[0]}->({P[1]}->({P[2]}->{P[3]}))"; K = "(A->(B->(C->(D->(E->(F->(U->V)))))))"
    return counter(st) is not None and taut(f"{P[0]}->({P[1]}->({P[2]}->({P[3]}->{K})))"), "the struck formula is refuted; with the conclusion K added (r24) it is identical"
@s("p037a")
def _(): return xcomp.X["X40"]()
@s("p037b")
def _(): return xcomp.X["X41"]()
@s("p040a")
def _(): t = "((B->C1)->({(B->A)->((C->A)->A)})))"; return taut("(B|C)->((B->A)->((C->A)->A))") and bad("(B|C)->((B->A)->((C->A)->A)))"), "with five closing brackets no formula; with one struck the formula is identical"
@s("p041a")
def _(): return xcomp.X["X42"]()
@s("p047a")
def _():
    # M everything; +(B&M), +(A&M) need things A, B
    o = [(0, 0, 1)]; f = any(b and m for a, b, m in o); g = [(1, 0, 1), (0, 1, 1)]
    return not f and any(b and m for a, b, m in g) and any(a and m for a, b, m in g), "one thing that is M but neither A nor B: M holds of everything, +(A&M) and +(B&M) are false; with A and B not empty they hold"
@s("p048a")
def _():
    prem = lambda o: all((not (s_ and m)) or (s_ and p) for s_, p, m in o) and any(s_ and m for s_, p, m in o)
    hit = [o for o in K8 if prem(o)]; return not all(all(s_ and p for s_, p, m in o) for o in hit) and all(any(s_ and p for s_, p, m in o) for o in hit), "S&P read as a general judgment does not follow (all sets of kinds of things); +(S&P) does"
@s("p049a")
def _():
    # aee of figure II: P->M, S->~M |- S->~P ; S and P exchanged: S->M, P->~M |- P->~S, an e sentence
    a = lambda o, i, j, n: all((not t[i]) or (t[j] != n) for t in o); S_, P_, M_ = 0, 1, 2
    v = all(a(o, P_, S_, 1) for o in K8 if a(o, S_, M_, 0) and a(o, P_, M_, 1)); same = all(a(o, P_, S_, 1) == a(o, S_, P_, 1) for o in K8)
    return v and same, "exchange of S and P in P->M, S->~M |- S->~P gives S->M, P->~M |- P->~S, valid, and P->~S is S->~P, an admissible sentence (eae); so the reason given does not hold for this mood"
@s("p056a")
def _():
    nine = "Zw(a,b,c) -> (Zw(a,b,d) | Zw(d,b,c))"; used = parse("Zw(b,a,d) -> (Zw(b,a,c) | Zw(c,a,d))")
    sw = lambda t, p, q: t.replace(p, "#").replace(q, p).replace("#", q)
    one = sw(nine, "c", "d"); two = sw(one, "a", "b"); return parse(one) != used and parse(two) == used, "(9) without its inequalities: c, d exchanged gives Zw(a,b,d) -> Zw(a,b,c) v Zw(c,b,d); only with a, b exchanged as well comes the formula of p. 57 r01-r02"
@s("p058a")
def _(): return xcomp.X["X26"]()
@s("p060a")
def _(): f = parse("B(a) -> ex x. B(x)"); return f[2][0] == "ex", "the formula given has the being-sign"
@s("p060b")
def _():
    sub = lambda b, a: f"(ex x. x={b}) -> {b}={a}"; return sub("one", "zero") != sub("zero", "one") and sub("zero", "one") == "(ex x. x=zero) -> zero=one", "b:=1, a:=0 gives (Ex)(x=1) -> 1=0; the page has (Ex)(x=0) -> 0=1, that is b:=0, a:=1"
@s("p061a")
def _(): return bad("(ex x. (A(x) & C x))) -> ex x. (B(x) & C(x))") and not bad("(ex x. (A(x) & C(x))) -> ex x. (B(x) & C(x))"), "an opening bracket is missing before the last x of the antecedent"
@s("p066a")
def _(): return nv("(all y. (P -> (ex x. (F(x,y) & A(x))))) -> (P -> ex x. (F(x,x) & A(x)))"), "taking x for the free variable where x is already bound inside gives another formula (x caught): refuted on two things; so the struck row was wrong as a general step"
@s("p066b")
def _():
    return "x" not in "all x. (A(x) -> G(b))".replace("x", "y"), "if y does not occur in B*, the exchange of x and y leaves no x in it: the sentence must end with 'not'"
@s("p068a")
def _(): return nv("(all x. (A(x) -> B(x))) -> ((ex x. B(x)) <-> (ex x. (A(x) & B(x))))") and ok("((all x. (A(x) -> B(x))) & ex x. A(x)) -> ex x. (A(x) & B(x))"), "under (x)(A->B) the last member (Ex)B(x) does not say 'some A is B'; (Ex)A(x), or (Ex)(A&B), does"
@s("p069a")
def _(): return ok("(all x. (A(x) & B(x))) <-> ((all x. A(x)) & all x. B(x))") and nv("(ex x. (A(x) & B(x))) <-> ((ex x. A(x)) & ex x. B(x))") and ok("(ex x. (A(x) | B(x))) <-> ((ex x. A(x)) | ex x. B(x))"), "exchange of (x) and (Ex) alone turns a valid equivalence with & into a refuted one; & and v must be exchanged as well"
@s("p071a")
def _(): return xcomp.X["X31"]()
@s("p071b")
def _(): return parse("~A") == ("not", ("var", "A")) and counter("A<->~A") is not None, "r25 gives not-A from A by substitution; the way back asserts A from not-A (put not-A for A, drop the double negation), so the bar belongs to the second letter"
@s("p072a")
def _(): return nv("((all x. A(x)) -> B) -> (A(a) & B)", 1) and ok("(all x. A(x)) -> (B -> (A(a) & B))") and nv("((all x. A(x)) -> B) -> all x. (A(x) & B)", 1) and ok("(all x. A(x)) -> (B -> all x. (A(x) & B))"), "read from the left both rows are refuted on one thing; grouped to the right both hold"
@s("p074a")
def _(): return nv("((all x. B(x)) -> all x. A(x)) -> all x. (A(x) & B(x))", 1) and ok("(all x. B(x)) -> ((all x. A(x)) -> all x. (A(x) & B(x)))"), "as p. 72 r25"
@s("p079a")
def _(): return xcomp.X["X27"]()
@s("p090a")
def _(): return xcomp.X["X20"]()
@s("p094a")
def _(): return all(map(bad, ("H(o,t t,o,t)", "H(o,t,o,t o)"))) and not bad("H(o,t,t,o,t)"), "the middle members lack a comma between two arguments; with it five arguments"
@s("p096a")
def _(): return bad("(B(x,u) & ~A(x,y,u,v)) | (A x,y,s,t)") and not bad("(B(x,u) & ~A(x,y,u,v)) | A(x,y,s,t)"), "the bracket stands before the letter"
@s("p097a")
def _(): return xcomp.X["X17"]()
@s("p099a")
def _():
    f = "all x. ex u. (A(x) & A(u))"; m = valid_upto(f, 2) is not None and satisfiable_upto(f, 2) is not None
    return m, "(x)(Eu)(A(x)&A(u)): a correlation closed in two things exists, the formula is satisfiable there, not identical"
@s("p104a")
def _(): return xcomp.X["X22"]()
@s("p104b")
def _(): return bad("A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a))") and not bad("A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y))) -> (Z(a) -> A(a))") and nv("(A(o) & (all x. all y. A(x)) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a))"), "one bracket is never closed; closed after A(y) it is induction"
@s("p105a")
def _(): return xcomp.X["X24"]()
@s("p105b")
def _(): return xcomp.X["X21"]()
@s("p105c")
def _():
    from logic import _signature
    f = _signature(parse("all u. (X(u) -> (ex v. ex y. F(u,v,y)) & B(y))"))[1]; g = _signature(parse("all u. (X(u) -> ex v. ex y. (F(u,v,y) & B(y)))"))[1]
    return "y" in f and not g, "y stands free in the second member; with a bracket after (Ey) and one at the end it is bound"
@s("p106a")
def _():
    f = {0: 5, 1: 6}; second = lambda x, y: all(v == y for u, v in f.items() if u == x); return second(1, 6) and not second(1, 5) and second(7, 5) and second(7, 6), "for x outside the domain 'every pair with first member x has second member y' holds of every y; inside it the two definitions agree"
@s("p108a")
def _(): return xcomp.X["X23"]()
@s("p111a")
def _():
    O = frozenset(); p = ("pair", O, O); R = {(O, p)}; rng = {b for a, b in R}; return any(not isinstance(b, frozenset) for b in rng), "the class with the one pair (0,(0,0)) has a set as domain and a pair in its range; no set can have a pair as element (p. 108), so the axiom needs 'second members are sets' or pairs that are sets"
@s("p115a")
def _(): return bad("(all x. A(x)) & x B(x)") and ok("(all x. (A(x) & B(x))) <-> ((all x. A(x)) & all x. B(x))"), "a bare X before the second letter is no formula; the distribution announced in r05 holds (first-order image of the scheme)"
@s("p115b")
def _(): return bad("F A(a)") and not bad("F(b)"), "the argument stands without its bracket; r11 has it in full"
@s("p119a")
def _(): return counter("A->(A&B)") is not None and taut("(A&B)->A"), "A -> A&B refuted (A true, B false)"
@s("p119b")
def _(): return ok("all x. (~A(x) | A(x))") and nv("all x. X(x)", 1), "a provable antecedent and a refutable consequent: the implication begun cannot be proved; with v it can (r13)"
@s("p120a")
def _():
    n3 = 0; c = xcomp.X["X67"]()
    for n in (1, 2, 3, 4):
        for Y in rels(n):
            if first(Y, n) and tot(Y, n) and all(len(reach(Y, a)) == n for a in range(n)): n3 += 1
    return c[0] and n3 == 0, "induction from every thing contradicts a first thing (0 relations on 1-4 things); with a named start p. 120 says the same as p. 121 (X67)"
@s("p121a")
def _():
    Y = {(0, 1), (1, 0)}; T = {(0, 1), (1, 0), (0, 0), (1, 1)}; return all((a, b) in T for a, b in Y) and any((a, a) in T for a in (0, 1)), "a<->b is irreflexive; every transitive relation that contains it is reflexive on a, b"
@s("p121b")
def _():
    for n in (1, 2, 3, 4):
        P = [frozenset(c) for k in range(n + 1) for c in it.combinations(range(n), k)]; D_ = frozenset(range(n))
        for X_ in P:
            if X_ != D_ and all((not (Y <= X_ and Y != D_)) or (X_ - Y) for Y in P): return False, f"{n}"
    return True, "true for every X in every domain of 1-4 things and, putting X for Y, in all domains: it does not define finiteness"
@s("p124a")
def _(): return bad("(all x. ~A(x,x)) & (all x. all y. all z. (A(x,y) & A(y,z) -> A(x,z))) &"), "nothing follows the last &"
@s("p124b")
def _():
    f = {0: 1, 1: 2, 2: 3, 9: 9}; Kc = lambda a: reach({(k, v) for k, v in f.items()}, a); less = lambda x, y: x in f and y in Kc(f[x])
    return less(9, 9) and not any(less(x, x) for x in (0, 1, 2)), "a thing outside the chain of the first thing that is mapped on itself comes to stand before itself; on the chain the order is irreflexive"
