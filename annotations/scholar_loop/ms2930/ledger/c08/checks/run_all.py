import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
from fractions import Fraction as Q
import logic as L
from logic import taut, equiv, follows as pfollows, subst, instance_of, mp, matrix_taut, parse, from_tex
from hertz import *
C = {}
def claim(k):
    def d(f): C[k] = f; return f
    return d

AX = {"I1": "A -> (B -> A)", "I2": "(A -> (A -> B)) -> (A -> B)", "I3": "(A -> (B -> C)) -> (B -> (A -> C))",
      "I4": "(B -> C) -> ((A -> B) -> (A -> C))", "II1": "A & B -> A", "II2": "A & B -> B",
      "II3": "(A -> B) -> ((A -> C) -> (A -> B & C))", "III1": "A -> A | B", "III2": "B -> A | B",
      "III3": "(B -> A) -> ((C -> A) -> (B | C -> A))", "IV1": "(A <-> B) -> (A -> B)", "IV2": "(A <-> B) -> (B -> A)",
      "IV3": "(A -> B) -> ((B -> A) -> (A <-> B))", "V1": "(A -> B) -> (~B -> ~A)", "V2": "(A -> ~A) -> ~A",
      "V2'": "A -> ~~A", "V3": "~~A -> A"}
POS = [k for k in AX if k[0] != "V"]

# ---------------------------------------------------------------- page 30
@claim("L01")
def _():
    V = [Q(0), Q(1, 2), Q(1)]; P = list(itertools.product(V, V))
    T = {"imp": {(a, b): max(b - a, Q(0)) for a, b in P}, "and": {(a, b): max(a, b) for a, b in P},
         "or": {(a, b): min(a, b) for a, b in P}, "iff": {(a, b): abs(a - b) for a, b in P}}
    closed = all(x in V for t in T.values() for x in t.values())
    bad = [k for k in POS if matrix_taut(AX[k], T, [0], V)]
    det = all(b == 0 for (a, b), x in T["imp"].items() if a == 0 and x == 0)
    return closed and bad == ["I2"] and det, f"closed {closed}; axioms not always 0: {bad}, at {matrix_taut(AX['I2'], T, [0], V)[0]['A']},1; detachment keeps 0: {det}"

def tables(n, iff):
    """All n-valued tables, 0 distinguished, in which I-III (I-IV) always take 0 and detachment keeps 0;
    yields (imp, list of 'or' tables, list of 'and'/'iff' tables that serve as the equivalence)."""
    R = range(n); P = list(itertools.product(R, R)); T3 = list(itertools.product(R, R, R))
    for t in itertools.product(R, repeat=n * n):
        i = lambda a, b: t[a * n + b]
        if any(i(0, x) == 0 for x in R[1:]): continue
        if any(i(a, i(b, a)) or i(i(a, i(a, b)), i(a, b)) for a, b in P): continue
        if any(i(i(a, i(b, c)), i(b, i(a, c))) or i(i(b, c), i(i(a, b), i(a, c))) for a, b, c in T3): continue
        ors = [dict(zip(P, o)) for o in itertools.product(*[[c for c in R if i(a, c) == 0 == i(b, c)] for a, b in P])]
        ors = [o for o in ors if not any(i(i(b, a), i(i(c, a), i(o[b, c], a))) for a, b, c in T3)]
        ands = [dict(zip(P, o)) for o in itertools.product(*[[c for c in R if i(c, a) == 0 == i(c, b)] for a, b in P])]
        ands = [o for o in ands if not any(i(i(a, b), i(i(a, c), i(a, o[b, c]))) for a, b, c in T3)]
        if not ors or not ands: continue
        if iff:
            eq = [dict(zip(P, o)) for o in itertools.product(*[[e for e in R if i(e, i(a, b)) == 0 == i(e, i(b, a)) and i(i(a, b), i(i(b, a), e)) == 0] for a, b in P])]
        else:
            eq = [{(a, b): o[i(a, b), i(b, a)] for a, b in P} for o in ands]
        yield t, ors, eq

def finite(iff):
    out = []
    for n in (2, 3):
        cnt = 0
        for t, ors, eq in tables(n, iff):
            for o in ors:
                for e in eq:
                    cnt += 1
                    for v in itertools.product(range(n), repeat=n + 1):
                        x = None
                        for a, b in itertools.combinations(v, 2):
                            y = e[a, b]; x = y if x is None else o[x, y]
                        if x: return False, f"G not always 0 in a {n}-valued table"
        out.append(f"{cnt} tables with {n} values")
    # G is not derivable: the finite algebra of the upward closed sets of root + one end point per pair
    for n in (1, 2, 3):
        pairs = list(itertools.combinations(range(n + 1), 2)); k = len(pairs); full = (1 << (k + 1)) - 1; root = 1 << k
        ups = [x for x in range(1 << k)] + [full]
        def imp(a, b):
            x = ((~a | b) & (root - 1)); return full if x == root - 1 and (not a & root or b & root) else x
        A, D = {}, {}
        for a in ups:
            for b in ups: A[a, b] = imp(a, b)
        F3 = itertools.product(ups, repeat=3) if n < 3 else itertools.product(ups[::7] + [full], ups, ups[::5] + [full])
        for a, b, c in F3:
            i = lambda x, y: A[x, y]
            f = [i(a, i(b, a)), i(i(a, i(a, b)), i(a, b)), i(i(a, i(b, c)), i(b, i(a, c))), i(i(b, c), i(i(a, b), i(a, c))),
                 i(a & b, a), i(i(a, b), i(i(a, c), i(a, b & c))), i(a, a | b), i(i(b, a), i(i(c, a), i(b | c, a))),
                 i(i(a, b) & i(b, a), i(a, b)), i(i(a, b), i(i(b, a), i(a, b) & i(b, a)))]
            if any(x != full for x in f): return False, "an axiom fails in the order"
        vs = [sum(1 << j for j, p in enumerate(pairs) if p[0] == m) for m in range(n + 1)]
        g = 0
        for a, b in pairs: g |= A[vs[a], vs[b]] & A[vs[b], vs[a]]
        if g == full: return False, "G holds in the order"
    return True, "G always distinguished in all " + " and ".join(out) + "; G for 1, 2, 3 values fails in an order in which the axioms hold"
@claim("L02")
def _(): return finite(True)
@claim("L03")
def _(): return finite(False)

def cnf(vals, names):
    """the full conjunctive normal form of a truth function, as a list of clauses {name: sign}"""
    return [{n: not x for n, x in zip(names, row)} for row, y in vals.items() if not y]
def lit(n, s): return n if s else "~" + n
def ctext(c): return " | ".join(lit(n, s) for n, s in c.items())
def functions():
    for k in (1, 2, 3):
        names = "ABC"[:k]; rows = list(itertools.product((True, False), repeat=k))
        for ys in itertools.product((True, False), repeat=len(rows)):
            yield names, dict(zip(rows, ys))
def dnf(vals, names):
    t = [" & ".join(lit(n, x) for n, x in zip(names, r)) for r, y in vals.items() if y]
    return " | ".join(f"({x})" for x in t) or f"{names[0]} & ~{names[0]}"
def each(test):
    n = 0
    for names, f in functions():
        cl = cnf(f, names)
        if not cl: continue            # identical: F derivable, not the case of the theorem
        N = " & ".join(f"({ctext(c)})" for c in cl); n += 1
        if not test(dnf(f, names), N, cl): return False, f"fails for {dnf(f, names)}"
    return True, f"all {n} non-identical truth functions of 1 to 3 letters"

@claim("L04")
def _(): return each(lambda F, N, cl: taut(f"({F}) <-> ({N})"))
@claim("L05")
def _():
    bad = [k for k, f in AX.items() if not taut(f)]
    return None, f"axioms I-V that are not identical: {bad}; that every identical formula is derivable (completeness) is a statement about infinitely many formulas"
@claim("L06")
def _(): return each(lambda F, N, cl: taut(f"({F}) -> ({N})"))
@claim("L07")
def _():
    F, N1, N2 = "f", "n", "m"
    s = [("f", None), ("f <-> n & m", None), ("(f <-> n & m) -> (f -> n & m)", "IV1"), ("f -> n & m", (1, 2)), ("n & m", (0, 3)),
         ("n & m -> n", "II1"), ("n & m -> m", "II2"), ("n", (4, 5)), ("m", (4, 6))]
    return derivation(s), "9 lines: F, F~N given; N by IV 1 and detachment, its members by II 1, II 2"
def derivation(s):
    for f, why in s:
        if why is None: continue
        if isinstance(why, str):
            if not instance_of(f, AX[why]): return False
        elif not mp(s[why[0]][0], s[why[1]][0], f): return False
    return True
def members(f): return members(f[1]) + members(f[2]) if f[0] == "and" else [f]
def clause(f):
    if f[0] == "or":
        a, b = clause(f[1]), clause(f[2]); return None if a is None or b is None else a + b
    if f[0] == "var": return [(f[1], True)]
    if f[0] == "not" and f[1][0] == "var": return [(f[1][1], False)]
def good(f):
    c = clause(f); return c is not None and not any((n, not s) in c for n, s in c)
@claim("L08")
def _():
    for F in ("A & (B | ~C)", "A -> B", "~(A & B)", "A <-> B"):
        if not any(good(m) for m in members(parse(F))): return False, f"F = {F} is not identical, but has no conjunct that is a disjunction of letters and negated letters"
    return True, "4 examples"
@claim("L09")
def _():
    r = each(lambda F, N, cl: all(good(m) and pfollows([F], m) for m in members(parse(N))))
    # not only the full normal form: every conjunction of up to 3 clauses over A, B with repeated and opposite members
    lits = [("A", 1), ("A", 0), ("B", 1), ("B", 0)]
    cls = [c for k in (1, 2, 3) for c in itertools.combinations(lits, k)]; n = 0
    for k in (1, 2, 3):
        for t in itertools.combinations(cls, k):
            N = " & ".join("(" + " | ".join(lit(*x) for x in c) + ")" for c in t); n += 1
            if not taut(N) and not any(good(m) for m in members(parse(N))): return False, N
    return r[0], r[1] + f"; and {n} other normal forms in two letters"
EX = from_tex(token("030", "r15.1"))
@claim("L10")
def _(): return good(parse(EX)) and not taut(EX), f"{EX}: members {clause(parse(EX))}, not identical"
@claim("L11")
def _():
    m = {token("030", "r16.8").strip("$,"): from_tex(token("030", "r16.6")), "C": from_tex(token("030", "r16.9")), "E": "A"}
    return subst(EX, m) == parse(from_tex(token("030", "r17.2"))), f"{m} put into r15.1 gives {L.show(subst(EX, m))}"
@claim("L12")
def _():
    nn = "~~A"; D1 = f"A | {nn}"; D2 = f"{D1} | A"; D3 = f"{D2} | A"
    s = [(D3, None), ("A -> (A -> A)", "I1"), ("(A -> (A -> A)) -> (A -> A)", "I2"), ("A -> A", (1, 2)), ("~~A -> A", "V3")]
    k = 3
    for B, X, x in (("A", nn, 4), (D1, "A", 3), (D2, "A", 3)):
        n = len(s)
        s += [(f"({B} -> A) -> (({X} -> A) -> (({B}) | {X} -> A))", "III3"),
              (f"({X} -> A) -> (({B}) | {X} -> A)", (k, n)), (f"({B}) | {X} -> A", (x, n + 1))]
        k = n + 2
    s.append(("A", (0, k)))
    return parse(D3) == parse(from_tex(token("030", "r17.2"))) and derivation(s), f"derivation of A from r17.2 in {len(s)} lines by I 1, I 2, V 3, III 3 and detachment"
@claim("L13")
def _():
    return all(instance_of(f, "A") for f in list(AX.values()) + ["B & ~B"]), "17 axioms and B & ~B are substitution instances of A; so is any formula"
@claim("L14")
def _():
    def t(F, N, cl):
        c = cl[0]; m = {n: ("A" if s else "~A") for n, s in c.items()}
        return equiv(subst(ctext(c), m), "A")
    return each(t)

# ---------------------------------------------------------------- page 31
@claim("L15")
def _():
    p, q, c = one("031", "r05.4"), one("031", "r06.1"), one("031", "r07.1")
    return syll([p], q)[0] == c and follows([p, q], c) and p[1] in q[0], f"{show(p)}, {show(q)} give {show(syll([p], q)[0])}"
def systems(test):
    n = 0
    for k in (1, 2, 3, 4):
        for R in closed_systems(k):
            n += 1
            if not test(R): return False, "counterexample " + ", ".join("abcd"[a] + "->" + "abcd"[b] for a, b in sorted(R)) + f"; independent axiom systems: {len(independent_bases(R)) if len(R) < 10 else '?'}"
    return True, f"all {n} closed systems on 1 to 4 elements"
@claim("L16")
def _():
    # first formalisation: "axiom system" = any generating subset.  Then a->b, b->c, a->c has two (with and without a->c) and no cycle.
    R = frozenset({(0, 1), (1, 2), (0, 2)})
    first = chain(R - {(0, 2)}) == R and not has_cycle(R)
    ok, t = systems(lambda R: unique(R) or has_cycle(R))
    return ok, t + f"; first version without independence refuted by a->b, b->c, a->c: {first}"
@claim("L17")
def _(): return systems(lambda R: not has_cycle(R) or not unique(R))
@claim("L18")
def _():
    def crit(R):
        for a in range(4):
            cl = {b for b in range(4) if (a, b) in R and (b, a) in R} | {a}
            if len(cl) >= 3 or len(cl) == 2 and any((x in cl) != (y in cl) for x, y in R): return True
        return False
    same = all(unique(R) == (len(independent_bases(R)) == 1) for k in (1, 2, 3) for R in closed_systems(k))
    ok, t = systems(lambda R: (not unique(R)) == crit(R))
    return ok and same, t + f"; 'unique' agrees with listing all independent axiom systems up to 3 elements: {same}"
@claim("L19")
def _():
    s = read("031", "r19.4"); return len(s) == 2 and all(map(trivial, s)), ", ".join(map(show, s)) + " trivial"
def added(p, c): return c[1] == p[1] and p[0] < c[0] and len(c[0] - p[0]) == 1
P31 = lambda: (one("031", "r21.2"), one("031", "r22.1"))
@claim("L20")
def _():
    p, c = P31(); return added(p, c) and follows([p], c), f"{show(c)} is {show(p)} with {''.join(c[0] - p[0])} added"
@claim("L21")
def _():
    p, c = P31(); r = S("abd>c")
    return not follows([], c), f"{show(c)} trivial: {trivial(c)}; with abd->c added {added(p, r)}, trivial {trivial(r)}"
M31 = lambda: [one("031", x) for x in ("r24.1", "r25.1", "r26.1")]
@claim("L22")
def _():
    m, M, c = M31(), one("031", "r27.1"), one("031", "r29.1"); r = syll(m, M)[0]
    return r == c and follows(m + [M], c), "computed " + show(r) + ", page " + show(c)
# ---------------------------------------------------------------- page 32
@claim("L23")
def _(): a = syll(M31(), one("031", "r27.1"))[1]; return a == {"u"}, f"accessory elements of 31 r24-r29: {sorted(a)}"
@claim("L24")
def _():
    m, M = M31(), one("031", "r27.1"); al = "".join("".join(sorted(x[0])) for x in m) + "u"
    d = {x for x in al if al.count(x) > 1}; t = token("031", "r29.1").split("\\seq")[0]
    return d == {"b"} and t.count("b") == 1, f"written one after another {al}: twice {sorted(d)}; in r29 b stands {t.count('b')} time"
@claim("L25")
def _():
    p, q, c = one("031", "r05.4"), one("031", "r06.1"), one("031", "r07.1"); r, a = syll([p], q)
    return r == c and not a, "the figure with one minor, a major with one element: the Kettenschluss, no accessory element"
N32 = lambda: (one("032", "r07.1"), one("032", "r08.1"), one("032", "r10.1"))
@claim("L26")
def _(): p, q, c = N32(); r, a = syll([p], q); return r == c, f"computed {show(r)}, accessory {sorted(a)}, page {show(c)}"
F32 = lambda: ([N32()[2], one("032", "r11.1"), one("032", "r12.1")], one("032", "r13.1"), one("032", "r15.1"))
@claim("L27")
def _():
    m, M, c = F32(); r, a = syll(m, M); lone = syll(m[1:], M)[0]
    return r == c and follows(m + [M], c), f"computed {show(r)}, page {show(c)}; without r10 it would be {show(lone)}"
@claim("L28")
def _():
    n, o = one("032", "r15.1"), one("031", "r29.1")
    return n[0] < o[0] and follows([n], o) and not follows([o], n), f"{show(n)} has less than {show(o)}; the old follows from the new, not conversely"
@claim("L29")
def _():
    n, o = one("032", "r15.1"), one("031", "r29.1"); return "r" not in n[0] and "r" in o[0], "r on the left: before yes, now no"
@claim("L30")
def _():
    x = token("032", "r22.2"); ok = "a\\,b \\seq c \\\\ a\\,b\\,d \\seq c" in x
    return ok and added(S("ab>c"), S("abd>c")) and not trivial(S("abd>c")), "ab->c / abd->c: d added, conclusion not trivial"
E32 = lambda: ([one("032", "r23.1"), one("032", "r24.1")], one("032", "r25.1"), one("032", "r27.1"))
@claim("L31")
def _():
    m, M, c = E32(); r, a = syll(m, M)
    return all(map(trivial, m)) and r == c == S("abd>c") and not a, f"minors trivial; computed {show(r)}, page {show(c)}; accessory {sorted(a)}"
U = "abcde"
subs = lambda s, k=1: [frozenset(x) for j in range(k, len(s) + 1) for x in itertools.combinations(s, j)]
@claim("L32")
def _():
    n = 0
    for A in subs(U):
        for B in subs(U):
            if A < B:
                for c in U:
                    n += 1; r, a = syll([(B, x) for x in A], (A, c))
                    if r != (B, c) or a: return False, "fails"
    return True, f"all {n} immediate inferences on 5 elements replaced by a syllogism with trivial minors, no accessory element"
FA = lambda first: ([one("033", x) for x in ("r03.1",)] + first, one("033", "r04.1"), one("033", "r06.1"))
FB = lambda: ([one("033", x) for x in ("r07.1", "r08.1", "r09.1", "r10.1")], one("033", "r11.1"), one("033", "r13.1"))
@claim("L33")
def _():
    m, M, c = FA([S("ab>u")]); a = syll(m, M)[1]; b = syll(FB()[0], FB()[1])[1]
    return len(b) > len(a), f"accessory elements in the first figure {sorted(a)}, in the second {sorted(b)}"
# ---------------------------------------------------------------- page 33
@claim("L34")
def _():
    m, M, c = FA([]); r = syll(m, M)[0]
    return r == c, f"with the rows as typed {show(r)}, page {show(c)}"
@claim("L35")
def _():
    m, M, c = FA([S("ab>u")]); r, a = syll(m, M)
    alt = [show((A, x)) for A in subs("ab") + subs("cdpq", 1) for x in "abcdpqu" if x in M[0] and syll(m[:1] + [(A, x)], M)[0] == c]
    return r == c, f"with ab->u {show(r)} = page; first minors over the letters of the figure that fit: {alt}"
@claim("L36")
def _():
    m, M, c = FB(); r, a = syll(m, M)
    return r == c == FA([])[2] and M == FA([])[1] and not a, f"computed {show(r)}, page {show(c)}, accessory {sorted(a)}; same major and conclusion as the first figure"
@claim("L37")
def _(): s = FB()[0][2:]; return all(map(trivial, s)), ", ".join(map(show, s)) + " trivial"
@claim("L38")
def _():
    n = 0; E4 = "abcd"
    for B in subs(E4, 2):
        for sup in subs(sorted(B)):
            C_ = B - sup
            if not C_: continue
            for ants in itertools.product(subs(E4), repeat=len(sup)):
                n += 1; m = list(zip(ants, sorted(sup))); r = syll(m, (B, "w"))[0]
                q, a = syll(m + [(C_, x) for x in C_], (B, "w"))
                if q != r or a: return False, "fails"
    return True, f"all {n} syllogisms with accessory elements over 4 elements: trivial minors C->c remove them, same conclusion"
G1 = lambda: ([one("033", "r15.1"), one("033", "r16.1")], one("033", "r17.1"), one("033", "r19.1"))
G2 = lambda: ([one("033", "r21.6"), one("033", "r22.1")], one("033", "r23.1"), one("033", "r25.1"))
@claim("L39")
def _(): a, b = trivial(G1()[1]), trivial(G2()[1]); return b > a, f"trivial major in the first figure {a}, in the second {b}"
@claim("L40")
def _(): m, M, c = G1(); r = syll(m, M)[0]; return r == c and trivial(M), f"computed {show(r)}, page {show(c)}; major {show(M)} trivial"
@claim("L41")
def _():
    m, M, c = G2(); r, a = syll(m, M); t = one("033", "r20.1")
    return r == c == t == G1()[2] and all(map(trivial, m)) and not trivial(M) and not a, f"computed {show(r)}, r20 {show(t)}, r25 {show(c)}; minors trivial, major {show(M)} not"
@claim("L42")
def _():
    s, d = one("033", "r27.2"), one("033", "r27.9")
    return s == G2()[1] and d == G2()[2], f"r27.2 {show(s)} = new major {s == G2()[1]}; r27.9 {show(d)} = the sentence to be derived ({show(G2()[2])}): {d == G2()[2]}; with abc->r: {S('abc>r') == G2()[2]}"
@claim("L43")
def _():
    n = 0
    for A in subs(U):
        for B in subs(U):
            if A < B:
                for r in A:
                    n += 1
                    if not trivial((B, r)): return False, "fails"
    return trivial(S("ab>a")) and trivial(S("abc>a")), f"r = a or b: ab->r and abc->r both trivial; in general all {n} cases A->r trivial, A < B on 5 elements"
@claim("L44")
def _():
    n = 0; E4 = "abcd"
    for B in subs(E4):
        for sup in subs(sorted(B)):
            acc = B - sup
            for ants in itertools.product(subs(E4), repeat=len(sup)):
                m = list(zip(ants, sorted(sup)))
                for c in B:
                    n += 1; r = syll(m, (B, c))[0]
                    if c in acc: ok = trivial(r)
                    else:
                        A = dict((y, x) for x, y in m)[c]; q, a = syll([(r[0], x) for x in A], (A, c)); ok = q == r and not a
                    if not ok: return False, "fails"
    return True, f"all {n} syllogisms with trivial major over 4 elements: conclusion trivial, or got from the minor A->c with trivial minors"
@claim("L45")
def _():
    E3 = "abc"; sent = [(A, c) for A in subs(E3) for c in E3]; non = [s for s in sent if not trivial(s)]; tri = [s for s in sent if trivial(s)]; n = 0
    for bits in range(1 << len(non)):
        Ax = [s for i, s in enumerate(non) if bits >> i & 1]; D = set(Ax); go = True
        while go:
            new = set()
            for B, c in D:
                for ants in itertools.product(*[[A for A, x in list(D) + tri if x == b] for b in B]):
                    r = (frozenset().union(*ants), c)
                    if not trivial(r): new.add(r)
            go = not new <= D; D |= new
        if D != {s for s in non if follows(Ax, s)}: return False, "fails for " + ", ".join(map(show, Ax))
        n += 1
    return True, f"all {n} systems on 3 elements: syllogisms without accessory elements and with non-trivial major (trivial minors allowed) give every non-trivial consequence"
@claim("L46")
def _():
    n = 0
    for m, M, c in [(M31(), one("031", "r27.1"), one("031", "r29.1")), F32(), E32(), FB(), G1(), G2()]:
        K = c[0]; big = [(K, b) for b in M[0]]
        if syll(big, M) != (c, frozenset()): return False, show(c)
        if not all(trivial(s) or any(x[0] <= K and x[1] == s[1] for x in m) for s in big): return False, "minor not obtainable " + show(c)
        n += 1
    return True, f"{n} figures of pages 31-33: with every minor enlarged to the antecedent K of the conclusion the same conclusion, K->B, B->c with B the major's antecedent"

if __name__ == "__main__":
    for k in sorted(C):
        try: ok, t = C[k]()
        except Exception as e: ok, t = False, f"error {type(e).__name__}: {e}"
        print(f"{k}\t{'not checkable' if ok is None else 'PASS' if ok else 'FAIL'}\t{t}")
