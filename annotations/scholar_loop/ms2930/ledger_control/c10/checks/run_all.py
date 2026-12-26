"""Prints one line a claim: number, PASS or FAIL, what was computed.  X-lines are side calculations, not claims."""
import os, sys, itertools
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hilbert import *

# ---- systems of sentences: (set of left members, right member); derivable = right member in the closure
def close(S, ax):
    S = set(S); ch = True
    while ch:
        ch = False
        for l, r in ax:
            if r not in S and l <= S: S.add(r); ch = True
    return S
def der(s, ax): return s[1] in close(s[0], ax)
def s(l, r): return (frozenset(l), r)
def true_in(M, x): return not (x[0] <= M) or x[1] in M
N = 12                                                        # indices 0..N
def start(n=N): return [s({0}, k) for k in range(1, n+1)]     # a_0 -> a_k
def down(n=N): return [s({k+1}, k) for k in range(1, n)]      # a_{k+1} -> a_k
def full(n=N): return [s({k+m}, k) for k in range(1, n+1) for m in range(1, n+1-k)]
def initial(n=N): return [s(range(k), k) for k in range(1, n+1)]   # a_0 ... a_{k-1} -> a_k

def dy(n): return [F(p, 2**n) for p in range(2**n+1)]
def order(n): return [s({x}, y) for x in dy(n) for y in dy(n) if x < y]
PAGE40 = {1: [((0,), 1)], 2: [((0, 1), "1/2"), (("1/2",), 1)],
  4: [((0, "1/2"), "1/4"), (("1/4",), "1/2"), (("1/2", 1), "3/4"), (("3/4",), 1)],
  8: [((0, "1/4"), "1/8"), (("1/8",), "1/4"), (("1/4", "1/2"), "3/8"), (("3/8",), "1/2"),
      (("1/2", "3/4"), "5/8"), (("5/8",), "3/4"), (("3/4", 1), "7/8"), (("7/8",), 1)]}
PAGE40 = {q: [s(map(F, l), F(r)) for l, r in v] for q, v in PAGE40.items()}
def bisect(n):
    out = {1: [s({F(0)}, F(1))]}
    for m in range(1, n+1):
        g = dy(m-1); out[2**m] = [x for l, r in zip(g, g[1:]) for x in (s({l, r}, (l+r)/2), s({(l+r)/2}, r))]
    return out

# ---- the table of page 41
V = "wfabc"; T3 = "abc"
def rows_imp(x, y):
    o = set()
    if x == y: o.add("w")
    if x == "f": o.add("w")
    if x != y and x != "f": o.add(y)
    if y == "w": o.add("w")
    if x == "w": o.add(y)
    return o
def rows_and(x, y, sym=True):
    o = set()
    if x == "w": o.add(y)
    if x == y: o.add(x)
    if x == "f": o.add("f")
    if x in T3 and y in T3 and x != y: o.add("f")
    return o | rows_and(y, x, False) if sym else o
def rows_or(x, y, sym=True):
    o = set()
    if y == "f": o.add(x)
    if x == y: o.add(x)
    if x == "w": o.add("w")
    if x in T3 and y in T3 and x != y: o.add("w")
    return o | rows_or(y, x, False) if sym else o
PAIRS = list(itertools.product(V, V))
def table(f): return {p: min(f(*p)) for p in PAIRS}
TB = {"imp": table(rows_imp), "and": table(rows_and), "or": table(rows_or),
      "not": dict(w="f", f="w", a="b", b="c", c="a")}         # negation: first row of page 42
def tab(x): return matrix_taut(x, TB, "w", V) is None
def det(): return all(y == "w" for x, y in PAIRS if x == "w" and TB["imp"][x, y] == "w")
def schema_conj(): return all(TB["imp"][x, TB["and"][y, z]] == "w" for x in V for y in V for z in V
                              if TB["imp"][x, y] == TB["imp"][x, z] == "w")
def schema_disj(): return all(TB["imp"][TB["or"][y, z], x] == "w" for x in V for y in V for z in V
                              if TB["imp"][y, x] == TB["imp"][z, x] == "w")
REST = ["I1", "I2", "I3", "I4", "II1", "II2", "III1", "III2", "III3"]
def table_ok(): return all(tab(AX[k]) for k in REST) and schema_conj() and schema_disj() and det()

def one_sign(text, good, letters, ops=("->", "&", "|")):
    """all formulas that differ from text in one letter or one connective and are good"""
    t = TOKS(text); out = []
    for i, x in enumerate(t):
        for y in (letters if x in letters else ops if x in ops else ()):
            if y != x:
                u = " ".join(t[:i] + [y] + t[i+1:])
                if good(u): out.append(u)
    return out
def TOKS(t):
    import re
    return re.findall(r"->|[A-Za-z]+|[()&|~]", t)
def r2(x, ok, bad=None): return ("PASS" if x else "FAIL", ok if x or bad is None else bad)

C = {}
def claim(k):
    def d(f): C[k] = f; return f
    return d

@claim("L01")
def _():
    A = start(9) + down(9); E = start(9) + full(9)
    ok = all(der(x, A) for x in E)
    for m in range(1, 10):
        for S in itertools.combinations(range(10), m):
            S = set(S); one = S | {r for l, r in E if l <= S}
            ok &= close(S, A) == one
    return r2(ok, "indices 0..9, all 1023 left sides: derivable = trivial or a sentence of 1) with members added")
@claim("L02")
def _():
    arcs = {(0, 1), (0, 2), (0, 3), (0, 4), (4, 3), (3, 2), (2, 1)}
    return r2(arcs == {(min(l), r) for l, r in start(4) + down(4)}, "7 arrows seen in the drawing = the sentences of r02 for indices up to 4")
@claim("L03")
def _():
    ok = all(der(s({0}, k), [s({0}, k+l), s({k+l}, k)]) for k in range(1, 9) for l in range(1, 9))
    return r2(ok, "k, l = 1..8: a_0 -> a_k follows from the two sentences")
@claim("L04")
def _():
    L = full(); bad = [x for x in L if der(x, [y for y in L if y != x])]
    one = down(); good = not [x for x in one if der(x, [y for y in one if y != x])]
    return r2(not bad, "", f"with k+l: {len(bad)} of {len(L)} sentences depend on the others (first a_3 -> a_1); with k+1: "
              + ("none does, and they give all the rest" if good and all(der(x, one) for x in L) else "also bad"))
@claim("L05")
def _(): return r2(close({0}, down() + full()) == {0}, "closure of a_0 under the remaining sentences is a_0 alone")
@claim("L06")
def _():
    A = initial() + down(); B = start() + down()
    return r2(all(der(x, B) for x in A) and all(der(x, A) for x in B), "indices 0..12: each system derives the other")
@claim("L07")
def _():
    A = initial() + down()
    ok = all(not der(x, [y for y in A if y != x]) for x in A)
    ok &= all(true_in({k+1}, y) == (y != s({k+1}, k)) for k in range(1, N) for y in A)
    return r2(ok, "indices 0..12: no sentence follows from the others; {k+1} is a model for each a_{k+1} -> a_k")
@claim("L08")
def _():
    E = start(); new = [x for x in initial() if x not in E]
    return r2(new and all(any(l < x[0] and r == x[1] for l, r in E) for x in new),
              f"{len(new)} sentences (k = 2..12) are a_0 -> a_k with members added on the left; none for k = 1")
@claim("L09")
def _():
    names = {f"a{i}" for i in range(9)}
    def belongs(tok): return tok in names                     # what can belong to a set of numbers: a name of one
    return r2(belongs("-> a5"), "", "an arrow without left member is a sentence, not a member; without the arrow (a_k) the clause is "
              + ("the truth condition of the sentence" if belongs("a5") and all(true_in(set(M), s(range(3), 3)) == (not set(range(3)) <= set(M) or 3 in M)
                 for m in range(5) for M in itertools.combinations(range(4), m)) else "also bad"))
A5 = s(range(5), 5); M5 = set(range(5))
@claim("L10")
def _():
    A = initial() + down()
    return r2(not der(A5, [y for y in A if y != A5]), "closure of 0..4 under the others is 0..4")
@claim("L11")
def _():
    return r2(true_in(M5, A5), "", "the sentence with a_5 is false in {0..4} (r12 says so too); a_0 ... a_{k-1} -> a_k is "
              + ("true there for k = 1, 2, 3, 4" if all(true_in(M5, s(range(k), k)) for k in range(1, 5)) else "false too"))
@claim("L12")
def _():
    return r2(all(k in M5 for k in range(1, 5)) and 5 not in M5, "a_k belongs to {0..4} for k = 1..4")
@claim("L13")
def _():
    ok = all(true_in(M5, s(range(k), k)) and 5 in range(k) for k in range(6, 41)) and not true_in(M5, A5)
    return r2(ok, "k = 6..40: true because 5 is among the left members; k = 5 false")
@claim("L14")
def _(): return r2(all(true_in(M5, x) for x in down(40)), "a_{k+1} -> a_k true in {0..4} for k = 1..39")
@claim("L15")
def _(): return r2(not true_in(M5, A5), "false in {0..4}")
@claim("L16")
def _():
    ok = all([true_in(set(range(k)), x) for x in initial(20) + down(20)].count(False) == 1 and not true_in(set(range(k)), s(range(k), k)) for k in range(1, 21))
    return r2(ok, "k = 1..20: {0..k-1} makes exactly the k-th sentence false")
@claim("L17")
def _(): return r2(F(3, 4) < F(7, 8) and s({F(3, 4)}, F(7, 8)) in order(3), "3/4 < 7/8, both of the form p/2^n with p <= q")
@claim("L18")
def _():
    big = order(5); ok = True
    for x in order(3):
        fine = [y for y in big if max([z.denominator for z in y[0]] + [y[1].denominator]) > 8]
        ok &= der(x, fine)
    return r2(ok, "all 36 sentences up to denominator 8 follow from sentences with denominator 16 or 32 occurring")
@claim("L19")
def _(): return r2(all(max(z.denominator for z in x[0] | {x[1]}) == q for q, v in PAGE40.items() for x in v), "largest denominator in the rows: 1; 2; 4; 8; 8")
@claim("L20")
def _(): return r2({q: set(v) for q, v in PAGE40.items()} == {q: set(v) for q, v in bisect(3).items()}, "the 15 sentences = bisection of [0,1] three times: l, r -> m and m -> r")
@claim("L21")
def _():
    ok = True
    for n in range(4):
        A = [x for q, v in bisect(3).items() if q <= 2**n for x in v]
        ok &= all(der(x, A) for x in order(n)) and all(der(x, order(3)) for x in A)
    A = [x for v in PAGE40.values() for x in v]
    return r2(ok and all(der(x, A) for x in order(3)), "up to denominator 8: derives exactly the sentences of page 39")
@claim("L22")
def _():
    A = [x for v in bisect(5).values() for x in v]; ok = True
    for x in A:
        ok &= not der(x, [y for y in A if y != x])
        M = set(x[0]) if len(x[0]) == 1 else {min(x[0])} | {z for z in dy(5) if z >= max(x[0])}
        ok &= [y for y in A if not true_in(M, y)] == [x]
    return r2(ok, "63 sentences up to denominator 32: none follows from the others; models {l} and {l} u [r,1]")
@claim("L23")
def _(): return r2(1 + 4 + 8 + 2 == sum(2**n for n in range(4)), "arcs seen: 1 + 4 above, 8 + 2 below = 15 = intervals of length 1, 1/2, 1/4, 1/8")
@claim("L24")
def _(): return r2(follows(["A -> B", "A -> C"], "A -> B & C"), "two-valued: conclusion follows")
@claim("L25")
def _(): return r2(follows(["B -> A", "C -> A"], "B | C -> A"), "two-valued: conclusion follows")
R24 = "(B -> A) -> ((B -> A) -> (B | C -> A))"
@claim("L26")
def _():
    c = [show(parse(x)) for x in one_sign(R24, taut, "ABC")]
    want = show(AX["III3"])
    return r2(taut(R24), "", f"false for {counter(R24)}; {len(c)} one-sign repairs, III 3) among them: {want in c}")
@claim("L27")
def _():
    u = check(disj_target(), {"I1", "I2", "I3", "I4", "disj"}, "B | C -> ((B -> A) -> ((C -> A) -> A))")
    return r2(taut("B | C -> ((B -> A) -> ((C | C -> A) -> A))"), f"tautology as transcribed (C v C) and with single C; the single-C form derived from I and the schema, {u['mp']} detachments")
@claim("L28")
def _():
    f, g, d = map(hyp, ("B -> A", "C -> A", "B | C")); X = hyp("B | C -> ((B -> A) -> ((C -> A) -> A))")
    u = check(lam(X, lams([f, g, d], app(X, d, f, g))), {"I1", "I2", "I3", "I4"}, "(B | C -> ((B -> A) -> ((C -> A) -> A))) -> ((B -> A) -> ((C -> A) -> (B | C -> A)))")
    return r2(True, f"r25 -> r24 proved from I alone, {u['mp']} detachments")
@claim("L29")
def _():
    u = check(III3_from_schema(), {"I1", "I2", "I3", "I4", "disj"}, "(B -> A) -> ((C -> A) -> (B | C -> A))")
    return r2(True, f"III 3) derived from I and the schema, {u['mp']} detachments, schema used {u['disj']} time")
@claim("L30")
def _(): return r2(follows(["A -> (A1 -> B)", "A -> (A1 -> C)"], "A -> (A1 -> B & C)"), "two-valued: conclusion follows")
@claim("L31")
def _():
    a, b = hyp("A"), hyp("B"); I = {"I1", "I2", "I3", "I4"}
    check(ax("I1", A="A", B="B"), I, "A -> (B -> A)"); check(lams([a, b], b), I, "A -> (B -> B)")
    ok = instance_of("(A -> (B -> A)) & (A -> (B -> B))", "(A -> (D -> B)) & (A -> (D -> C))")
    return r2(ok is not None, "both derived from I; they are the two premisses with A' = B, B = A, C = B")
R7 = "A | (B -> A & B)"
@claim("L32")
def _():
    got = parse("A -> (B -> A & B)")
    check(pair_formula(), {"I1", "I2", "I3", "I4", "conj2"}, "A -> (B -> A & B)")
    c = [show(parse(x)) for x in one_sign(R7, taut, "AB")]
    return r2(parse(R7) == got, "", f"false for {counter(R7)}; the schema gives {show(got)}; that is among the one-sign repairs: {show(got) in c}")
@claim("L33")
def _():
    u = check(II3_from_pair(pair_formula("B", "C")), {"I1", "I2", "I3", "I4", "conj2"}, "(A -> B) -> ((A -> C) -> (A -> B & C))")
    return r2(True, f"II 3) derived from I and r07 (with the arrow), {u['mp']} detachments")
@claim("L34")
def _():
    v = matrix_taut(AX["II3"], TB, "w", V)
    return r2(table_ok() and v is not None, f"table gives w for I, II 1-2, III 1-3, preserves both schemata and detachment; II 3) not w: {v}")
D1 = "p & (q | r) -> (p & q) | (p & r)"; D2T = "(p | q) & (p | r) -> p & (q & r)"; D2 = "(p | q) & (p | r) -> p | (q & r)"
@claim("L35")
def _():
    u = check(dist1(), REST + ["II3"], D1); v = matrix_taut(D1, TB, "w", V)
    return r2(taut(D1) and table_ok() and v is not None, f"derivable from I-III with II 3) ({u['mp']} detachments); with the schema instead not: value {v}")
@claim("L36")
def _():
    def dual(f): return f if f[0] == "var" else ({"and": "or", "or": "and"}[f[0]], dual(f[1]), dual(f[2]))
    d = parse(D1); dd = ("imp", dual(d[2]), dual(d[1])); u = check(dist2(), REST + ["II3"], D2)
    c = [show(parse(x)) for x in one_sign(D2T, taut, "pqr")]
    return r2(parse(D2T) == dd and taut(D2T), "", f"false for {counter(D2T)}; the dual of r12 is {show(dd)}: one-sign repair {show(dd) in c}, derivable with II 3) ({u['mp']} detachments), in the table {matrix_taut(D2, TB, 'w', V)}")
@claim("L37")
def _(): return r2(all(len(rows_imp(x, y)) == 1 for x, y in PAIRS), "25 entries, each fixed once and without conflict")
@claim("L38")
def _(): return r2(all(TB["imp"][x, "w"] == "w" and TB["imp"]["w", x] == x for x in V), "both hold for all five values")
@claim("L39")
def _(): return r2(all(len(rows_and(*p)) == len(rows_or(*p)) == 1 for p in PAIRS), "with commutativity 25 + 25 entries, each fixed, no conflict; without it "
      + str(sum(not rows_and(*p, False) for p in PAIRS)) + " and " + str(sum(not rows_or(*p, False) for p in PAIRS)) + " entries stay empty")
@claim("L41")
def _(): return "not checkable", "a question about all infinite systems"

@claim("L40")
def _():
    I, n = TB["imp"], TB["not"]
    ok = all(I[x, "w"] == I["f", x] == I["w", TB["or"][x, n[x]]] == I[TB["and"][x, n[x]], "f"] == "w" for x in V)
    return r2(ok and table_ok() and not tab(AX["II3"]), "with the negation of page 42 the four formulas have the value w, II 3) still not")

def X1():
    u = check(II3_with_IV(), REST[:6] + ["IV1", "IV2", "IV3", "conj"], "(A -> B) -> ((A -> C) -> (A -> B & C))")
    return "PASS", f"with group IV added the schema of page 40 does give II 3) ({u['mp']} detachments): the claims L34, L35 need IV left out"
def X2():
    I = TB["imp"]
    n = [z for z in V if I[z, "b"] == I[z, "a"] == "w" and I["b", I["a", z]] == "w"]
    return ("PASS" if not n else "FAIL"), "no value for (a equivalent b) makes IV hold in the table; V 1) gives " + str(matrix_taut("(A -> B) -> (~B -> ~A)", TB, "w", V))
X = {"X1": X1, "X2": X2}

def results():
    out = {}
    for k, f in list(C.items()) + list(X.items()):
        try: out[k] = f()
        except Exception as e: out[k] = ("ERROR", repr(e)[:150])
    return out
if __name__ == "__main__":
    for k, (a, b) in results().items(): print(k, a, b, sep="\t")
