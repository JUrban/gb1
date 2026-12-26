r"""Checks for pages 9-12.  Run in the folder: python -I -B checks/run_all.py    One line a claim: id, result, what was computed.
Formulas are the page's formulas as read (text.md); where a bracket had to be supplied the function says so.
"""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import *

# ---------- helpers: normal forms by rewriting (not by table) ----------
def nnf(f, neg=False):
    f = parse(f) if isinstance(f, str) else f
    k = f[0]
    if k == "var": return ("not", f) if neg else f
    if k == "not": return nnf(f[1], not neg)
    if k == "imp": return nnf(("or", ("not", f[1]), f[2]), neg)
    if k == "iff": return nnf(("and", ("imp", f[1], f[2]), ("imp", f[2], f[1])), neg)
    op = {"and": "or", "or": "and"}[k] if neg else k
    return (op, nnf(f[1], neg), nnf(f[2], neg))

def lit(f): return "~" + f[1][1] if f[0] == "not" else f[1]

def spread(f, inner):
    """Members got by the distributive law.  inner='and': disjunction of conjunctions; inner='or': conjunction of disjunctions."""
    f = nnf(f) if isinstance(f, str) else f
    if f[0] in ("var", "not"): return {frozenset([lit(f)])}
    a, b = spread(f[1], inner), spread(f[2], inner)
    return {x | y for x in a for y in b} if f[0] == inner else a | b

def clash(m): return any("~" + x in m for x in m)

def canonical(f, inner, names):
    """Drop members with X and ~X, fill in the missing letters both ways: his ausgezeichnete Normalform, as a set of members."""
    out = set()
    for m in spread(f, inner):
        if clash(m): continue
        miss = [n for n in names if n not in m and "~" + n not in m]
        out |= {m | frozenset(c) for c in itertools.product(*[(n, "~" + n) for n in miss])}
    return out

def members(*ms): return {frozenset(m.split()) for m in ms}
def all_members(names): return {frozenset(c) for c in itertools.product(*[(n, "~" + n) for n in names])}

def closure(ops, start):
    """All truth functions of A,B (as 4-bit columns) got from start by the operations."""
    s = set(start)
    while True:
        n = s | {op(*a) for op, ar in ops for a in itertools.product(s, repeat=ar)}
        if n == s: return s
        s = n
A2, B2 = 0b1100, 0b1010
NOT = (lambda x: 15 ^ x, 1); AND = (lambda x, y: x & y, 2); OR = (lambda x, y: x | y, 2)
IMP = (lambda x, y: (15 ^ x) | y, 2); NAND = (lambda x, y: 15 ^ (x & y), 2)

def nd(x, y): return f"(~({x}) | ~({y}))"      # A|B, by its definition in p9 r10 left column
def nr(x, y): return f"(~({x}) & ~({y}))"      # A o B, by its definition in p9 r11 left column

def res(ok, text): return ("PASS" if ok else "FAIL"), text
def eq(s, t):
    c = counter(f"({s}) <-> ({t})")
    return res(c is None, "same truth table" if c is None else f"tables differ at {c}")
def ident(s):
    c = counter(s)
    return res(c is None, "tautology" if c is None else f"false at {c}")

# ---------- page 9 ----------
def L01():
    n = len(closure([AND, OR, NOT], [A2, B2])); return res(n == 16, f"&, v, not generate {n} of the 16 functions of A,B")
def L02(): return eq("A | B", "~(~A & ~B)")
def L03(): return eq("A & B", "~(~A | ~B)")
def L04(): return eq("A | B", "~A -> B")
def L05():
    n = [len(closure(o, [A2, B2])) for o in ([OR, NOT], [AND, NOT], [IMP, NOT])]
    return res(n == [16] * 3, f"generated of 16: v,not {n[0]}; &,not {n[1]}; ->,not {n[2]}")
def shef(lhs, build):
    r = eq(lhs, build(nd)); return r[0], r[1] + f"; with o in place of the stroke: {eq(lhs, build(nr))[0]}"
def L06(): return shef("~A", lambda s: s("A", "A"))
def L07(): return shef("A & B", lambda s: s(s("A", "B"), s("A", "B")))
def L08(): return shef("A | B", lambda s: s(s("A", "A"), s("B", "B")))
def L09(): return shef("A -> B", lambda s: s("A", s("B", "B")))
def L10():
    target = all_members("ABC"); alone = {}
    def test(c): return spread(f"(A | ~A) & (B | ~B) & {c}", "and") == target
    n = len(spread("(A | ~A) & (B | ~B) & (~C | ~C)", "and"))
    good = [c for c in ("(~C | ~C)", "(C | ~C)", "(~C | C)", "(C | C)", "(~C & ~C)") if test(c)]
    return res(test("(~C | ~C)"), f"as read {n} of the 8 members, none with C, false for C true; repairs that give all 8: {', '.join(good)}")
def L11():
    base = ["A", "B", "~A", "~B"]
    one = base + [f"({x} {o} {y})" for x in base for y in base for o in ("&", "|", "->", "<->")]
    fs = one + [f"~{x}" for x in one[4:]] + [f"({x} -> {y})" for x in one[4:16] for y in one[20:32]]
    data = [(tuple(value(f, dict(A=a, B=b)) for a in (0, 1) for b in (0, 1)), canonical(f, "and", "AB"), canonical(f, "or", "AB")) for f in fs]
    bad = sum((x[0] == y[0]) != (x[i] == y[i]) for x in data for y in data for i in (1, 2))
    return res(bad == 0, f"{len(fs)} expressions in A,B, all pairs, forms got by rewriting: {bad} disagreements with the tables")

# ---------- page 10 ----------
CYC, CYC2 = "(A -> B) & (B -> C) & (C -> A)", "(B -> A) & (C -> B) & (A -> C)"
def L12(): return eq(CYC, CYC2)
def L13(): return eq("A -> B", "~B -> ~A")
def L14(): return ident("A & B -> A")
def L15(): return ident("~A -> ~A | ~B")
def L16(): return ident("A -> A | B")
EX = "(~A | B) & (~B | C) & (~C | A)"
def L17():
    r = eq(EX, CYC); s = spread(CYC, "or") == spread(EX, "or"); return res(r[0] == "PASS" and s, "same table as r03, and r03 rewritten gives these three members")
def L18(): return eq("~A | B", "(~A | B) & (C | ~C)")      # opening bracket supplied
LINE13 = "(~A | B | C) & (~A | B | ~C)"                    # the wide spacing round & taken as brackets
def L19():
    want = spread(LINE13, "or"); got = lambda s: spread(s, "or") == want
    c = [f"(~A | B) {x} (C {y} ~C)" for x in "&|" for y in "&|"]
    return res(got("(~A | B) & (C | ~C)"), f"multiplying out does not give r13; of the four choices of the two signs these do: {'; '.join(s for s in c if got(s))}")
def L20():
    first = "~A | B | C & ~A | B | ~C"      # first formalisation: & binds stronger, no brackets
    ok = equiv("~A | B", LINE13) and spread(LINE13, "or") == canonical("~A | B", "or", "ABC")
    return res(ok, f"same table as ~A v B and its canonical form in A,B,C; first formalisation without brackets: {eq('~A | B', first)[0]}")
def L21():
    c = canonical(EX, "or", "ABC"); f = " & ".join("(" + " | ".join(sorted(m)) + ")" for m in c)
    return res(len(c) == 6 and equiv(f, CYC), f"{len(c)} members, equivalent to the example; missing two: all letters true, all false")
def L22():
    n_f = bad = 0
    for n in (1, 2, 3, 4):
        rows = list(itertools.product((0, 1), repeat=n)); full = (1 << len(rows)) - 1
        # a conjunction member is true on one row; a disjunction member is false on one row
        for f in range(full + 1):
            n_f += 1
            disj = sum(1 << i for i in range(len(rows)) if not f >> i & 1)           # disjunction of the members f lacks
            conj = full
            for i in range(len(rows)):
                if f >> i & 1: conj &= full ^ (1 << i)                               # conjunction of the members f lacks
            bad += (disj != full ^ f) + (conj != full ^ f)
    return res(bad == 0, f"all {n_f} truth functions of 1 to 4 letters, both forms: {bad} exceptions")
def L23(): return eq("~(A -> B)", "~(~A | B)")
R17 = "(A | B) & (A | ~B) & (~A | ~B)"      # underbrace left out, first bracket put before A
def L24():
    comp = all_members("AB") - canonical("~A | B", "or", "AB")
    return res(spread(R17, "or") == comp and equiv(R17, "~(A -> B)"), "exactly the three members that ~A v B lacks; same table as the negation")
def L25(): return res(equiv("(A | B) & (A | ~B)", "A") and equiv(R17, "A & (~A | ~B)"), "first two members together are A; both lines have the same table")
R19 = "(A & ~A) | (A & ~B)"
def L26(): return res(spread("A & (~A | ~B)", "and") == spread(R19, "and") and equiv("A & (~A | ~B)", R19), "multiplying out r18 gives exactly the two members")
def L27(): return res(contradiction("A & ~A") and equiv(R19, "A & ~B") and equiv("A & ~B", "~(A -> B)"), "first member always false; rest has the same table, also as the negation of A -> B")

# ---------- page 11 ----------
R03 = "(~A & B) | (~A & ~B) | (A & B)"
def L28(): return res(spread(R03, "and") == canonical("~A | B", "and", "AB") and equiv(R03, "~A | B"), "exactly the canonical disjunctive form got by rewriting")
def L29(): return res(all_members("AB") - spread(R03, "and") == members("A ~B") and equiv("A & ~B", "~(~A | B)"), "the one missing member, same table as the negation")
def rows3(): return [dict(S=s, T=t, A=a) for s in (0, 1) for t in (0, 1) for a in (0, 1)]
def L30():
    ok = [v for v in rows3() if not (v["S"] and v["T"]) or v["A"]]
    return res(all(value("S & T -> A", v) for v in ok), f"true in all {len(ok)} value rows in which 'if S, T then A' is not broken")
def L31():
    t = [v for v in rows3() if value("S & T -> A", v)]
    return res(all(v["A"] for v in t if v["S"] and v["T"]), "in every row with the implication, S and T true, A is true")
def L32():
    t = [v for v in rows3() if value("S & T -> A", v)]
    return res(len(t) == 7 and not taut("S & T -> A"), "implication true in 7 of 8 rows yet not identical: truth of it alone needs no logical connection")

# ---------- page 12 : a conjunction A & B & ... & K of relations is a truth function F of A1..An ----------
def functions(n):
    rows = list(itertools.product((0, 1), repeat=n))
    for bits in itertools.product((0, 1), repeat=len(rows)): yield dict(zip(rows, bits))
def premiss_sets():
    for n in (1, 2, 3):
        for f in functions(n): yield n, [f]
    fs = list(functions(2))
    for k in (2, 3):
        for c in itertools.combinations(fs, k): yield 2, list(c)
def L33():
    n_s = bad = 0
    for n, ps in premiss_sets():
        n_s += 1; rows = list(ps[0])
        always = all(r[0] for r in rows if all(p[r] for p in ps))                    # S1 true whatever sentences are taken
        identical = all((not min(p[r] for p in ps)) or r[0] for r in rows)           # column of A & ... & K -> A1
        bad += always != identical
    return res(bad == 0, f"{n_s} systems of relations (n up to 3): S1 forced true exactly when the formula is identical; {bad} exceptions")
def L34():
    n_s = bad = other = 0
    for n, ps in premiss_sets():
        n_s += 1; rows = list(ps[0])
        ident_ = all((not min(p[r] for p in ps)) or r[0] for r in rows)
        comp = any(not r[0] and all(p[r] for p in ps) for r in rows)                 # a row with S1 false, all relations true
        compT = any(r[0] and all(p[r] for p in ps) for r in rows)                    # the same with S1 true: must not do
        bad += comp == ident_; other += compT and ident_
    return res(bad == 0, f"{n_s} systems: row with S1 false and all relations true exists exactly when not identical, {bad} exceptions; with S1 true instead {other} exceptions")
def L35():
    fs = list(functions(2)); rows = list(fs[0]); n_s = bad = 0
    for k in (0, 1, 2):
        for ps in itertools.combinations(fs, k):
            for c in fs:
                n_s += 1
                sound = not any(all(p[r] for p in ps) and not c[r] for r in rows)
                col = [c[r] for r in rows]
                for p in ps: col = [(not p[r]) or x for r, x in zip(rows, col)]       # P1 -> (P2 -> C)
                bad += sound != all(col)
    return res(bad == 0, f"{n_s} principles with up to 2 premisses over two sentences: sound exactly when the implication is identical")
def L36():
    fs = list(functions(2)); rows = list(fs[0]); n_s = bad = 0
    for p in fs:
        for c in fs:
            if all((not p[r]) or c[r] for r in rows):
                n_s += 1; bad += any(p[r] and not c[r] for r in rows)
    sch = ["A & B -> A", "~A -> ~A | ~B", "A -> A | B"]
    ok = all(taut(subst(s, {"A": a, "B": b})) and follows([show(parse(s)[1])], show(parse(s)[2])) for s in sch for a in ("C", "C -> D", "~C") for b in ("D", "C & D"))
    return res(bad == 0 and ok, f"{n_s} identical implications of two letters all give sound rules; the three of page 10 also after substitution")
def L37(): return "not checkable", "thesis that every principle on whole sentences has this form; L35 is its truth-functional part"

if __name__ == "__main__":
    for i in range(1, 38):
        k = f"L{i:02d}"; print(k, *globals()[k](), sep="\t")
