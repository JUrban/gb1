from common import *
F1 = lambda: P(maths(14, 2) + maths(14, 3))
r05 = lambda: P(maths(14, 5))
r06 = lambda: P(maths(14, 6) + maths(14, 7))

def L13():
    f = F1(); return ok(taut(f), "r02+r03 joined: well formed, tautology")
def L14():
    a = parse(F1())[1]; b = "(~A | D) & (~B | D) & (~C | D) & (A | B | C)"
    return ok(equiv(a, b), "dots filled with (~B|D)&(~C|D)&(A|B|C): equivalent to the antecedent of r02-r03")
def L15():
    s = r05(); first = parse(s); his = parse_v(s)
    a = parse(F1())[1]
    return ok(taut(his) and equiv(his[1], a), f"& before v: tautology {taut(first)} (first formalisation); v before &: tautology {taut(his)}, antecedent equivalent to r02-r03 {equiv(his[1], a)}")
def L16():
    s = parse(r06()); return ok(taut(s) and equiv(s[1], parse_v(r05())[1]), "r06+r07: tautology, antecedent equivalent to that of r05")
def L17():
    s = parse(P(maths(14, 8))); o = parse(r06())[1]
    return ok(contradiction(o[1]) and o[2] == s[1] and taut(s), "first member of r06 always false, second member is literally the antecedent of r08; r08 tautology")
def L18():
    a, b, c = "A -> (B -> C)", "A & B -> C", P(maths(14, 12))
    return ok(equiv(a, b) and equiv(a, c) and equiv(b, c), f"both equivalent to {c}")
def L19():
    base = "~A | ~B | C"; cands = ["A -> (B -> C)", "(A -> B) -> C", "A & B -> C", "A | B -> C", "A -> B & C", "A -> B | C"]
    good = [c for c in cands if equiv(c, base)]
    return ok(good == ["A -> (B -> C)", "A & B -> C"], f"of {len(cands)} formulas of this shape only the two proposed agree with r12")
def L20():
    return ok(taut(P(maths(14, 13))) and parse(P(maths(14, 13))) == parse(P(maths(13, 12))), "tautology, sign for sign p.13 r12")
def exported(f, g):
    "g = X->(Y->Z) when f = X&Y->Z"
    return f[0] == "imp" and f[1][0] == "and" and g == ("imp", f[1][1], ("imp", f[1][2], f[2]))
def L21():
    f, g = parse(P(maths(14, 13))), parse(P(maths(14, 14)))
    return ok(exported(f, g) and taut(g), "r14 is r13 exported, sign for sign; tautology")
def L22():
    f = parse(P(maths(14, 15))); return ok(taut(f) and f == parse(F1()), "tautology; same formula as r02-r03")
def L23():
    f, g = parse(P(maths(14, 15))), parse(P(maths(14, 16)))
    return ok(exported(f, g) and taut(g), "r16 is r15 exported, sign for sign; tautology")
def L24():
    g, h = parse(P(maths(14, 14))), parse(P(maths(14, 16)))
    nots = [taut(("iff",) + parse(P(maths(14, r)))[1:]) for r in (13, 15)]
    return ok(taut(("iff",) + g[1:]) and taut(("iff",) + h[1:]), f"r14, r16 with ~ for the main arrow: tautologies; r13, r15 with ~: {nots}")
