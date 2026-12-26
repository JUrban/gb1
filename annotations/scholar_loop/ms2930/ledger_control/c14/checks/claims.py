from engine import *
import re
def ne(*ps): return " & ".join("~(%s = %s)" % (p[0], p[1]) for p in ps)
# page 55, as read
A = "Zw(a,b,c) -> Zw(c,b,a)"
B = ne("ab","bc","ca") + " -> (Zw(b,a,c) | Zw(c,a,b) | Zw(a,b,c) | Zw(c,b,a) | Zw(a,c,b) | Zw(b,c,a))"
C = ne("ab","bc","ca") + " -> (Zw(a,b,c) -> ~Zw(a,c,b))"
D = "Zw(a,b,c) -> " + ne("ab","bc","ca")
N = ne("ab","bc","cd","ac","ad","bd") + " -> (Zw(a,b,c) -> (Zw(a,b,d) | Zw(d,b,c)))"
E1, E2 = "a = a", "a = b -> (a = c -> b = c)"
E3, E4 = "a = b -> (Zw(a,c,d) -> Zw(b,c,d))", "a = b -> (Zw(c,a,d) -> Zw(c,b,d))"
EQ = [E1, E2, E3, E4]
B1 = ne("ab","bc","ca") + " -> (Zw(b,a,c) | Zw(c,b,a) | Zw(a,c,b))"
C1 = "Zw(a,b,c) -> ~Zw(a,c,b)"
D1 = "~Zw(a,b,a)"
N1 = ne("ad","bd","cd") + " -> (Zw(a,b,c) -> (Zw(a,b,d) | Zw(d,b,c)))"
# page 56, as read
r01 = "Zw(a,b,c) & Zw(b,a,d) -> Zw(c,a,d)"
r02 = "Zw(a,b,c) -> Zw(c,b,a)"
r03 = "Zw(b,a,d) -> Zw(d,a,b)"
r05 = "Zw(c,b,a) & Zw(d,a,b) -> ~(c = d)"
r07 = "Zw(a,b,c) & Zw(b,a,d) -> ~(c = d)"
r10 = "c = d -> (Zw(c,b,a) -> Zw(d,b,a))"
r12 = "Zw(d,b,a) -> ~Zw(d,a,b)"
r13 = "c = d & Zw(c,b,a) -> Zw(d,b,a)"
r15 = "c = d & Zw(c,b,a) -> ~Zw(d,a,b)"
r16 = "Zw(d,a,b) -> ~(c = d) | ~Zw(c,b,a)"
r17 = "Zw(d,a,b) -> (Zw(c,b,a) -> ~(c = d))"
r18 = "Zw(c,b,a) & Zw(d,a,b) -> ~(c = d)"
six = ne("ab","ac","bc","ad","bd","cd")
r20 = "Zw(a,b,c) & Zw(b,a,d) -> " + six
r22 = "Zw(a,b,c) -> ~Zw(b,a,c)"
# page 57
s02 = six + " & Zw(b,a,d) -> Zw(b,a,c) | Zw(c,a,d)"
s03 = six + " & Zw(b,a,d) & ~Zw(b,a,c) -> Zw(c,a,d)"
s04 = "Zw(a,b,c) & Zw(b,a,d) -> Zw(c,a,d)"
s14 = "a = b -> (A(a) -> A(b))"
s17, s19, s21 = E2, E3, E4
# as read, typed again from rows 17, 19, 21 of page 57
s17 = "a = b -> (a = c -> b = c)"; s19 = "a = b -> (Zw(a,c,d) -> Zw(b,c,d))"; s21 = "a = b -> (Zw(c,a,d) -> Zw(c,b,d))"
def put(schema, val):
    """put for A(r) the formula val (nominal variable r)"""
    f = F(schema)
    if f[0] == "pred" and f[1] == "A": return ren(val, {"r": f[2][0]})
    if f[0] in ("pred", "eq", "var"): return f
    return (f[0],) + tuple(put(x, val) for x in f[1:])
def normeq(f):
    """x = y and y = x written alike"""
    if f[0] == "eq": return ("eq",) + tuple(sorted(f[1:]))
    if f[0] in ("pred", "var"): return f
    return (f[0],) + tuple(normeq(x) for x in f[1:])
def res(ok, t): return ("PASS" if ok else "FAIL", t)
CL = []
def L(fn): CL.append(fn); return fn
def d(prem, c, t):
    r = derive(prem, c); return res(r is None, t + ("" if r is None else "; countermodel " + ", ".join(r)))
def inst(f, ax, m): return ren(ax, m) == F(f)
def v(s, n):
    r = valid_upto(s, n); return r is None

@L
def L01(): return res(all(order_ok(x, 4, 1) for x in (A,B,C,D,N)) and not any(order_ok(A, 4, m) for m in (0, 2)), "(A)-(9) true in the 4-point order with the 2nd argument in the middle; (A) false with the 1st or 3rd there")
@L
def L02(): return res(order_ok(A), "(A) true in every linear order (4 points suffice)")
@L
def L03(): return res(order_ok(B), "(B) true in every linear order")
@L
def L04():
    p = re.findall(r"Zw\((.),(.),(.)\)", B); return res(set(p) == set(itertools.permutations("abc")) and len(p) == 6, "the disjuncts of (B) are the 6 permutations of a,b,c, each once")
@L
def L05(): return res(order_ok(C), "(C) true in every linear order")
@L
def L06(): return res(order_ok(D), "(D) true in every linear order")
@L
def L07(): return res(order_ok(N) and same(N.split(" -> ")[0], six), "(9) true in every linear order; its premise is the 6 inequalities of 4 things")
@L
def L08(): return res(all(order_ok(x) for x in EQ), "the 4 equality axioms true when = is identity")
@L
def L09():
    ok = [derive(p, c) is None for p, c in (([E1,E2],"a = b -> b = a"), ([E1,E2],"a = b -> (b = c -> a = c)"), (EQ+[A],"a = b -> (Zw(c,d,a) -> Zw(c,d,b))"))]
    no = derive(EQ, "a = b -> (Zw(c,d,a) -> Zw(c,d,b))") is not None
    return res(all(ok), "symmetry, transitivity, replacement in 3rd place (by (A)) derived; without (A) the 3rd place fails: %s" % no)
@L
def L10(): return res(derive(EQ+[A,B1],B) is None and derive(EQ+[A,B],B1) is None, "(B) and (B') derivable from each other with (A)")
@L
def L11(): return res(derive(EQ+[C,D],C1) is None and derive([C1],C) is None, "(C') from (C),(D); (C) from (C'); (C') from (C) without (D): %s" % (derive(EQ+[A,B,C,N],C1) is None))
@L
def L12(): return d(EQ+[D], D1, "(D') from (D)")
@L
def L13(): return d(EQ+[A,C1,D1], D, "(D) from (A),(C'),(D') and equality")
@L
def L14(): return res(derive(EQ+[D,N],N1) is None and derive([N1],N) is None, "(9') from (9),(D); (9) from (9')")
@L
def L15():
    o, n = EQ+[A,B,C,D,N], EQ+[A,B1,C1,D1,N1]
    return res(all(derive(o,x) is None for x in n) and all(derive(n,x) is None for x in o), "each axiom of either system derived from the other system")
@L
def L16():
    r = d(EQ+[A,B1,C1,D1,N1], r01, "derived from the simplified axioms"); return r
@L
def L17(): return res(inst(r02, A, {}), "is (A)")
@L
def L18(): return res(inst(r03, A, dict(a="b", b="a", c="d")), "(A) with a:=b, b:=a, c:=d, sign for sign")
@L
def L19(): return res(prop([r02,r03,r05], r07), "row 7 propositionally from rows 2, 3, 5")
@L
def L20(): return res(inst(r10, E3, dict(a="c", b="d", c="b", d="a")), "third equality axiom with a:=c, b:=d, c:=b, d:=a, sign for sign")
@L
def L21(): return res(inst(r12, C1, dict(a="d", c="a")), "(C') with a:=d, c:=a, sign for sign")
@L
def L22(): return res(same(r10, r13), "importation, equivalent")
@L
def L23(): return res(prop([r12,r13], r15), "chain inference")
@L
def L24(): return res(same(r15, r16), "contraposition and De Morgan, equivalent")
@L
def L25(): return res(same(r16, r17), "equivalent")
@L
def L26(): return res(same(r17, r18) and F(r18) == F(r05), "importation, equivalent; row 18 is row 5 sign for sign")
@L
def L27(): return res(derive(EQ+[A,D],r20) is not None and prop([r07, D, ren(D, dict(a="b", b="a", c="d")), "a = b -> b = a", "b = a -> a = b", "c = a -> a = c", "a = c -> c = a"] + ["d = a -> a = d","a = d -> d = a","d = b -> b = d","b = d -> d = b"], r20), "from (D) twice, row 7 and symmetry of =; (D) without row 7 would not do")
@L
def L28(): return res(prop([A, ren(C1, dict(a="c", c="a")), ren(A, dict(a="b", b="a"))], r22), "chain: (A), (C') with a,c exchanged, (A) contraposed")
def swapped(m, ax=N):
    f = ren(ax, m); return ("imp", ("and", f[1], f[2][1]), f[2][2])
@L
def L29():
    ok = same(normeq(swapped(dict(c="d", d="c"))), normeq(F(s02)))
    return res(ok, "(9) with c,d exchanged is %sthe formula of page 57 rows 1-2; it gives %s" % ("" if ok else "not ", show(swapped(dict(c="d", d="c"))[2])))
@L
def L30():
    pas = []
    for p in itertools.permutations("abcd"):
        m = dict(zip("abcd", p))
        if same(normeq(swapped(m)), normeq(F(s02))): pas.append("".join(p))
    m = dict(a="b", b="a", c="d", d="c")
    ok = pas == ["badc"] and prop([normeq(ren(N, m))], normeq(F(s02))) and prop([normeq(ren(N1, m))], normeq(F(s02)))
    return res(ok, "of 24 permutations of the letters in (9) these give rows 1-2: abcd -> %s; also from (9')" % ",".join(pas))
@L
def L31(): return res(same(s02, s03), "equivalent propositionally")
@L
def L32(): return res(prop([r20, r22, s03], s04) and F(s04) == F(r01), "propositionally from 56 rows 20-22 and 57 row 3; is the formula of 56 row 1")
@L
def L33():
    def wf(t):
        try: parse(t); return True
        except ValueError: return False
    return res(wf("A)r)"), "left side as typed well formed: %s; A(r): %s" % (wf("A)r)"), wf("A(r)")))
@L
def L34(): return res(put(s14, "r = c") == F(s17), "substitution gives row 17 sign for sign")
@L
def L35(): return res(put(s14, "Zw(r,c,d)") == F(s19), "substitution gives row 19 sign for sign")
@L
def L36(): return res(put(s14, "Zw(c,r,d)") == F(s21), "substitution gives row 21 sign for sign")
@L
def L37():
    third = put(s14, "Zw(c,d,r)"); sym = put(s14, "r = a")
    return res([F(x) for x in (s17,s19,s21)] == [F(x) for x in (E2,E3,E4)] and prop([sym, E1], "a = b -> b = a"), "rows 17,19,21 are the equality axioms of page 55; symmetry with A(r): r = a; 3rd place too: " + show(third))
@L
def L38(): return res(v(s14, 3) and v("a = a", 3), "valid (2 variables: 2 elements suffice), checked to 3")
@L
def L39(): return res(v("(all x. (P(x) -> B)) <-> ((ex x. P(x)) -> B)", 3) and not v("(all x. (P(x) -> B)) <-> ((all x. P(x)) -> B)", 3), "general validity of P(a)->B is (Ex)P(x)->B, not (x)P(x)->B; valid to 3 (2 suffice)")
@L
def L40(): return res(not v("(all x. (P(x) -> Q(x))) <-> ((ex x. P(x)) -> (ex x. Q(x)))", 3) and not v("(all x. (P(x) -> Q(x))) <-> ((all x. P(x)) -> (all x. Q(x)))", 3) and v("(all x. (P(x) -> Q(x))) <-> ~(ex x. (P(x) & ~Q(x)))", 3), "same thing a on both sides: no a with P and not Q; both looser versions refuted")
@L
def L41(): return res(v("(all x. ~P(x)) <-> ~(ex x. P(x))", 3) and not v("(all x. ~P(x)) <-> ~(all x. P(x))", 3), "for no a P(a); not the same as: not for all a")
@L
def L42():
    ok = v("(all a. P(a)) <-> (all x. P(x))", 3) and taut("A -> ((B | ~B) -> A)") and taut("((B | ~B) -> A) -> A")
    return res(ok and not v("P(a) -> (all x. P(x))", 3), "as a rule sound both ways; the formula P(a) -> (x)P(x) is refuted")
@L
def L43(): return res(v("(all x. (P(x) -> Q(x))) -> ((all x. P(x)) -> (all x. Q(x)))", 4) and prop(["Zw(x,x,x) -> P(a)", "P(a) -> Q(a)"], "Zw(x,x,x) -> Q(a)"), "valid to 4 (2 predicates: 4 suffice, a proof); chain with row 23 then rule of row 25")
@L
def L44():
    c = counter("A | B -> A"); return res(c is None, "counter " + str(c) + "; repairs of the one connective that hold: " + ", ".join(k for k in ("A & B -> A", "(A <-> B) -> A", "(A -> B) -> A") if taut(k)))
@L
def L45(): return res(v("(all x. P(x)) -> P(a)", 3), "valid (1 predicate: 2 suffice), checked to 3")
@L
def L46(): return res(v("(all x. (C -> Q(x))) <-> (C -> (all x. Q(x)))", 3) and not v("(all x. (P(x) -> Q(x))) -> (P(a) -> (all x. Q(x)))", 3), "sound for a premise without a; refuted when the premise contains a")
@L
def L47(): return res(equiv("U -> V -> B", "U & V -> B"), "grouped to the right equivalent; grouped to the left: %s" % equiv("(U -> V) -> B", "U & V -> B"))
@L
def L48(): return res(v("(all x. (U & V -> Q(x))) <-> (U & V -> (all x. Q(x)))", 3), "instance of the rule of rows 24-25 left")
@L
def L49(): return res(equiv("U & V -> B", "U -> (V -> B)"), "exportation")
