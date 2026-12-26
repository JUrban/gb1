from base import *
P = "98"
nA = lambda A, x: x not in A


@claim(P, "r03-r05", "axiom", "The three axioms can be satisfied together, and they fix the value.", "for every A exactly one number e satisfies (I), (II), (III): the least with A, or 0", note="consistent with r04 having <= ; with < no nonempty A would have a value")
def a(): return num(lambda A: cands(A) == [min(A) if A else 0])


@claim(P, "r04", "other", "The struck first form (no number below eps has A) says the same as the form that replaced it.", "for all A, e: ((b)(b<e -> not Ab)) <-> ((b)(Ab -> e<=b))", note="uses only that b<e is the negation of e<=b")
def a(): return num(lambda A: all(all(imp(b < e, b not in A) for b in R) == all(imp(b in A, e <= b) for b in R) for e in R))


EQ = "A = B as sets, ea and eb chosen independently among the values the axioms allow: "


@claim(P, "r07.2", "provable", "Equality of choice is provable from the three axioms.", EQ + "ea = eb")
def a(): return pairs(lambda A, B, ea, eb, b: ea == eb)


@claim(P, "r09.1", "step", "Left half: contraposition of the first axiom.", "(P -> Q) -> (~Q -> ~P), P=Ab, Q=A(eps A)")
def a(): return tt("(P -> Q) -> (~Q -> ~P)")


@claim(P, "r09.1", "step", "Right half: contraposition of the third axiom.", "(~Z -> Q) -> (~Q -> Z), Z: eps A = 0")
def a(): return tt("(~Z -> Q) -> (~Q -> Z)")


@claim(P, "r10-r11", "step", "Left column: under the assumption the negation passes to Bb, then to B(eps B).", EQ + "ea not in A -> b not in B; and ea not in A -> eb not in B")
def a(): return pairs(lambda A, B, ea, eb, b: imp(nA(A, ea), nA(B, b) and nA(B, eb)))


@claim(P, "r10-r11", "step", "Right column: then eps B = 0.", EQ + "ea not in A -> eb not in B, and eb not in B -> eb = 0")
def a(): return pairs(lambda A, B, ea, eb, b: imp(nA(A, ea), nA(B, eb)) and imp(nA(B, eb), eb == 0))


@claim(P, "r13.1", "step", "If A does not hold of eps A, both values are equal (both 0).", "(~P -> X = 0) & (~P -> Y = 0) -> (~P -> X = Y)")
def a(): return fo("(~P -> x = z) & (~P -> y = z) -> (~P -> x = y)", 3)


@claim(P, "r15.1", "step", "Second axiom with eps B for b.", "for all A, B (not only equivalent ones): eb in A -> ea <= eb", note="the assumption is not needed here")
def a():
    for A in SETS:
        for B in SETS:
            if min(B, default=0) in A and not all(ea <= min(B, default=0) for ea in cands(A)): return "FAIL", "-"
    return "PASS", f"all pairs of sets, numbers < {N}"


@claim(P, "r14.1", "step", "If A does not hold of eps B, then B does not hold of eps B, and the values are equal.", EQ + "eb not in A -> eb not in B, and eb not in B -> ea = eb", note="r13 with A and B exchanged")
def a(): return pairs(lambda A, B, ea, eb, b: imp(nA(A, eb), nA(B, eb)) and imp(nA(B, eb), ea == eb))


@claim(P, "r16.1", "step", "The same for B and eps A, both halves.", EQ + "ea in B -> eb <= ea; ea not in B -> ea = eb")
def a(): return pairs(lambda A, B, ea, eb, b: imp(ea in B, eb <= ea) and imp(nA(B, ea), ea == eb))


@claim(P, "r17.1", "step", "If both hold, the values are equal, by antisymmetry.", "(P -> x<=y) & (Q -> y<=x) & antisymmetry -> (P & Q -> x = y)")
def a(): return fo("(P -> L(x,y)) & (Q -> L(y,x)) & (all a. all b. (L(a,b) & L(b,a) -> a = b)) -> (P & Q -> x = y)", 3)


@claim(P, "r13-r17", "step", "The cases of r14, r16 and r17 are complete.", "(~P -> E) & (~Q -> E) & (P & Q -> E) -> E", note="P: A(eps B), Q: B(eps A), E: the two values are equal; the page does not state this last step")
def a(): return tt("(~P -> E) & (~Q -> E) & (P & Q -> E) -> E")


@claim(P, "r19.8", "arithmetic", "The added axiom is true of the numbers.", "a /= 0 -> a = (delta a)+1 for a < 50, delta a = max(a-1,0)")
def a(): return ("PASS", "a < 50") if all(imp(a != 0, a == max(a - 1, 0) + 1) for a in range(50)) else ("FAIL", "-")


@claim(P, "r22.1-3", "reading", "The two cases of r22 are complete by the added axiom, for the least number without A.", "(~Z -> S) -> (Z | S), Z: e = 0, S: e = (delta e)'",
       repair=r"r22.3: $, \varepsilon_a \overline{A}a = (\delta(\varepsilon_a \overline{A}a))'$ -> $\varepsilon_a \overline{A}a = (\delta(\varepsilon_a \overline{A}a))'$", ink="shown 90",
       status="holds with a change the ink shows", earlier="allowed", note="first: one comma typed twice; no calculation is sensitive to it. r21 begins the list and breaks off after the first case, so = 0 is right in both rows")
def a(): return tt("(~Z -> S) -> (Z | S)")


@claim(P, "r23.6", "step", "First axiom for not-A, turned round.", "(~P -> ~Q) -> (Q -> P), P=Ab, Q=A(eps not-A)")
def a(): return tt("(~P -> ~Q) -> (Q -> P)")


@claim(P, "r24.1-4", "step", "In the first case A0 gives A(eps not-A), and so Ab.", "e = z & P(z) & (P(e) -> P(b)) -> P(b)")
def a(): return fo("e = z & P(z) & (P(e) -> P(b)) -> P(b)", 4)


def dl(a): return max(a - 1, 0)


def dd(a, b):                  # the recursion of page 116: d(a,0)=a, d(a,b')=delta d(a,b)
    for _ in range(b): a = dl(a)
    return a


@claim(P, "r25-r26", "arithmetic", "For a other than 0 the difference of a and its predecessor is 1.", "d(a,delta a) = d((delta a)',delta a) = d(1,0) = 1 /= 0 for 0<a<40, d computed by the recursion of page 116")
def a(): return ("PASS", "0 < a < 40") if all(dd(a, dl(a)) == dd(dl(a) + 1, dl(a)) == dd(1, 0) == 1 for a in range(1, 40)) else ("FAIL", "-")


# numbers with one more element w at the end: w' = w, delta w = w
W = 10 ** 9
EL = list(range(9)) + [W]
def s(a): return W if a == W else a + 1
def d1(a): return W if a == W else dl(a)
def d2(a, b): return (0 if a == W else 0) if b == W else (W if a == W else dd(a, b))
def add(a, b): return W if W in (a, b) else a + b


def basics():
    ok = all(s(a) != 0 and d1(s(a)) == a and imp(a != 0, a == s(d1(a))) and d2(a, 0) == a and add(a, 0) == a and d2(0, a) == 0 and d2(a, a) == 0 for a in EL)
    ok &= all(d2(a, s(b)) == d1(d2(a, b)) and add(a, s(b)) == s(add(a, b)) and d2(s(a), s(b)) == d2(a, b) and (d2(a, b) == 0) == (a <= b) for a in EL for b in EL)
    EL2 = list(range(6)) + [W]                           # every set has a least element in the order d2 = 0; so (I)-(III) hold
    for m in range(2 ** 7):
        A = [x for i, x in enumerate(EL2) if m >> i & 1]; e = min(A) if A else 0
        ok &= all(d2(e, b) == 0 for b in A) and (not A or e in A) and (e == 0 or e in A)
    return ok


@claim(P, "r25.6", "step", "The second equation of r25 follows from the recursion equations for the difference without induction (as the claim of r19 needs).",
       "in the numbers with one more element w, w'=w, delta w=w, d(w,w)=d(n,w)=0, d(w,n)=w: axioms (I)-(III) for all sets, a/=0 -> a=(delta a)', the recursions of delta, d and + hold; does d((delta a)',delta a)=d(1,0) hold?",
       repair="none in the reading", ink="-", status="fails on the paper",
       note="gap in the argument, no fault of reading: the general law d(a+c,b+c)=d(a,b), proved by induction on page 116, is needed. Even d(a',b')=d(a,b) added as an axiom does not help, for it holds in this model (against the note of the first reader on S16). Limit: a model for these functions only; the general recursion schema excludes it (L91)")
def a():
    if not basics(): return "PASS", "no model: a basic equation fails"
    bad = [a for a in EL if a != 0 and d2(s(d1(a)), d1(a)) != d2(1, 0)]
    return ("FAIL", "all axioms hold in the model, equation fails at w") if bad == [W] else ("PASS", str(bad))


@claim(P, "r19", "provable", "The induction schema can be dispensed with if the axiom of r19 is added (to the three axioms and the recursions of delta, difference and sum).",
       "in the same model: is every set with A0 and Aa -> Aa' the whole?", repair="none in the reading", ink="-", status="open",
       note="A = the numbers without w is the counterexample, also A: a' /= a. The claim holds as soon as r27 is available (L96). Page 85 has a way without the difference: from eps = b' to not-Ab (L98). With the general recursion schema the model falls away, and the question is open")
def a():
    A = [a for a in EL if a != W]
    her = 0 in A and all(s(a) in A for a in range(10 ** 3) if a in A and s(a) in EL)
    return ("FAIL", "A = all but w is hereditary, w is outside") if basics() and her and W not in A else ("PASS", "-")


@claim(P, "r19", "other", "Control for the two lines before: the general recursion schema cannot be satisfied in that model.", "f(0)=0, f(a')=d(1,f(a)) needs a value x at w with x = d(1,x): there is none",
       note="PASS means that the model is excluded by the schema; so the refutation concerns the derivation from the recursions named, not the whole system of the lecture")
def a(): return ("PASS", "no such x among 0..8, w") if not any(d2(1, x) == x for x in EL) else ("FAIL", "-")


@claim(P, "r27.1", "step", "From r25-r26: a is not <= its predecessor, for a other than 0.", "d(a,delta a) /= 0 and (d(a,b)=0 <-> a<=b) for 0<a<40, b<40", note="the condition a /= 0 stands in r25")
def a(): return ("PASS", "a, b < 40") if all((dd(a, b) == 0) == (a <= b) for a in range(40) for b in range(40)) and all(not a <= dl(a) for a in range(1, 40)) else ("FAIL", "-")


@claim(P, "r28.1", "step", "Third axiom for not-A.", "for all A: e = eps(not-A) /= 0 -> e not in A")
def a(): return num(lambda A: all(imp(e != 0, e not in A) for e in cands(comp(A))))


@claim(P, "r29.1-3", "step", "By the hereditary property, turned round, not-A holds of the predecessor.", "(P(d) -> P(e)) & ~P(e) -> ~P(d), e = d'", note="e = (delta e)' is the second case of r22")
def a(): return tt("(P -> Q) & ~Q -> ~P")


@claim(P, "r30.1", "step", "Second axiom for not-A with the predecessor for b.", "for all A: delta e not in A -> e <= delta e, e = eps(not-A)")
def a(): return num(lambda A: all(imp(dl(e) not in A, e <= dl(e)) for e in cands(comp(A))))


def abstract(prem):
    """e = eps(not-A), s, d arbitrary functions, row of e in <= arbitrary, A arbitrary, on 1..3 things; element 0 is the zero"""
    k = 0
    for n in (1, 2, 3):
        D = range(n)
        for S in itertools.product(D, repeat=n):
            for dl_ in itertools.product(D, repeat=n):
                for A in itertools.product((0, 1), repeat=n):
                    if not A[0] or not all(imp(A[a], A[S[a]]) for a in D): continue
                    for e in D:
                        if any(not A[b] for b in D) and A[e]: continue             # (I)
                        if e != 0 and (A[e] or e != S[dl_[e]]): continue            # (III), added axiom
                        for le in itertools.product((0, 1), repeat=n):
                            if not all(imp(not A[b], le[b]) for b in D): continue   # (II)
                            if not prem(D, S, dl_, A, e, le): continue
                            k += 1
                            if not all(A): return "FAIL", f"n={n} A={A} e={e}"
    return "PASS", f"{k} structures with up to 3 things"


@claim(P, "r20-r30", "provable", "The whole derivation, given r27: from A0 and Aa -> Aa' one gets Ab for every b.",
       "(I)-(III) for not-A, added axiom at e, e/=0 -> not e<=delta e, A0, A hereditary give A everywhere; successor, delta, <= otherwise arbitrary",
       note="r27 is the only fact about the difference that is used")
def a(): return abstract(lambda D, S, d, A, e, le: imp(e != 0, not le[d[e]]))


@claim(P, "r30.5", "step", "Without r27 the contradiction is not reached: r27 is really needed.", "the same without the premiss r27 has a counterexample", note="PASS means that a counterexample exists")
def a():
    r = abstract(lambda *x: True)
    return ("PASS", "counterexample " + r[1]) if r[0] == "FAIL" else ("FAIL", "none")


@claim(P, "r25-r30", "other", "The way of page 85 needs no difference: with the property (e = b' -> not-A fails at b) in place of the second axiom the induction follows.",
       "(I), (III), added axiom, e = b' -> Ab for e = eps(not-A), A0, A hereditary give A everywhere", note="not on this page; shows how the claim of r19 is reached without the gap of r25")
def a(): return abstract(lambda D, S, d, A, e, le: all(imp(e == S[b], A[b]) for b in D))
