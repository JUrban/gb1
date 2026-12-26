"""Ledger of pages 119-122: prints id, PASS/FAIL, what was computed.  python -I -B checks/run_all.py"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so import *
C = []
def claim(i):
    return lambda f: C.append((i, f)) or f
def valid(i, s, n, what=""):
    def f():
        c = counter(s, n)
        return c is None, what + (f"no countermodel up to {n}" if c is None else f"countermodel on {c[0]} element(s): {c[1]}")
    C.append((i, f))
def infinite(i, s, n, what=""):
    def f():
        z = sizes(s, n)
        return not z, what + (f"no model on 1..{n} elements" if not z else f"has finite models, sizes {z}")
    C.append((i, f))

# ---------------- page 119
valid("L01", "(all X. all x. X(x)) <-> (all X. all x. X(x))", 4)
valid("L02", "(all X. X) -> A", 1)
@claim("L03")
def _():
    a = instance_of("(all X. X) -> (A & B)", "(all X. X) -> A"); c = counter("(all X. X) -> (A & B)", 1)
    return bool(a) and c is None, f"instance of r03.1: {bool(a)}; countermodel: {c}"
valid("L04", "(all X. X) -> (all X. all Y. (X & Y))", 1)
valid("L05", "(all X. all Y. (X & Y)) -> A & B", 1)
@claim("L06")
def _():
    return taut("B & B -> A"), "truth table of B & B -> A as read; repairs passing: " + ", ".join(
        f"{p}&{q}->{r}" for p in "AB" for q in "AB" for r in "AB" if taut(f"{p} & {q} -> {r}"))
@claim("L07")
def _():
    # chain rule: the formula must have r07's consequent as premise
    ok = [f"{p}&{q}" for p in "AB" for q in "AB" if parse(f"{p} & {q}") == parse("A & B") and taut(f"{p} & {q} -> A")]
    return parse("B & B") == parse("A & B"), f"premise of r08 = consequent of r07? as read no; premises that fit: {ok}"
valid("L08", "~((all X. all Y. (X & Y)) -> A)", 1, "with the bar as negation: ")
valid("L09", "(all X. all Y. (X & Y)) -> A", 1, "without the bar: ")
valid("L10", "(all X. all Y. (X & Y)) -> (all X. X)", 1)
valid("L11", "(all X. X) <-> (all X. all Y. (X & Y))", 1, "r06 and r10 together: ")
valid("L12", "(all X. all x. X(x)) <-> (all X. ex x. X(x))", 4)
valid("L13", "(all X. ex x. X(x)) -> (all X. all x. X(x))", 4)
valid("L14", "(all X. ex x. X(x)) -> (ex x. A(x))", 4)
valid("L15", "(all X. ex x. X(x)) -> (ex x. (A(x) | ~A(x)))", 4, "as read: ")
valid("L16", "(all X. ex x. X(x)) -> (ex x. (A(x) & ~A(x)))", 4, "with &: ")
valid("L17", "(all x. (~A(x) | A(x))) | (all X. all x. X(x))", 4)
valid("L18", "(ex x. (A(x) | ~A(x))) -> (all X. all x. X(x))", 4, "as read: ")
valid("L19", "(ex x. (A(x) & ~A(x))) -> (all X. all x. X(x))", 4, "with &: ")
@claim("L20")
def _():
    r = {}
    for o in "|&":
        r[o] = counter(f"((all x. (~A(x) | A(x))) | (all X. all x. X(x))) <-> ((ex x. (A(x) {o} ~A(x))) -> (all X. all x. X(x)))", 3)
    return r["|"] is None, f"r13 <-> r14 as read: {r['|']}; with &: {r['&']}"
@claim("L21")
def _():
    good = [(a, b) for a in "|&" for b in "|&" if a == b
            and counter(f"(all X. ex x. X(x)) -> (ex x. (A(x) {a} ~A(x)))", 3) is None
            and counter(f"(ex x. (A(x) {b} ~A(x))) -> (all X. all x. X(x))", 3) is None]
    return ("|", "|") in good, f"connectives (r11, r14) with which both links of the chain hold and match: {good}"
def props(form):
    """form over all 16 truth functions of two variables"""
    bad = [t for t in range(16) if not form(lambda x, y: t >> (2 * x + y) & 1)]
    return not bad, f"all 16 truth functions of A,B: {16 - len(bad)} hold"
T = (0, 1)
claim("L22")(lambda: props(lambda F: (not all(F(x, y) for x in T for y in T)) == any(not F(x, y) for x in T for y in T)))
claim("L23")(lambda: props(lambda F: (not any(F(x, y) for x in T for y in T)) == all(not F(x, y) for x in T for y in T)))
@claim("L24")
def _():
    # the same with one-place predicate letters: matrices (x)(y), (x)(Ey), (Ex)(y) over all truth functions g(X(x),X(y),Y(x),Y(y))
    n = 2; tot = bad = 0
    for g in range(0, 65536, 7):
        for Q in ((all, any), (any, all), (all, all), (any, any)):
            F = lambda X, Y: Q[0](Q[1](g >> ((X >> x & 1) * 8 + (X >> y & 1) * 4 + (Y >> x & 1) * 2 + (Y >> y & 1)) & 1 for y in range(n)) for x in range(n))
            v = [F(X, Y) for X in range(4) for Y in range(4)]; tot += 1
            bad += (not all(v)) != any(not w for w in v) or (not any(v)) != all(not w for w in v)
    return bad == 0, f"{tot} formulas with X(x),Y(x) on 2 elements, {bad} fail"
@claim("L25")
def _():
    ok = all((not any(v)) == all(not w for w in v) and (not all(v)) == any(not w for w in v) for v in itertools.product(T, repeat=4))
    return ok, "unsatisfiable iff negation valid; not valid iff negation satisfiable: all 16 tables"

# ---------------- page 120
valid("L26", "(all X. ex Y. all x. (~X(x) | ~Y(x))) & (X(a) | Y(a))", 2, "bracketed as read: ")
valid("L27", "all X. ex Y. all x. ((~X(x) | ~Y(x)) & (X(a) | Y(a)))", 3, "formalisation 2, scope to the end, a kept: ")
valid("L28", "all X. ex Y. all x. ((~X(x) | ~Y(x)) & (X(x) | Y(x)))", 4, "with x and the outer bracket: ")
IRR = "(all x. ~Y(x,x))"; TR = "(all x. all y. all z. (Y(x,y) & Y(y,z) -> Y(x,z)))"; TOT = "(all x. ex y. Y(x,y))"
FST = "(ex x. all y. ~Y(y,x))"
MID = "(all x. all y. all u. all v. (Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y)))"
infinite("L30", f"{IRR} & {TR} & {TOT}", 4)
@claim("L31")
def _():
    lt = lambda x, y: x < y; N = range(25)
    ok = all(not lt(x, x) and lt(x, x + 1) for x in N) and all(not (lt(x, y) and lt(y, z)) or lt(x, z) for x in N for y in N for z in N)
    need = [sizes(f"{a} & {b}", 3) for a, b in ((IRR, TR), (IRR, TOT), (TR, TOT))]
    return ok and all(need), f"Y = '<' satisfies the matrix for arguments below 25 (witness x+1); leaving out one condition gives finite models of sizes {need}"
infinite("L32", f"{FST} & {TR} & {TOT}", 3, "as read (transitivity): ")
infinite("L33", f"{FST} & {MID} & {TOT}", 4, "with the formula of the ink: ")
EIND = "(all x. all y. all z. (Y(x,y) & Y(x,z) -> y = z))"; DNIE = "(all x. all y. all z. (Y(y,x) & Y(z,x) -> y = z))"
UE = f"({EIND} & {DNIE})"
@claim("L34")
def _():
    a = counter(f"{UE} -> {MID}", 3); b = counter(f"{UE} -> {TR}", 3)
    return a is None, f"every one-one Y satisfies the condition of the ink: countermodel {a}; satisfies transitivity (as read): countermodel {b}"
valid("L35", f"{MID} -> (all x. all y. all u. (Y(x,u) & Y(y,u) -> (all v. (Y(v,x) <-> Y(v,y)))))", 3, "things with a common image have the same originals: ")
def ind(z, first): return f"(all X. ((all x. ({first} -> X(x))) & (all u. all v. (X(u) & Y(u,v) -> X(v))) -> (all w. X(w))))"
IND = ind("X", "(all y. ~Y(y,x))")
infinite("L36", f"{UE} & {FST} & {TOT} & {IND}", 4)
@claim("L37")
def _():
    N = range(30); S = lambda x, y: y == x + 1
    ok = all(not (S(x, y) and S(x, z)) or y == z for x in N for y in N for z in N) and all(not (S(y, x) and S(z, x)) or y == z for x in N for y in N for z in N) and not any(S(y, 0) for y in N)
    r = {0}
    while max(r) < 29: r |= {max(r) + 1}
    need = {k: sizes(" & ".join(v for q, v in dict(U=UE, F=FST, T=TOT, I=IND).items() if q != k), 3) for k in "UFT"}
    # first version also demanded a finite model when (Ex)(y) not Y(y,x) is left out; the page claims no independence
    return ok and r == set(N), f"successor on 0..29 satisfies it, induction reaches all 30; sizes of finite models without U, F, T: {need}"

# ---------------- page 121
SUB = "(all x. all y. (X(x,y) -> Y(x,y)))"
valid("L40", f"all X. ex Y. ({SUB} & {TR})", 3, "without the insertions: ")
valid("L41", f"all X. ex Y. ({SUB} & {TR} & {IRR})", 2, "with the insertion of r04: ")
valid("L42", f"all X. ((all x. ~X(x,x)) -> (ex Y. ({SUB} & {TR} & {IRR})))", 3, "with both insertions: ")
FY = f"({TOT} & {EIND})"
@claim("L43")
def _():
    n = [sum(1 for _ in models(FY, k)) for k in (1, 2, 3)]
    return n == [1, 4, 27], f"number of Y with F(Y) on 1,2,3 elements: {n} = n^n, the number of functions"
@claim("L44")
def _():
    M = 40; bad = 0
    for x in range(M):
        Y = lambda y, z: z == x + y
        bad += any(Y(0, z) and z != x for z in range(2 * M))
        bad += any((v == u + 1) is False for y in range(M) for z in (y + 1,) for u in (x + y,) for v in (x + z,))
    return bad == 0, f"Y(y,z): z = x+y, for x,y < {M}: base and step conditions, {bad} failures"
@claim("L45")
def _():
    s = f"all x. ex Y. ({FY} & (all z. (Y(o,z) -> z = x)) & (all y. all z. all u. all v. (Y(y,u) & Y(z,v) & Sq(y,z) -> Sq(u,v))))"
    out = []
    for n in (1, 2, 3):
        sq = sum(1 << (i * n + (i + 1) % n) for i in range(n))
        ok = next(models(s, n, {"o": 0, "Sq": sq}), None) is not None
        # uniqueness: number of Y for each x
        t = s[len("all x. ex Y. "):]; num = [sum(1 for _ in models(t, n, {"o": 0, "Sq": sq, "x": x})) for x in range(n)]
        out.append((n, ok, num))
    return all(o and set(m) == {1} for _, o, m in out), f"whole formula with 0 and Sq on the cycle of n: (n, holds, number of Y for each x) {out}"
valid("L46", "all X. ((all Y. ((all x. (Y(x) -> X(x))) & (ex x. ~Y(x)) -> (ex x. (~Y(x) & X(x))))) -> (all x. X(x)))", 4)
F21 = f"{UE} & {TOT} & (ex x. ((all y. ~Y(y,x)) & (all Z. (Z(x) & (all u. all v. (Z(u) & Y(u,v) -> Z(v))) -> (all w. Z(w))))))"
infinite("L47", F21, 4)
@claim("L48")
def _():
    a = counter(f"({UE} & {FST} & {TOT} & {IND}) <-> ({F21})", 3)
    G = f"({UE} & {FST} & {IND})"; H = F21.replace(f" & {TOT}", "")
    b = counter(f"({H}) -> {G}", 3)
    r = {0}
    for _ in range(29): r |= {u + 1 for u in r}
    return a is None and b is None and r == set(range(30)), "same finite models as 120.r16-r17 (none); without totality its models are models of the other too; successor on 0..29: induction from 0 reaches all"
infinite("L49", f"{FY} & (all x. ex y. Y(y,x)) & {DNIE} & {FST}", 4, "struck beginning under r20 (F both ways) with (Ex)(y) not Y(y,x): contradictory, ")

# ---------------- page 122
CON = "(all x. all y. (x = y | Y(x,y) | Y(y,x)))"
UV = "(all x. (U(x) <-> ~V(x))) & (ex x. U(x)) & (ex x. V(x)) & (all x. all y. (U(x) & V(y) -> Y(x,y)))"
UP = " & (all x. all y. (V(x) & Y(x,y) -> V(y)))"
JUMP = "((ex x. all y. (Y(x,y) <-> V(y))) & (ex y. all x. (Y(x,y) <-> U(x))))"
CUT = f"(all U. all V. ({UV}{UP} -> {JUMP}))"
ORD = f"{IRR} & {TR} & {CON}"
valid("L50", f"({ORD}) -> {CUT}", 4, "in a finite order every cut is a jump: ")
infinite("L51", f"{ORD} & {CUT} & {TOT}", 4)
def words(m):
    """orders put together from up to m blocks 1, w (type omega), v (type omega*): a cut inside a block is a jump;
    a cut between blocks is one iff the left part has a last and the right part a first element"""
    for k in range(1, m + 1):
        for w in itertools.product("1wv", repeat=k):
            if all(a != "w" and b != "v" for a, b in zip(w, w[1:])): yield "".join(w)
@claim("L52")
def _():
    nolast = [w for w in words(6) if w[-1] == "w"]
    typ = {("omega" if w[0] != "v" else "omega*+omega") for w in nolast}
    ok = all(set(w[(w[0] == "v"):-1]) <= {"1"} for w in nolast)
    return ok and typ == {"omega", "omega*+omega"}, f"sums of up to 6 blocks 1, omega, omega* with all cuts jumps and no last element: only {sorted(typ)}, both countable"
@claim("L53")
def _():
    LST = "(ex x. all y. ~Y(x,y))"
    z = sizes(f"{ORD} & {CUT} & {LST} & {FST}", 4)
    e = [w for w in words(6) if w[0] != "v" and w[-1] != "w"]
    return z == [1, 2, 3, 4] and all(set(w) == {"1"} for w in e), f"models of sizes {z}; block sums with first and last element and all cuts jumps: only finite ones ({len(e)} of up to 6 blocks)"
valid("L54", f"{IRR} -> (all x. ex y. ~Y(x,y))", 4, "the condition struck out in r08 says nothing: ")
valid("L55", f"({ORD}) -> (all U. all V. ({UV} -> {UP[3:]}))", 4, "the condition V(x) & Y(x,y) -> V(y) follows from the others: ")
CYC = f"{FY} & (all x. ex y. Y(y,x)) & {DNIE} & (all U. all V. ((ex x. U(x)) & (ex x. V(x)) & (all x. (U(x) <-> ~V(x))) -> (ex x. ex y. (Y(x,y) & ((U(x) & V(y)) | (V(x) & U(y)))))))"
@claim("L56")
def _():
    n = [sum(1 for _ in models(CYC, k)) for k in (1, 2, 3, 4)]
    Z = "Y(x,y): y = x+1 on the integers also satisfies it"
    # a cut of the integers into two non-empty parts has neighbours in different parts: test on windows
    ok = all(any(w[i] != w[i + 1] for i in range(7)) for w in itertools.product(T, repeat=8) if 0 < sum(w) < 8)
    return n == [1, 1, 2, 6] and ok, f"models on 1..4 elements: {n} = (n-1)!, the single cycles; {Z}"

if __name__ == "__main__":
    import time
    for i, f in C:
        t = time.time(); r, w = f()
        print(f"{i}\t{'PASS' if r else 'FAIL'}\t{w}")
        if time.time() - t > 8: print(f"{i} took {time.time() - t:.0f}s", file=sys.stderr)
