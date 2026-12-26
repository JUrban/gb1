from base import *
P42 = "42"
CDROP = "the table of p. 41 without the value c"


@claim(P42, "r01.4", "table", "The negation table completes the valuation: w->Av-A and A&-A->f (with f->A, A->w) also take the value w.",
       "p. 41 table, -w=f -f=w -a=b -b=c -c=a: 'w -> A | ~A', 'A & ~A -> f', 'f -> A', 'A -> w' always w", note="the four formulas stand at the foot of p. 41")
def _():
    T = tables(V5, NEG); bad = [x for x in V5 if T["imp"]["w", T["or"][x, NEG[x]]] != "w" or T["imp"][T["and"][x, NEG[x]], "f"] != "w"
                                or T["imp"]["f", x] != "w" or T["imp"][x, "w"] != "w"]
    good = 0
    for v in itertools.product(V5, repeat=5):
        n = dict(zip(V5, v))
        good += all(T["or"][x, n[x]] == "w" and T["and"][x, n[x]] == "f" for x in V5)
    return not bad, f"no exception among 5 values; {good} of 3125 negation tables do this, the page's is one of them"


@claim(P42, "r01.4", "other", "With this negation the independence result of p. 41 is untouched: I, II 1), 2), III keep the value w, the rules preserve it, II 3) and the distributive formulas fail.",
       "matrix_taut on five values for I, II 1 2, III 1-3; rules_ok; II 3) and distributive formulas not w", note="claim carried over from p. 41 r23, needed for r01")
def _():
    T = tables(V5, NEG); ok = all(matrix_taut(s, T, "w", V5) is None for s in AX_I + AX_II + AX_III + [III3]) and rules_ok(T, V5)
    d = [matrix_taut(s, T, "w", V5) for s in DIST[:2]]; t = matrix_taut(II3, T, "w", V5)
    return ok and t is not None and all(d), "nine formulas always w, detachment and both schemata preserve w; II 3) and both distributive formulas take other values"


def ii3_from(P, ab_c):
    """from |- A->(B->A&B) to II 3) by I"""
    A, B, C = parse("A"), parse("B"), parse("C")
    return derive(P, [imp(A, B), imp(A, C), A], ap(("p", ab_c), ap(("h", 0), ("h", 2)), ap(("h", 1), ("h", 2))))


def ii3_with_v(v):
    P = Proof(AX_I + AX_II + v, ("and",))

    def core(A, B):
        nA, nB = ("not", A), ("not", B)
        def con(p): return P.mp(P.ax(AX_V[0], A=p[1], B=p[2]), p)
        def dn(a):                                     # a -> --a
            if AX_V[1] in v: return P.ax(AX_V[1], A=a)
            nn = ("not", ("not", a))                   # a -> (-a -> --a) -> --a
            q = P.chain(P.ax(AX_I[0], A=a, B=("not", a)), P.ax(AX_V[0], A=("not", a), B=a))
            return P.chain(q, P.ax(AX_V_ALT[1], A=("not", a)))
        # 1  -A -> (A -> -B)
        s = P.chain(P.ax(AX_I[0], A=A, B=("not", nB)), P.ax(AX_V[0], A=("not", nB), B=A))       # A -> (-A -> ---B)
        s = derive(P, [nA, A], ap(("p", P.ax(AX_V[2], A=nB)), ap(("p", s), ("h", 1), ("h", 0))))
        c = ("not", imp(A, nB))
        toA = P.chain(con(s), P.ax(AX_V[2], A=A))                                              # C -> A
        toB = P.chain(con(P.ax(AX_I[0], A=nB, B=A)), P.ax(AX_V[2], A=B))                       # C -> B
        both = P.rule_and(toA, toB)
        t = derive(P, [A, imp(A, nB)], ap(("h", 1), ("h", 0)))                                 # A -> ((A->-B)->-B)
        t = P.chain(t, P.ax(AX_V[0], A=imp(A, nB), B=nB))                                      # A -> (--B -> C)
        dnB = dn(B)
        return derive(P, [A, B], ap(("p", both), ap(("p", t), ("h", 0), ap(("p", dnB), ("h", 1)))))
    f = core(parse("B"), parse("C"))
    return P, ii3_from(P, f)


@claim(P42, "r02-r03", "provable", "If the formulas V are added (to I, II 1), 2), the schema for &), II 3) becomes derivable.",
       "Hilbert proof of '(A -> B) -> ((A -> C) -> (A -> B & C))' built and checked line by line; axioms I, II 1 2, V; detachment, schema & on proved lines only",
       note="the page gives no proof; the derivation is in the checks (p42.ii3_with_v)")
def _():
    out = []
    for v in (AX_V, AX_V_ALT):
        P, f = ii3_with_v(v)
        if f != parse(II3): return False, "wrong end formula"
        out.append(len(P.lines))
    return True, f"proof found and checked: {out[0]} lines with V 2 as A->--A, {out[1]} lines with V 2 as (A->-A)->-A"


@claim(P42, "r02-r03", "other", "Consistency of r02 with the valuation: no negation table on the five values can make all of V take the value w.",
       "all 3125 negation tables on w,f,a,b,c (and 256 on w,f,a,b) against V 1-3", note="must be so if V makes II 3) derivable and the table refutes II 3)")
def _():
    n = 0
    for V in (V5, V4):
        for v in itertools.product(V, repeat=len(V)):
            T = tables(V, dict(zip(V, v)))
            n += all(matrix_taut(s, T, "w", V) is None for s in AX_V)
    return n == 0, f"{n} negation tables satisfy V"


@claim(P42, "r02.3", "reading", "The group named is V, not IV: is the calculation sensitive to it?",
       "II 3) from I, II 1 2, IV and the schema &: Hilbert proof built and checked", earlier="allowed", status="holds as read",
       note="first: keep V. The calculation does not choose: IV gives II 3) as well (C := A~(A->B)). The result of p. 41 therefore needs IV to be absent")
def _():
    P = Proof(AX_I + AX_II + AX_IV, ("and",)); A, B = parse("B"), parse("C"); ab = imp(A, B); c = ("iff", A, ab)
    x = derive(P, [c], ap(("p", P.ax(AX_I[1], A=A, B=B)),
                          ap(("p", P.ax(AX_IV[0], A=A, B=ab)), ("h", 0))))                      # C -> (A->B)
    a = derive(P, [c], ap(("p", P.ax(AX_IV[1], A=A, B=ab)), ("h", 0), ap(("p", x), ("h", 0))))   # C -> A
    b = derive(P, [c], ap(("p", x), ("h", 0), ap(("p", a), ("h", 0))))                          # C -> B
    both = P.rule_and(a, b)
    k1 = P.ax(AX_I[0], A=ab, B=A); k2 = P.ax(AX_I[0], A=A, B=ab); k3 = P.ax(AX_I[0], A=B, B=A)
    f = derive(P, [A, B], ap(("p", both), ap(("p", P.ax(AX_IV[2], A=A, B=ab)), ap(("p", k1), ap(("p", k3), ("h", 1))), ap(("p", k2), ("h", 0)))))
    return ii3_from(P, f) == parse(II3), f"both readings are true: with IV a checked proof of {len(P.lines)} lines"


def four():
    T = tables(V4)
    closed = all(z in V4 for k in T.values() for z in k.values())
    return T, closed and all(matrix_taut(s, T, "w", V4) is None for s in AX_I + AX_II + AX_III + [III3]) and rules_ok(T, V4)


@claim(P42, "r04-r09", "other", "Adding the distributive formulas does not suffice to derive II 3); r06 as transcribed ('scheitert') denies it, since the calculation offered succeeds.",
       "claim as transcribed: 'the valuation without c fails to show that II 3) is not derivable', i.e. NOT(I, II 1 2, III, distributive formulas always w, rules preserve w, II 3) not always w)",
       repair="r06.2: scheitert -> zeigt", ink="shown 95", status="holds with a change the ink shows", earlier="required",
       note="first: doubt 'zeigt', already on record at the head of the page, so not entered again in changes.tsv; T row")
def _():
    T, ok = four(); ok = ok and all(matrix_taut(s, T, "w", V4) is None for s in DIST) and matrix_taut(II3, T, "w", V4) is not None
    return not ok, "the demonstration succeeds on four values, so it does not fail; with 'zeigt' the sentence is true"


@claim(P42, "r07-r08", "table", "The value c can be left out: the remaining four values are closed and keep all that the valuation is for.",
       CDROP + ": closure, I, II 1 2, III 1-3 always w, rules_ok")
def _(): return four()[1], "closed under ->, &, v; nine formulas always w; detachment and both schemata preserve w"


@claim(P42, "r08.7-r09.2", "table", "Without c the formulas of the distributive law always take the value w.",
       CDROP + ": 'A & (B | C) -> (A & B) | (A & C)', '(A | B) & (A | C) -> A | (B & C)' and their converses", note="with c both formulas of p. 41 fail, so dropping c is needed")
def _():
    T = tables(V4); return all(matrix_taut(s, T, "w", V4) is None for s in DIST), "all four always w on 64 assignments"


@claim(P42, "r09.3-r10", "table", "The formula II 3) does not always take the value w (four values).", CDROP + ": '" + II3 + "' takes a value other than w",
       note="formula of r10 is II 3) of p. 22 sign for sign and a two-valued tautology")
def _():
    T = tables(V4); bad = [v for v in itertools.product(V4, repeat=3) if tv(II3, T, **dict(zip("ABC", v))) != "w"]
    g = from_tex(r"$(A \seq B) \seq((A \seq C) \seq(A \seq B\,\&\,C))$")
    return bool(bad) and parse(g) == parse(II3) and taut(II3), f"{len(bad)} of 64 assignments (A,B,C) refute it: " + " ".join("".join(b) for b in bad)


@claim(P42, "r11-r13.1", "step", "Putting A=w, B=a, C=b in II 3) gives (w->a)->((w->b)->(w->a&b)).", "subst(II 3), A:=w, B:=a, C:=b) = '(w -> a) -> ((w -> b) -> (w -> a & b))'")
def _(): return subst(II3, dict(A="w", B="a", C="b")) == parse("(w -> a) -> ((w -> b) -> (w -> a & b))"), "the same formula sign for sign"


@claim(P42, "r11.3+", "reading", "The first line of the substitution is A = w (missing in the transcribed row, standing in r12).",
       "from r12.11 the only substitution for A, B, C in II 3)", earlier="required", note="first: doubt A = w, entered there; r12 already carries it, so not entered again")
def _():
    m = instance_of("(w -> a) -> ((w -> b) -> (w -> a & b))", II3)
    return m == dict(A="w", B="a", C="b"), "matching gives A:=w, B:=a, C:=b and nothing else"


@claim(P42, "r12.11-r13.2", "step", "By w->x = x the formula becomes a->(b->a&b).", "value of '(w -> a) -> ((w -> b) -> (w -> a & b))' = value of 'a -> (b -> a & b)', and w->x = x for all x")
def _():
    T = tables(V5); v = dict(w="w", a="a", b="b")
    x, y = tv("(w -> a) -> ((w -> b) -> (w -> a & b))", T, **v), tv("a -> (b -> a & b)", T, **v)
    return x == y and all(T["imp"]["w", z] == z for z in V5), f"both {x}; w->x = x for all five values"


@claim(P42, "r14", "table", "a->(b->f) = a->f = f, so II 3) takes the value f.", "'a -> (b -> f)', 'a -> f' and 'a & b' all have the value f in the table")
def _():
    T = tables(V4); v = dict(w="w", f="f", a="a", b="b"); r = [tv(s, T, **v) for s in ("a & b", "b -> f", "a -> (b -> f)", "a -> f")]
    return r == ["f"] * 4, "a&b = b->f = a->(b->f) = a->f = f"


@claim(P42, "r15.6", "table", "The formula III 3), by contrast, is not refuted: it always takes the value w.", "matrix_taut('" + III3 + "') on four and five values")
def _(): return all(matrix_taut(III3, tables(V), "w", V) is None for V in (V4, V5)) and taut(III3), "w on 64 and on 125 assignments"


@claim(P42, "r16", "step", "A=f, B=a, C=b is the corresponding (dual) substitution to A=w, B=a, C=b.", "the exchange w<->f, a<->a, b<->b turns & into v on four values and carries (w,a,b) into (f,a,b)")
def _():
    T = tables(V4); d = dict(w="f", f="w", a="a", b="b")
    return all(d[T["and"][x, y]] == T["or"][d[x], d[y]] for x in V4 for y in V4) and [d[x] for x in "wab"] == list("fab"), "w<->f is a dual automorphism of &, v; it carries w,a,b to f,a,b"


@claim(P42, "r17", "step", "The substitution gives (a->f)->((b->f)->(avb->f)).", "subst(III 3), A:=f, B:=a, C:=b)")
def _(): return subst(III3, dict(A="f", B="a", C="b")) == parse("(a -> f) -> ((b -> f) -> (a | b -> f))"), "the same formula sign for sign"


@claim(P42, "r18", "table", "= f->(f->(w->f)) = f->(f->f) = f->w = w.", "each member evaluated, and each inner replacement: a->f=f, b->f=f, avb=w, w->f=f, f->f=w, f->w=w")
def _():
    T = tables(V4); v = dict(w="w", f="f", a="a", b="b")
    inner = [tv(s, T, **v) for s in ("a -> f", "b -> f", "a | b", "w -> f", "f -> f", "f -> w")]
    ch = [tv(s, T, **v) for s in ("(a -> f) -> ((b -> f) -> (a | b -> f))", "f -> (f -> (w -> f))", "f -> (f -> f)", "f -> w")]
    return inner == list("ffwfww") and ch == ["w"] * 4, "six inner values f f w f w w, all four members w"


@claim(P42, "r19", "other", "In this respect there is no duality: the schema replaces III 3) but not II 3).",
       "Hilbert proof of III 3) from I, III 1 2 and the schema v; II 3) not derivable from I, II 1 2 and the schema & (table)", note="positive half proved on p. 40-41, recomputed here")
def _():
    P = Proof(AX_I + AX_III, ("or",)); A, B, C = map(parse, "ABC"); ba, ca = imp(B, A), imp(C, A)
    p = P.rule_or(derive(P, [B, ba, ca], ap(("h", 1), ("h", 0))), derive(P, [C, ba, ca], ap(("h", 2), ("h", 0))))
    f = derive(P, [ba, ca, ("or", B, C)], ap(("p", p), ("h", 2), ("h", 0), ("h", 1)))
    return f == parse(III3) and four()[1] and matrix_taut(II3, tables(V4), "w", V4) is not None, f"III 3) proved in {len(P.lines)} checked lines; II 3) refuted by the table"


# ---- Lewis: '-' ordinary negation, '~' impossibility; frames of 1 to 3 worlds, reflexive
def frames(n):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    for bits in itertools.product((0, 1), repeat=len(pairs)):
        yield {(i, i) for i in range(n)} | {p for p, b in zip(pairs, bits) if b}


def lewis(test):
    """first model (worlds, relation, p, q, world) in which test(neg, impossible, p, q) is false"""
    for n in (1, 2, 3):
        W = range(n)
        for R in frames(n):
            def neg(X): return frozenset(set(W) - X)
            def nope(X): return frozenset(w for w in W if not any((w, u) in R and u in X for u in W))
            for bp in itertools.product((0, 1), repeat=n):
                for bq in itertools.product((0, 1), repeat=n):
                    p = frozenset(i for i in W if bp[i]); q = frozenset(i for i in W if bq[i])
                    if not test(neg, nope, p, q): return n, sorted(R), sorted(p), sorted(q)
    return None


def strict(neg, nope, p, q): return nope(neg(neg(p) | q))          # necessarily (p materially implies q)


@claim(P42, "r20.3-r21", "other", "Two different negations: -p ordinary negation, ~p impossibility; the second is the stronger.",
       "reflexive frames to 3 worlds: ~p always included in -p, and not conversely", note="no countermodel up to 3 worlds; the inclusion is immediate from reflexivity")
def _(): return lewis(lambda n, i, p, q: i(p) <= n(p)) is None and lewis(lambda n, i, p, q: n(p) <= i(p)) is not None, "~p implies -p, no countermodel up to 3 worlds; converse refuted with 2 worlds"


@claim(P42, "r22.3", "equivalence", "Strict implication is ~(p&~q) as transcribed, i.e. the necessity of the material implication.",
       "reflexive frames to 3 worlds: '~(p & ~q)' = 'necessarily (p materially implies q)'", repair="r22.3: ~(p & ~q) -> ~(p & -q)", ink="shown 97",
       status="holds with a change the ink shows", earlier="required", note="first and asked (both readers) propose the same; T row, hence doubt")
def _():
    m = lewis(lambda n, i, p, q: i(p & i(q)) == strict(n, i, p, q))
    return m is None, "same as material necessity" if m is None else f"countermodel with {m[0]} worlds: q false but possible"


@claim(P42, "r22.3", "reading", "Proposal ~(p&-q) for strict implication.", "the four ways to put '-' and '~' in the two places, each against 'necessarily (p materially implies q)', frames to 3 worlds",
       earlier="required", status="holds with a change the ink shows", ink="shown 97", repair="r22.3: ~(p & ~q) -> ~(p & -q)",
       note="asked: reader 1 96, reader 2 96, the same formula; no countermodel up to 3 worlds, and true by the definition of ~")
def _():
    g = [a + "(p&" + b + "q)" for a in "-~" for b in "-~"
         if lewis(lambda n, i, p, q: (i if a == "~" else n)(p & (i if b == "~" else n)(q)) == strict(n, i, p, q)) is None]
    return g == ["~(p&-q)"], "of four forms only " + ", ".join(g) + " passes"


@claim(P42, "r23-r24", "equivalence", "Material implication is -(p&-q).", "equiv('~(p & ~q)', 'p -> q'), here ~ the checker's ordinary not")
def _(): return equiv("~(p & ~q)", "p -> q"), "two-valued equivalence with p->q"


@claim(P42, "r25", "other", "(struck out) This too does not give the usual meaning of the hypothetical sentence.", "-", note="cancelled on the paper; a judgement about usage")
def nc(): return "judgement about ordinary meaning, and struck out"
