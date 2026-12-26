"""The derivations, as proof terms for kernel.py.  Each function returns a System in which the lemmas have been proved."""
from kernel import *
AX = {"I1": "A->(B->A)", "I2": "(A->(A->B))->(A->B)", "I3": "(A->(B->C))->(B->(A->C))", "I4": "(B->C)->((A->B)->(A->C))",
 "II1": "A&B->A", "II2": "A&B->B", "II3": "(A->B)->((A->C)->(A->B&C))", "III1": "A->A|B", "III2": "B->A|B", "III3": "(B->A)->((C->A)->(B|C->A))",
 "IV1": "(A<->B)->(A->B)", "IV2": "(A<->B)->(B->A)", "IV3": "(A->B)->((B->A)->(A<->B))",
 "V1": "(A->B)->(~B->~A)", "V2": "(A->~A)->~A", "V2b": "A->~~A", "V3": "~~A->A"}
K, S = "A->(B->A)", "(A->(B->C))->((A->B)->(A->C))"
W, C, B, SYL = AX["I2"], AX["I3"], AX["I4"], "(A->B)->((B->C)->(A->C))"
PE, CON = "((A->B)->A)->A", "(~A->~B)->(B->A)"
def ax(*names): return System(**{n: AX[n] for n in names})
def ks_from_I(T):
    T.prove("K", K, "I1"); T.prove("S", S, "I4 (I4 (I4 I2) I3) (I4 I4)"); return T
def I2_from_rest(T):
    """I2 from I1, I3, I4, V1, V2, V3: no use of I2, no deduction theorem"""
    T.prove("t1", "(A->(A->B))->(A->(~B->~A))", "I4 V1")
    T.prove("t2", "(A->(A->B))->(~B->(A->~A))", "I4 I3 t1")
    T.prove("t3", "(A->(A->B))->(~B->~A)", "I4 (I4 V2) t2")
    T.prove("t4", "(A->(A->B))->(~~A->~~B)", "I4 V1 t3")
    T.prove("t5", "A->~~A", "I4 V2 (I4 V1 I1)")
    T.prove("t6", "(~~A->~~B)->(~~A->B)", "I4 V3")
    T.prove("t7", "(~~A->B)->(A->B)", "I3 I4 t5")
    return T.prove("I2x", W, "I4 t7 (I4 t6 t4)")
def I3_from_rest(T):
    """I3 from I1, I4, V1, V2, V3: neither I2 nor I3 nor the deduction theorem"""
    T.prove("d", "A->~~A", "I4 V2 (I4 V1 I1)")
    T.prove("cm", "(~A->A)->A", "I4 V3 (I4 V2 V1)")
    T.prove("e", "A->(~A->B)", "I4 (I4 V3) (I4 V1 I1)")
    # rule R: from P and S->(P->Q) infer S->Q:   S->(~Q->~P), then S->(~Q->Q), then S->Q;  for P = A->~~A, S = ~~A->B:
    T.prove("r", "(~~A->B)->(A->B)", "I4 cm (I4 (I4 (e d)) (I4 V1 I4))")
    T.prove("con", CON, "I4 (I4 V3) (I4 r V1)")
    T.prove("m1", "A->((~B->~A)->(~B->B))", "I4 I4 e")
    T.prove("m2", "A->((~B->~A)->B)", "I4 (I4 cm) m1")
    # rule R again with P = V1: ((~B->~A)->B) -> ((A->B)->B)
    T.prove("m3", "((~B->~A)->B)->((A->B)->B)", "I4 cm (I4 (I4 (e V1)) (I4 V1 I4))")
    T.prove("mpp", "A->((A->B)->B)", "I4 m3 m2")
    T.prove("h", "B->((A->(B->C))->(A->C))", "I4 I4 mpp")
    T.prove("q", "(A->(B->C))->((B->((A->(B->C))->(A->C)))->(B->(A->C)))", "I4 I4 mpp")
    return T.prove("I3x", C, "I4 (mpp h) q")
def classical_neg(T, src):
    """lemmas on negation used in the completeness proof; T has K and S"""
    if src == "con":            # S III
        T.prove("efq", "~A->(A->B)", r"\n. con (K n)")
        T.prove("cm", "(~A->A)->A", r"\h. con (\n. efq n (h n)) (\z. z)")
        T.prove("dne", "~~A->A", r"\d. cm (\n. efq d n)")
        T.prove("dni", "A->~~A", "con dne")
        T.prove("mt", "(A->B)->(~B->~A)", r"\a. con (\z. dni (a (dne z)))")
    else:                       # V1 V2 V3
        T.prove("mt", AX["V1"], "V1"); T.prove("dne", AX["V3"], "V3")
        T.prove("dni", "A->~~A", r"\x. V2 (V1 (K x))")
        T.prove("efq", "~A->(A->B)", r"\n x. V3 (V1 (K n) (dni x))")
        T.prove("cm", "(~A->A)->A", r"\h. V3 (V2 (V1 h))")
    T.prove("Pe", PE, r"\h. cm (\n. h (efq n))"); return T
def kalmar(T, conn):
    """the step lemmas; F is the formula to be proved; 'X true' is (X->F)->F, 'X false' is X->F"""
    t, f = "((%s->F)->F)", "(%s->F)"
    L = lambda n, a, b, c, src: T.prove(n, "->".join([(t if a else f) % "A"] + ([(t if b else f) % "B"] if b is not None else []) + [c]), src)
    T.prove("imp_1", "((B->F)->F)->(((A->B)->F)->F)", r"\b k. b (\y. k (\x. y))")
    T.prove("imp_0", "(A->F)->(((A->B)->F)->F)", r"\a k. Pe (\g. k (\x. g (a x)))")
    L("imp10", 1, 0, "((A->B)->F)", r"\a b i. a (\x. b (i x))")
    if "~" in conn:
        L("not0", 0, None, "((~A->F)->F)", r"\a n. cm (\m. n (mt a m))")
        L("not1", 1, None, "(~A->F)", r"\a n. a (efq n)")
    if "&" in conn:
        T.prove("pair", "A->(B->A&B)", r"\x y. II3 (\z. x) (\z. y) (\z. z)")
        L("and11", 1, 1, "((A&B->F)->F)", r"\a b k. a (\x. b (\y. k (pair x y)))")
        T.prove("and0_", "(A->F)->(A&B->F)", r"\a c. a (II1 c)"); T.prove("and_0", "(B->F)->(A&B->F)", r"\a c. a (II2 c)")
    if "|" in conn:
        T.prove("or1_", "((A->F)->F)->((A|B->F)->F)", r"\a k. a (\x. k (III1 x))"); T.prove("or_1", "((B->F)->F)->((A|B->F)->F)", r"\a k. a (\x. k (III2 x))")
        L("or00", 0, 0, "(A|B->F)", "III3")
    if "<" in conn:
        T.prove("iff_i", "(A->B)->((B->A)->(A<->B))", "IV3")
        L("iff11", 1, 1, "(((A<->B)->F)->F)", r"\a b k. a (\x. b (\y. k (IV3 (\z. y) (\z. x))))")
        L("iff00", 0, 0, "(((A<->B)->F)->F)", r"\a b k. imp_0 a (\i. imp_0 b (\j. k (IV3 i j)))")
        L("iff10", 1, 0, "((A<->B)->F)", r"\a b i. a (\x. b (IV1 i x))"); L("iff01", 0, 1, "((A<->B)->F)", r"\a b i. b (\x. a (IV2 i x))")
    T.prove("cases", "(((A->F)->F)->F)->(((A->F)->F)->F)", r"\u. u"); return T
def two(f, v):
    k = f[0]
    if k == "var": return v[f[1]]
    if k == "not": return not two(f[1], v)
    a, b = two(f[1], v), two(f[2], v)
    return {"and": a and b, "or": a or b, "imp": not a or b, "iff": a == b}[k]
def atoms_(f): return {f[1]} if f[0] == "var" else set().union(*map(atoms_, f[1:]))
def prove_taut(T, s):
    """build a derivation of the identical formula s from T by the step lemmas and let the kernel check it"""
    G = parse(s); names = sorted(atoms_(G))
    def at(f, v):
        k = f[0]; val = two(f, v)
        if k == "var": return "h_" + f[1]
        if k == "not": return "(not%d %s)" % (two(f[1], v), at(f[1], v))
        a, b = two(f[1], v), two(f[2], v)
        if k == "imp" and b: return "(imp_1 %s)" % at(f[2], v)
        if k == "imp" and not a: return "(imp_0 %s)" % at(f[1], v)
        if k == "and" and not a: return "(and0_ %s)" % at(f[1], v)
        if k == "and" and not b: return "(and_0 %s)" % at(f[2], v)
        if k == "or" and a: return "(or1_ %s)" % at(f[1], v)
        if k == "or" and b: return "(or_1 %s)" % at(f[2], v)
        return "(%s%d%d %s %s)" % (k, a, b, at(f[1], v), at(f[2], v))
    def go(i, v):
        if i == len(names):
            assert two(G, v), "not identical"
            return "(%s (\\z. z))" % at(G, v)
        n = names[i]
        return "((\\h_%s. %s) (\\h_%s. %s))" % (n, go(i + 1, {**v, n: True}), n, go(i + 1, {**v, n: False}))
    return instance_of(parse(s), T.principal(go(0, {}))) is not None
def forms(conn, size, names="AB"):
    """all formulas with exactly `size` connectives"""
    memo = {0: list(names)}
    for n in range(1, size + 1):
        out = ["~(%s)" % x for x in memo[n - 1]] if "~" in conn else []
        for op in [o for o in ("->", "&", "|", "<->") if o[0] in conn]:
            for i in range(n):
                out += ["(%s)%s(%s)" % (x, op, y) for x in memo[i] for y in memo[n - 1 - i]]
        memo[n] = out
    return memo
def S2(T):
    """K, W, C, B, S and contraposition from S II (l1 chain formula, l2 A->(~A->B), l3 (~A->A)->A)"""
    T.prove("x2", "(A->~B)->(((A->C)->D)->(B->D))", "l1 (l1 l1 (l1 l2)) l1")
    T.prove("x3", "A->(((~A->B)->C)->(D->C))", "l1 l2 x2")
    T.prove("x4", "(((~A->A)->A)->B)->B", "l1 (l1 (x3 l3 l3)) l3")
    T.prove("K", K, "l1 x3 x4")
    T.prove("u", "~A->(A->B)", "l1 (l1 K x2) x4")
    T.prove("W", W, "l1 l1 (l1 (l1 u) l3)")
    T.prove("con", CON, "l1 x2 x4"); return chain(T)
def chain(T):
    """from K, W and the chain formula l1: exchange, prefixing and S"""
    T.prove("mpp", "A->((A->B)->B)", "l1 (l1 K l1) W")
    T.prove("C", C, "l1 l1 (l1 mpp)"); T.prove("B", B, "C l1")
    T.prove("S", S, "B (B (B W) C) (B B)"); return T
