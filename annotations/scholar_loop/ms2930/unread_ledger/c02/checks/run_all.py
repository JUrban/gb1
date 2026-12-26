"""Runs every claim of the ledger:  python -I -B checks/run_all.py  (from the reader's folder)"""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "tools"))
from logic import parse, value, taut, contradiction, equiv, instance_of, show, subst
T, F = True, False
BB = list(itertools.product([T, F], repeat=2))
V3 = [dict(zip("ABC", v)) for v in itertools.product([T, F], repeat=3)]
CL = []

def claim(i):
    def d(f): CL.append((i, f)); return f
    return d

def eqs(*p):            # chain of "same truth function"
    bad = [f"{s} vs {t}" for s, t in zip(p, p[1:]) if not equiv(s, t)]
    return not bad, "equal in every assignment" if not bad else "differ: " + "; ".join(bad)

def lits(vs): return [(v, s) for v in vs for s in (T, F)]
def lit(l): return l[0] if l[1] else "~" + l[0]
def conj(ls): return "(" + " & ".join(map(lit, ls)) + ")"
def disj(ls): return "(" + " | ".join(map(lit, ls)) + ")"

# ---- page 5 / 6: the arrow
# L01 (page 5 row 22, a heading) asserts nothing a program can decide: no function
@claim("L02")
def _():
    ok = all(value(parse("B"), dict(A=a, B=b)) for a, b in BB if a and value(parse("A -> B"), dict(A=a, B=b)))
    n = 0
    for f in itertools.product([T, F], repeat=4):
        t = dict(zip(BB, f)); n += all(b for (a, b) in BB if a and t[a, b])
    return ok, f"A and A->B both true only with B true; {n} of 16 functions have this property (all with true->false = false)"

@claim("L03")
def _():
    t = {(a, b): value(parse("A -> B"), dict(A=a, B=b)) for a, b in BB}
    ok = t == {(a, b): not (a and not b) for a, b in BB}
    return ok, "false at true->false, true at the three other places; of the 8 functions of L02 the one true most often"

# ---- page 6
@claim("L04")
def _():
    legs = 4; p = legs == 5; q = 2 * legs == 11
    return (not p) or q, f"antecedent {p}, consequent {q}: implication true"

@claim("L05")
def _():
    legs = 4; p = legs == 5; q = 2 * legs == 8
    return (not p) or q, f"antecedent {p}, consequent {q}: implication true"

@claim("L06")
def _(): return eqs("A & (B & C)", "(A & B) & C")
@claim("L07")
def _(): return eqs("A | (B | C)", "(A | B) | C")
@claim("L08")
def _(): return eqs("A & B", "B & A")

def readable(s):
    try: parse(s); return True
    except ValueError: return False

@claim("L09")
def _():
    s = "(A & B) | C)"; rep = []
    for i, ch in enumerate(s):                       # leave out one sign
        t = s[:i] + s[i + 1:]
        if readable(t) and equiv(t, "(A | C) & (B | C)"): rep.append(t)
    for i in range(len(s) + 1):                      # put in one bracket
        t = s[:i] + "(" + s[i:]
        if readable(t) and equiv(t, "(A | C) & (B | C)"): rep.append(t)
    return readable(s), f"one closing bracket too many: not a formula; one-sign repairs that pass: {sorted(set(rep))}"

@claim("L10")
def _():
    # rows 13-14: case C true, case C false
    a, b = parse("(A & B) | C"), parse("(A | C) & (B | C)"); ab = parse("A & B")
    ok = all((value(a, v) and value(b, v)) if v["C"] else value(a, v) == value(b, v) == value(ab, v) for v in V3)
    return ok, "C true: both true; C false: both = A & B; so the two are the same function"

@claim("L11")
def _():
    s = "( & B) | (A & C)"; one = []; two = []
    for x in "ABC":
        t = f"({x} & B) | (A & C)"
        if equiv("(A | B) & C", t): one.append(t)
    for w in itertools.product("ABC", repeat=4):
        t = f"({w[0]} & {w[1]}) | ({w[2]} & {w[3]})"
        if equiv("(A | B) & C", t): two.append(t)
    return readable(s), f"a letter is missing: not a formula; the letter alone supplied: {one}; of all 81 letterings (p & q) | (r & s) {len(two)} pass, among them (A & C) | (B & C): {'(A & C) | (B & C)' in two}"

@claim("L12")
def _(): return all((a and T) == a for a in (T, F)), "table over A"
@claim("L13")
def _(): return all((a and F) == F for a in (T, F)), "table over A"
@claim("L14")
def _(): return all((a or F) == a for a in (T, F)), "table over A"
@claim("L15")
def _(): return all((a or T) == T for a in (T, F)), "table over A"

@claim("L16")
def _():
    d1 = equiv("(A & B) | C", "(A | C) & (B | C)"); d2 = equiv("(A | B) & C", "(A & C) | (B & C)")
    r = range(-3, 4)
    m = all((a + b) * c == a * c + b * c for a in r for b in r for c in r)
    p = all(a * b + c == (a + c) * (b + c) for a in r for b in r for c in r)
    return d1 and d2 and m and not p, "both distributive laws hold for & and v, only one of the two for + and x (-3..3): so & v may be matched with x + and with + x"

# ---- page 7
@claim("L17")
def _(): return eqs("A & A", "A")
@claim("L18")
def _(): return eqs("A | A", "A")

D1, D2 = "ABC", "BCD"
PAGE = [("A", "B"), ("B",), ("C", "B"), ("C", "A"), ("C",), ("D", "A"), ("D", "B"), ("D", "C")]
UNDER = [("A", "B"), ("C", "B"), ("C", "A"), ("D", "B"), ("D", "C")]
R03 = " & ".join("(" + " | ".join(c) + ")" for c in PAGE)

@claim("L19")
def _():
    prod = {frozenset(p) for p in itertools.product(D1, D2)}
    ok = prod == {frozenset(c) for c in PAGE} and equiv("(A & B & C) | (B & C & D)", R03)
    return ok, f"3 x 3 = 9 members, (B v C) twice, so {len(prod)}: exactly the 8 on the page (last two = row 4); equal function"

@claim("L20")
def _():
    cs = {frozenset(c) for c in PAGE}
    absorbed = {c for c in cs if any(d < c for d in cs)}
    return absorbed == {frozenset(c) for c in UNDER}, "members absorbed by B or by C = exactly the five underlined; left: B, C, (D v A)"

@claim("L21")
def _(): return eqs("(A | B) & B", "B")
@claim("L22")
def _(): return eqs("(A & B) | B", "B")

@claim("L23")
def _():
    cand = set(); alll = [frozenset(c) for k in (1, 2) for c in itertools.combinations("ABCD", k)]
    for k in range(1, 5):
        for s in itertools.combinations(alll, k):
            if any(x < y for x in s for y in s): continue
            f = " & ".join("(" + " | ".join(sorted(c)) + ")" for c in s)
            if equiv(f, "(A & B & C) | (B & C & D)"): cand.add(f)
    ok = equiv("B & C & (A | D)", "(A & B & C) | (B & C & D)") and equiv("B & C & (A | D)", R03)
    return ok and len(cand) == 1, f"conjunctions of letters and two-letter disjunctions without absorbed members: {len(cand)} passes, {sorted(cand)} (12 ways of writing it)"

@claim("L24")
def _(): return contradiction("A & ~A"), "false in both assignments (A & A would not be)"
@claim("L25")
def _(): return taut("A | ~A"), "true in both assignments"

# the procedure of rows 10-12
def step1(f):
    if f[0] == "var": return f
    g = [step1(x) for x in f[1:]]
    if f[0] == "imp": return ("or", ("not", g[0]), g[1])
    if f[0] == "iff": return ("and", ("or", ("not", g[0]), g[1]), ("or", ("not", g[1]), g[0]))
    return (f[0],) + tuple(g)
def step2(f, neg=False):
    if f[0] == "var": return ("not", f) if neg else f
    if f[0] == "not": return step2(f[1], not neg)
    op = {"and": "or", "or": "and"}[f[0]] if neg else f[0]
    return (op, step2(f[1], neg), step2(f[2], neg))
def step3(f, outer):       # sets of members; outer = "and": conjunctive form
    if f[0] in ("var", "not"): return {frozenset([f])}
    a, b = step3(f[1], outer), step3(f[2], outer)
    return a | b if f[0] == outer else {x | y for x in a for y in b}
def val_nf(s, outer, v):
    i, o = (any, all) if outer == "and" else (all, any)
    return o(i(value(l, v) for l in m) for m in s)

@claim("L26")
def _():
    base = [("var", "A"), ("var", "B"), ("var", "C")]; lv = base + [("not", x) for x in base]
    ops = ("and", "or", "imp", "iff"); l1 = [(o, x, y) for o in ops for x in base for y in base]
    fs = l1 + [("not", x) for x in l1] + [(o, x, y) for o in ops for x in l1[::3] for y in lv] + [("not", (o, x, y)) for o in ops for x in l1[::4] for y in l1[1::4]]
    ok = True
    for f in fs:
        g = step2(step1(f))
        for outer in ("and", "or"):
            nf = step3(g, outer); ok &= all(val_nf(nf, outer, v) == value(f, v) for v in V3)
    return ok, f"steps 1-3 run on {len(fs)} formulas in A, B, C: conjunctive and disjunctive form both equal the formula"

@claim("L27")
def _(): return eqs("A <-> B", "(A -> B) & (B -> A)")
@claim("L28")
def _(): return eqs("(A -> B) & (B -> A)", "(~A | B) & (~B | A)")

R16 = [("~A", "~B"), ("B", "~B"), ("~A", "A"), ("B", "A")]
@claim("L29")
def _():
    prod = {frozenset(p) for p in itertools.product(("~A", "B"), ("~B", "A"))}
    s = " | ".join(f"({a} & {b})" for a, b in R16)
    return prod == {frozenset(p) for p in R16} and equiv(s, "(~A | B) & (~B | A)"), "2 x 2 = 4 members of the multiplication = the four of the row; equal function"
@claim("L30")
def _():
    bad = [i + 1 for i, (a, b) in enumerate(R16) if contradiction(f"{a} & {b}")]
    return bad == [2, 3], f"always false: members {bad}, those with the word under them"
@claim("L31")
def _():
    L = lits("AB"); pairs = [p for p in itertools.combinations(L, 2)]; pas = []
    for k in range(1, 4):
        for s in itertools.combinations(pairs, k):
            if any(contradiction(conj(m)) for m in s): continue
            f = " | ".join(conj(m) for m in s)
            if all(value(parse(f), dict(A=a, B=b)) == (a == b) for a, b in BB): pas.append(f)
    ok = equiv("(A & B) | (~A & ~B)", " | ".join(f"({a} & {b})" for a, b in R16)) and all(value(parse("(A & B) | (~A & ~B)"), dict(A=a, B=b)) == ((a and b) or (not a and not b)) for a, b in BB)
    return ok and len(pas) == 1, f"disjunctions of two-letter members, none always false, true just when both true or both false: {len(pas)}, {pas}; equivalents of other form (rows 13-15) also pass"

# ---- page 8
FIELD = {1: (T, T), 2: (F, T), 3: (T, F), 4: (F, F)}      # columns A true/false, rows B true/false
@claim("L32")
def _():
    n = {}
    for k, f in ((1, "A & B"), (2, "~A & B"), (3, "A & ~B"), (4, "~A & ~B")):
        n[k] = [j for j, (a, b) in FIELD.items() if value(parse(f), dict(A=a, B=b))]
    return all(n[k] == [k] for k in n), f"each of the four conjunctions is true in its own field and only there: {n}"

def dnfs(vs):
    full = list(itertools.product([T, F], repeat=len(vs))); seen = {}
    for k in range(len(full) + 1):
        for s in itertools.combinations(full, k):
            seen[tuple(any(all(x == y for x, y in zip(r, m)) for m in s) for r in full)] = (k, s)
    return full, seen
@claim("L33")
def _():
    full, seen = dnfs("AB"); zero = [t for t, (k, s) in seen.items() if k == 0]
    return len(seen) == 16 and zero == [(F,) * 4], "all 16 functions reached; only the always false one needs the disjunction of no members"
@claim("L34")
def _(): return contradiction("A & ~A") and equiv("A & ~A", "(A & B) & ~(A & B)"), "always false, as the empty disjunction is"
@claim("L35")
def _():
    full, seen = dnfs("AB")
    return all({r for r, x in zip(full, t) if x} == set(s) for t, (k, s) in seen.items()), "for each of the 16: members taken = conjunctions in whose field the function is true"

R16_18 = ["A & B & C", "A & ~B & ~C", "~A & B & ~C", "~A & ~B & C", "~A & ~B & ~C"]
R17 = ["~A & B & C", "A & ~B & C", "A & B & ~C"]
@claim("L36")
def _():
    alle = {conj(m) for m in itertools.product(*[lits(v) for v in "ABC"])}
    rest = sorted(alle - {f"({x})" for x in R16_18})
    return rest == sorted(f"({x})" for x in R17), f"8 conjunctions in all, 5 on rows 16 and 18; missing: {rest}, one set, 6 orders"
@claim("L37")
def _():
    c = [sum(value(parse(x), v) for v in V3) for x in R16_18 + R17]
    first = [x for x in R16_18 + R17 if value(parse(x), dict(A=T, B=T, C=T))]
    return len(first) == 8, f"rows 16-18 taken as belonging to one field (the first): only {first} does; the {len(c)} conjunctions are true in {sum(c)} different fields, one each: '8 Felder' passes"
@claim("L38")
def _():
    full, seen = dnfs("ABC")
    return len(seen) == 256, f"{len(seen)} of 2^8 = 256 functions reached by disjunctions of the eight"
@claim("L39")
def _(): return eqs("~(A & B & C)", "~(A & B) | ~C", "~A | ~B | ~C")
@claim("L40")
def _(): return eqs("~(A | B | C)", "~(A | B) & ~C", "~A & ~B & ~C")
@claim("L41")
def _():
    # from (A&B)vC = (AvC)&(BvC): put ~A, ~B, ~C, negate both sides, de Morgan, double negation
    l, r = subst("(A & B) | C", dict(A="~A", B="~B", C="~C")), subst("(A | C) & (B | C)", dict(A="~A", B="~B", C="~C"))
    a = step2(("not", l)); b = step2(("not", r))
    ok = equiv(l, r) and a == parse("(A | B) & C") and b == parse("(A & C) | (B & C)")
    l, r = subst("(A | B) & C", dict(A="~A", B="~B", C="~C")), subst("(A & C) | (B & C)", dict(A="~A", B="~B", C="~C"))
    ok &= step2(("not", l)) == parse("(A & B) | C") and step2(("not", r)) == parse("(A | C) & (B | C)")
    return ok, "substitute the negated letters, negate, drive the bars inward: sign for sign the other law, in both directions"
@claim("L42")
def _():
    full = list(itertools.product([T, F], repeat=3)); ok = True; n = 0
    for k in range(1, 9):
        for s in itertools.combinations(full, k):
            cs = {frozenset()}
            for m in s:
                cs = {c | {(i, x)} for c in cs for i, x in enumerate(m)}
                cs = {c for c in cs if not any((i, not x) in c for i, x in c)}      # A v ~A is always true: left out
                cs = {c for c in cs if not any(d < c for d in cs)}                  # absorption, page 7
            n += 1
            ok &= all(all(any(v[i] == x for i, x in c) for c in cs) == (v in s) for v in full)
    return ok, f"multiplying out turns all {n} non-empty disjunctive forms in A, B, C into equal conjunctive ones"

if __name__ == "__main__":
    for i, f in CL:
        ok, what = f()
        print(f"{i}\t{'PASS' if ok else 'FAIL'}\t{what}")
