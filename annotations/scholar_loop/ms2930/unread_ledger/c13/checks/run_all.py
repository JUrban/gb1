"""Ledger checks for pages 51-54.  Run from the folder: python -I -B checks/run_all.py"""
import itertools, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import taut, equiv, follows, subst, instance_of, parse, show

RES = []


def out(n, ok, msg):
    RES.append(ok); print(f"L{n:02d}\t{'PASS' if ok else 'FAIL'}\t{msg}")


# ---- signed existence statements of page 51: +(F) = something is F, -(F) = nothing is F ----
# One-place predicates only: a structure is, up to equivalence, a non-empty set of types, so running through all
# sets of types DECIDES the inference (no bound on the domain is involved).
def models(names):
    types = [dict(zip(names, b)) for b in itertools.product((True, False), repeat=len(names))]
    for k in range(1, 2 ** len(types)):
        yield [t for i, t in enumerate(types) if k >> i & 1]


def ev(st, dom):
    if st.startswith("not "):                       # a bar over the whole signed statement
        return not ev(st[4:], dom)
    if st.startswith("all "):
        return all(eval(st[4:], {}, t) for t in dom)
    some = any(eval(st[1:], {}, t) for t in dom)
    return some if st[0] == "+" else not some


def infers(prem, concl, names):
    return all(ev(concl, d) for d in models(names) if all(ev(p, d) for p in prem))


MP, SM = "all (not M or P)", "+(S and M)"
NMP = "-(M and not P)"
AB, ANB = "-(A and B)", "-(A and not B)"


def figure(n, prem, read, repaired, names, what):
    a, b = infers(prem, read, names), infers(prem, repaired, names)
    out(n, a, f"{what}: as read {'follows' if a else 'does not follow'}; without the bar {'follows' if b else 'does not follow'}")


figure(1, [MP, SM], "not +(S and P)", "+(S and P)", "MSP", "left figure")
figure(2, [NMP, SM], "not +(S and P)", "+(S and P)", "MSP", "right figure")

lits = [x + y for x in ("", "not ") for y in "MSP"]
pairs = [(a, b) for a, b in itertools.combinations(lits, 2) if a[-1] != b[-1]]
good = [f"{s}({a} and {b})" for s in "+-" for a, b in pairs
        if infers([MP, f"{s}({a} and {b})"], "+(S and P)", "MSP")]
# first version left out the second test and kept +(M and not P), which contradicts the premise M -> P
nontriv = [g for g in good if not infers([g], "+(S and P)", "MSP")
           and any(ev(MP, d) and ev(g, d) for d in models("MSP"))]
out(3, nontriv == ["+(M and S)"], f"second premise: of {2*len(pairs)} signed pairs {len(good)} give the conclusion, not by themselves and compatibly with M->P: {nontriv}")

out(4, all(ev(MP, d) == ev(NMP, d) for d in models("MP")), "M->P and -(M & ~P) agree on all sets of types")
out(5, infers([NMP], "-(M and S and not P)", "MSP"), "-(M&~P) gives -(M&S&~P)")
out(6, infers(["-(M and S and not P)", SM], "+(S and P)", "MSP"), "-(M&S&~P), +(S&M) give +(S&P)")
out(7, equiv("(M & S & ~P) | (M & S & P)", "M & S"), "struck disjunction is equivalent to M & S")
figure(8, [AB, "+(A)"], "not +(A and not B)", "+(A and not B)", "AB", "-(A&B), +(A)")
figure(9, [AB, ANB], "not -(A)", "-(A)", "AB", "-(A&B), -(A&~B)")
figure(10, ["-(A)"], "not -(A and B)", "-(A and B)", "AB", "-A")
figure(11, ["+(A and B)"], "not +(A)", "+(A)", "AB", "+(A&B)")


def closure(start):
    """The rules of r08-r14 (without bars) on signed conjunctions of literals of M, S, P."""
    L = ["M", "S", "P", "~M", "~S", "~P"]
    neg = lambda l: l[1:] if l[0] == "~" else "~" + l
    sets = [frozenset(c) for k in range(1, 4) for c in itertools.combinations(L, k) if len({x[-1] for x in c}) == k]
    have = set(start)
    while True:
        new = set()
        for X in sets:
            for l in L:
                if l in X or neg(l) in X:
                    continue
                Y = X | {l}; Z = X | {neg(l)}
                if ("-", X) in have: new.add(("-", Y))
                if ("+", Y) in have: new.add(("+", X))
                if ("-", Y) in have and ("+", X) in have: new.add(("+", Z))
                if ("-", Y) in have and ("-", Z) in have: new.add(("-", X))
        if new <= have:
            return have
        have |= new


c = closure([("-", frozenset(["M", "~P"])), ("+", frozenset("SM"))])
out(12, ("+", frozenset("SP")) in c and ("-", frozenset(["M", "S", "~P"])) in c,
    "closure under the four rules (bars removed) contains -(M&S&~P) and +(S&P)")

# ---- algebra, page 51: polynomials as dicts of exponents ----
def pmul(p, q):
    r = {}
    for (a, b), c in p.items():
        for (d, e), f in q.items():
            r[a + d, b + e] = r.get((a + d, b + e), 0) + c * f
    return {k: v for k, v in r.items() if v}


def ident(s1, s2, s3):
    return pmul({(1, 0): 1, (0, 1): s1}, {(1, 0): 1, (0, 1): s2}) == {(2, 0): 1, (0, 2): s3}


out(13, ident(1, -1, -1), "(f+g)(f-g) = f^2-g^2 as polynomials in the two values")
SG = {1: "+", -1: "-"}
R27 = "(f(u)+g(u))(f(u)-g(u))=f(u)^2-g(u)^2"
cand = [t for t in itertools.product((1, -1), repeat=3) if ident(*t)]
hit = [f"(x{SG[a]}y)(x{SG[b]}y)=x^2{SG[c_]}y^2" for a, b, c_ in cand]
hit2 = [h for h in hit if h.replace("x", "f(u)").replace("y", "g(u)") == R27]
out(14, hit2 == ["(x+y)(x-y)=x^2-y^2"], f"8 sign patterns, {len(cand)} identities, {len(hit2)} goes into r27 by substitution: {hit2[0]}")

# ---- page 52 ----
def balanced(s):
    d = 0
    for ch in s:
        d += (ch == "(") - (ch == ")")
        if d < 0: return False
    return d == 0


out(15, balanced("A, A(a), A(a,b,"), f"list as read has an open bracket; 'A, A(a), A(a,b)' closed: {balanced('A, A(a), A(a,b)')}")
out(16, taut("A | ~A"), "tautology")
P52 = ["A", "A1(a)", "A2(a,b)"]                       # one name per number of argument places
ok = [(p, q) for p in P52 for q in P52 if instance_of(f"{p} | ~{q}", "X | ~X")]
left = [f"{p} | ~{q}" for p, q in ok if p not in ("A", "A2(a,b)")]
out(17, left == ["A1(a) | ~A1(a)"], f"9 disjunctions, {len(ok)} instances of the schema, {len(left)} not already on r16 or r19: {left}")
out(18, show(subst("A | ~A", {"A": "A2(a,b)"})) == show(parse("A2(a,b) | ~A2(a,b)")), "r16 with A := A(a,b) is r19")

# ---- page 53: the argument place is written Aa, Ba (another letter than A, B) ----
r1, r1x = "(A -> B) -> (~B -> ~Aa)", "(A -> B) -> (~B -> ~A)"
r3, r3x = "(Aa -> Ba) -> (~Ba -> ~A)", "(Aa -> Ba) -> (~Ba -> ~Aa)"
out(19, taut(r1), f"r01 as read is {'' if taut(r1) else 'no '}tautology; with ~A at the end: {taut(r1x)}")
m = {"A": "Aa", "B": "Ba"}
same = show(subst(r1, m)) == show(parse(r3))
out(20, same and taut(r3), f"r03 as read: r01 with A:=A(a), B:=B(a) gives it {same}, tautology {taut(r3)}; "
    f"both repaired: result of the substitution {show(subst(r1x, m)) == show(parse(r3x))}, tautology {taut(r3x)}")

def orders_hold(f, n=4):
    return all(f(dict(zip("abc", v))) for k in range(1, n + 1) for v in itertools.product(range(k), repeat=3))


CON = {"->": lambda p, q: (not p) or q, "|": lambda p, q: p or q, "&": lambda p, q: p and q, "<->": lambda p, q: p == q}
allc = [(u, v, k) for u in "abc" for v in "abc" for k in CON
        if orders_hold(lambda e: CON[k](e["a"] < e["b"] and e[u] < e[v], e["a"] < e["c"]))]
use = [t for t in allc if not orders_hold(lambda e: CON[t[2]](e[t[0]] < e[t[1]], e["a"] < e["c"]))
       and not orders_hold(lambda e: not (e["a"] < e["b"] and e[t[0]] < e[t[1]]))]
out(21, use == [("b", "c", "->")], f"36 fillings, {len(allc)} hold in all linear orders up to 4, {len(use)} with both premises used and compatible: {use}")


def trans_models(n=3):
    prs = [(i, j) for i in range(n) for j in range(n)]
    for bits in itertools.product((0, 1), repeat=n * n):
        R = {p for p, b in zip(prs, bits) if b}
        if all((i, l) in R for i, j in R for k, l in R if j == k):
            yield R


r8 = "L(a,b) & L(b,c) -> L(a,c)"
r11 = r8.replace("c", "a")
hold = all((a, a) in R for R in trans_models() for a in range(3) for b in range(3) if (a, b) in R and (b, a) in R)
out(22, r11 == "L(a,b) & L(b,a) -> L(a,a)" and hold, f"r08 with c := a gives exactly one formula, {r11}; it holds in all transitive relations on 3 things")

G1 = ["A -> (B -> A)", "(A -> (A -> B)) -> (A -> B)", "(A -> (B -> C)) -> (B -> (A -> C))", "(B -> C) -> ((A -> B) -> (A -> C))"]
RULES = {"add antecedent": (["Q"], "P -> Q"), "drop doubled antecedent": (["P -> (P -> Q)"], "P -> Q"),
         "exchange antecedents": (["P -> (Q -> R)"], "Q -> (P -> R)"), "chain": (["P -> Q", "Q -> R"], "P -> R")}
out(23, all(follows(p, q) for p, q in RULES.values()), "the four named rules each preserve truth: " + ", ".join(RULES))


def serves(ax, prem, concl):
    """axiom instance = prem_i -> (prem_j -> concl) in some order of the premises"""
    return any(instance_of(" -> ".join(f"({x})" for x in list(o) + [concl]), ax) for o in itertools.permutations(prem))


tab = {r: [i + 1 for i, a in enumerate(G1) if serves(a, *RULES[r])] for r in RULES}
out(24, all(taut(a) for a in G1) and sorted(sum(tab.values(), [])) == [1, 2, 3, 4], f"formulas of group I (page 22) are tautologies; rule -> formula: {list(tab.values())}")
LAWS = [("A & B", "B & A"), ("A | B", "B | A"), ("A & (B & C)", "(A & B) & C"), ("A | (B | C)", "(A | B) | C"),
        ("A & (B | C)", "(A & B) | (A & C)"), ("A | (B & C)", "(A | B) & (A | C)"), ("A & A", "A"), ("A | A", "A")]
out(25, all(equiv(*l) for l in LAWS), f"{len(LAWS)} laws (commutative, associative, distributive, idempotent) hold")
out(26, equiv("(A & B) -> C", "A -> (B -> C)"), "importation and exportation")
ok3 = (follows(["A -> B", "A -> C"], "A -> (B & C)") and follows(["B -> A", "C -> A"], "(B | C) -> A")
       and follows(["A -> B", "A -> C", "A -> D"], "A -> (B & C & D)") and follows(["B -> A", "C -> A", "D -> A"], "(B | C | D) -> A"))
out(27, ok3, "schemata of conjunction and disjunction for two and for three members")

# ---- page 54 ----
out(28, equiv("~~A", "A") and equiv("~(A & B)", "~A | ~B") and equiv("~(A | B)", "~A & ~B"), "double negation, negated conjunction, negated disjunction")
lit = lambda s, x: ("~" if s else "") + x
opp = lambda s, x: ("" if s else "~") + x
con = [f"({lit(s,'A')} -> {lit(t,'B')}) -> ({opp(t,'B')} -> {opp(s,'A')})" for s in (0, 1) for t in (0, 1)]
out(29, len(set(con)) == 4 and all(taut(x) for x in con), f"{len(set(con))} sign patterns without double negation, all tautologies")
out(30, equiv("A <-> B", "(A -> B) & (B -> A)"), "equivalence is the two implications")
out(31, follows(["A <-> B"], "B <-> A") and follows(["A <-> B", "B <-> C"], "A <-> C"), "symmetric and transitive")
out(32, equiv("A <-> B", "~A <-> ~B"), "equivalent")
out(33, equiv("A <-> ~B", "~A <-> B"), "equivalent")
out(34, equiv("~(A <-> B)", "A <-> ~B"), "equivalent")
print(f"# {len(RES)} run, {sum(RES)} PASS, {len(RES)-sum(RES)} FAIL", file=sys.stderr)
