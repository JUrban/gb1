"""All checks for pages 30-33.  Run in the folder: python -I -B checks/run_all.py"""
import itertools, os, sys
from fractions import Fraction as Q
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import taut, equiv, subst, parse, matrix_taut, follows, valid_upto, instance_of
R = []
def out(k, ok, txt): R.append((k, "PASS" if ok else "FAIL", txt))

# ---------- page 30: valuations ----------
I_NO = ["A -> (B -> A)", "(A -> B) -> ((B -> C) -> (A -> C))", "(A -> (B -> C)) -> (B -> (A -> C))"]
CONTR = "(A -> (A -> B)) -> (A -> B)"
II = ["A & B -> A", "A & B -> B", "(A -> B) -> ((A -> C) -> (A -> B & C))"]
III = ["A -> A | B", "B -> A | B", "(B -> A) -> ((C -> A) -> (B | C -> A))"]
IV = ["(A <-> B) -> (A -> B)", "(A <-> B) -> (B -> A)", "(A -> B) -> ((B -> A) -> (A <-> B))"]
def ev(f, v, T):
    k = f[0]
    return v[f[1]] if k == "var" else T[k](*(ev(x, v, T) for x in f[1:]))
def names(f): return {f[1]} if f[0] == "var" else set().union(*(names(x) for x in f[1:]))
def always(s, vals, T, d):
    f = parse(s); n = sorted(names(f))
    return all(ev(f, dict(zip(n, c)), T) == d for c in itertools.product(vals, repeat=len(n)))
P29 = {"imp": lambda a, b: max(b - a, 0), "and": max, "or": min, "iff": lambda a, b: abs(a - b)}
def separates(vals):
    """closed under the operations, all remaining axioms constantly 0, detachment safe, contraction not constantly 0"""
    if any(P29[k](a, b) not in vals for k in P29 for a in vals for b in vals): return False
    mp = all(not (a == 0 and P29["imp"](a, b) == 0) or b == 0 for a in vals for b in vals)
    return mp and all(always(s, vals, P29, 0) for s in I_NO + II + III + IV) and not always(CONTR, vals, P29, 0)
out("L01", separates([Q(0), Q(1, 2), Q(1)]), "{0,1/2,1}: closed, I (without contraction), II, III, IV constantly 0, contraction takes 1/2")
grid = sorted({Q(p, q) for q in range(2, 13) for p in range(1, q)})
good = [str(a) for a in grid if separates([Q(0), a, Q(1)])]
out("L02", good == ["1/2"] and not separates([Q(0), Q(1)]), f"third values a in (0,1), denominators to 12, for which 0,a,1 separate: {good}; two values 0,1 do not separate")
def chain(n):
    T = {"imp": lambda a, b: n if a <= b else b, "and": min, "or": max}
    T["iff"] = lambda a, b: T["and"](T["imp"](a, b), T["imp"](b, a)); return T
def pigeon(n, eq):   # n+1 letters: some two of them equivalent
    return " | ".join("(" + eq.format(a=f"p{i}", b=f"p{j}") + ")" for i in range(n + 1) for j in range(i + 1, n + 1))
ok = True
for n in range(2, 5):
    T = chain(n); V = list(range(n + 1))      # n+1 values, best = n
    ok &= all(always(s, V, T, n) for s in I_NO + [CONTR] + II + III + IV)
    for eq in ("{a} <-> {b}", "({a} -> {b}) & ({b} -> {a})"):
        s = pigeon(n, eq); f = parse(s)
        ok &= ev(f, {f"p{i}": i for i in range(n + 1)}, T) != n                 # not derivable from I-IV
        for i in range(n + 1):                                                  # identify two letters: derivable, since X~X is a member
            for j in range(i + 1, n + 1):
                a, b = f"p{i}", f"p{j}"; ok &= f"({eq.format(a=a, b=a)})" in "(" + pigeon(n, eq).replace(b, a) + ")"
out("L03", ok, "for n=2..4 values: a disjunction in n+1 letters that every n-valued valuation fitting I-IV (or I-III) must accept, refuted by a chain of n+1 values that satisfies I-IV")

# ---------- page 30: adding a non-derivable formula ----------
lits = ["A", "~A", "B", "~B"]
clauses = [c for r in range(1, 5) for c in itertools.combinations(lits, r)]
opp = lambda c: any("~" + x in c for x in c)
def txt(cl): return " & ".join("(" + " | ".join(c) + ")" for c in cl)
bad = tried = 0
for r in (1, 2, 3):
    for cl in itertools.combinations(clauses, r):
        if not taut(txt(cl)):
            tried += 1; bad += all(opp(c) for c in cl)
out("L04", bad == 0, f"{tried} non-identical conjunctive normal forms in A,B with up to 3 members: each has a member without opposite terms ({bad} exceptions)")
f1 = "~(A -> B)"; N1 = "A & ~B"
out("L05", taut(f"({f1}) <-> ({N1})") and taut(f"(({f1}) <-> ({N1})) -> (({f1}) -> ({N1}))") and taut("(F <-> N) -> (F -> N)"), "(F~N)->(F->N) is identical, so F->N comes from F~N and N from F")
def members(f): return members(f[1]) + members(f[2]) if f[0] == "and" else [f]
isdisj = lambda f: isdisj(f[1]) and isdisj(f[2]) if f[0] == "or" else f[0] == "var" or (f[0] == "not" and f[1][0] == "var")
out("L06", all(isdisj(m) for m in members(parse(f1))), "members 'of F' for F = ~(A->B): F is no conjunction of disjunctions, it has no members to choose from")
out("L07", all(isdisj(m) for m in members(parse(N1))) and all(taut(f"(F <-> ({x} & {y})) -> (F -> {z})") for x, y, z in (("K", "L", "K"), ("K", "L", "L"))), "members of N: each follows from N, hence from F")
D = "A | ~B | C | E"; S = {"B": "~A", "C": "A", "E": "A"}
from logic import show
out("L08", not taut(D) and not opp(("A", "~B", "C", "E")), "A v ~B v C v E: no opposite terms, not identical")
READ = "A | ~~A | A | A"
out("L09", show(subst(D, S)) == show(READ), "substitution ~A/B, A/C, A/E gives A v ~~A v A v A, sign for sign (single result)")
out("L10", taut(f"({READ}) -> A") and equiv(READ, "A"), "(A v ~~A v A v A) -> A identical")
allc = [c for r in range(1, 4) for vs in itertools.combinations("BCD", r) for c in itertools.product(*[(v, "~" + v) for v in vs])]
okc = all(equiv(show(subst(" | ".join(c), {x[-1]: ("~A" if x[0] == "~" else "A") for x in c})), "A") for c in allc)
out("L11", okc, f"{len(allc)} disjunctions without opposite terms: the same substitution always gives a formula equivalent to A; A by substitution gives every formula")

# ---------- pages 31-33: Hertz sentences  X -> y,  X a set ----------
def sq(s): l, r = s.split(">"); return (frozenset(l), r)
def st(s): return "".join(sorted(s[0])) + ">" + s[1]
triv = lambda s: s[1] in s[0]
def syll(minors, major):
    """each lower sentence must deliver an element of the upper antecedent; that element is replaced"""
    minors = [sq(m) if isinstance(m, str) else m for m in minors]; major = sq(major) if isinstance(major, str) else major
    if any(m[1] not in major[0] for m in minors): return None
    ant = major[0] - {m[1] for m in minors}
    for m in minors: ant |= m[0]
    return (frozenset(ant), major[1])
def direct(p, c): return p[1] == c[1] and p[0] <= c[0]
def form(s): s = sq(s) if isinstance(s, str) else s; return "(" + " & ".join(sorted(s[0])) + " -> " + s[1] + ")"
def step(minors, major, concl):
    return syll(minors, major) == sq(concl) and follows([form(m) for m in minors] + [form(major)], form(concl))
acc = lambda minors, major: sq(major)[0] - {sq(m)[1] for m in minors}
out("L12", step(["a>b"], "b>c", "a>c"), "a->b, b->c give a->c")

# closed systems of sentences x->y, x and y different (x->x counted as empty), all on n elements
def analyse(n, refl=False):
    prs = [(i, j) for i in range(n) for j in range(n) if refl or i != j]; ix = {p: k for k, p in enumerate(prs)}
    def close(m):
        s = {prs[k] for k in range(len(prs)) if m >> k & 1}
        while True:
            t = {(a, d) for a, b in s for c, d in s if b == c and (refl or a != d)} - s
            if not t: return sum(1 << ix[p] for p in s)
            s |= t
    cl = [close(m) for m in range(1 << len(prs))]; res = []
    base = {}
    for m, c in enumerate(cl):
        if all(cl[m & ~(1 << k)] != c for k in range(len(prs)) if m >> k & 1): base[c] = base.get(c, 0) + 1
    for m, c in enumerate(cl):
        if m != c: continue
        s = {prs[k] for k in range(len(prs)) if m >> k & 1}
        cls = [frozenset(j for j in range(n) if j == i or ((i, j) in s and (j, i) in s)) for i in range(n)]
        big = max(map(len, cls)); two = [c2 for c2 in set(cls) if len(c2) == 2]
        linked = any((a in c2) != (b in c2) for c2 in two for a, b in s)
        res.append((base[c], big, linked))
    return res
A = {n: analyse(n) for n in (2, 3, 4)}; allA = [r for n in A for r in A[n]]
e1 = [r for r in allA if (r[0] > 1) != (r[1] >= 2)]
out("L13", not e1, f"{len(allA)} closed systems on 2-4 elements: {len(e1)} exceptions to (several independent axiom systems iff a cycle, n>=2); all are a cycle a<->b without link to other elements (one axiom system): {all(r[1]==2 and not r[2] for r in e1)}")
AR = [r for n in (2, 3) for r in analyse(n, True)]
out("L14", all(r[1] >= 2 for r in allA + AR if r[0] > 1), "necessity: every closed system on 2-4 elements with several independent axiom systems contains a cycle (n>=2); same on 2-3 elements with x->x counted as a sentence")
out("L15", all(r[0] > 1 for r in allA + AR if r[1] >= 3), "sufficiency for cycles of three or more elements")
out("L16", all((r[0] > 1) == (r[1] >= 3 or r[2]) for r in allA + AR), "exact condition: a cycle of 3 or more, or a two-cycle with a sentence joining it to a further element")
out("L17", all(triv(sq(s)) and taut(form(s)) for s in ("ab>a", "abc>b")), "ab->a, abc->b: right side among the left, identical")
def inference_needed(p, c): return direct(sq(p), sq(c)) and follows([form(p)], form(c)) and not triv(sq(c))
out("L18", inference_needed("ab>c", "abc>c"), "ab->c / abc->c : the conclusion abc->c is itself a trivial sentence, no premise is needed")
out("L19", inference_needed("ab>c", "abd>c"), "ab->c / abd->c : a real conclusion, not trivial")
out("L20", step(["ab>r", "bcd>s", "ref>t"], "rstu>v", "abcdrefu>v"), "syllogism with r,s,t replaced: abcdefru->v")
out("L21", acc(["ab>r", "bcd>s", "ref>t"], "rstu>v") == {"u"}, "elements of the upper sentence not replaced: u alone")
out("L22", len("ab" + "bcd" + "ref" + "u") - len(syll(["ab>r", "bcd>s", "ref>t"], "rstu>v")[0]) == 1 and "abbcdrefu".count("b") == 2, "ab,bcd,ref,u written out has b twice, nothing else twice; the set has one element fewer")
out("L23", all(syll([f"{x}>{y}"], f"{y}>{z}") == sq(f"{x}>{z}") for x, y, z in itertools.permutations("abcd", 3)), "with one lower sentence and one-element complexes the figure is the chain rule")
out("L24", step(["ab>r"], "ref>t", "abef>t"), "ab->r, ref->t give abef->t")
c1, c2 = sq("abcdefu>v"), sq("abcdrefu>v")
out("L25", step(["abef>t", "bcd>s", "ab>r"], "rstu>v", "abcdefu>v"), "with rstu->v the second figure gives abcdefu->v")
out("L26", direct(c1, c2) and not direct(c2, c1) and not follows([form(c2)], form(c1)) and "r" not in c1[0], "abcdefu->v gives abcdefru->v and not conversely; r gone from the left")
subsets = lambda s, lo=0: [frozenset(c) for k in range(lo, len(s) + 1) for c in itertools.combinations(sorted(s), k)]
mins = ["abef>t", "bcd>s", "ab>r"]
cand = [st((x, "v")) for x in subsets("abcdefrstu") if syll(mins, (x, "v")) == c1]
own = [c for c in cand if not set(c[:-2]) & set("abcdef")]
out("L27", own == ["rstu>v"], f"upper sentences X->v that carry the step: {len(cand)}, all r,s,t,u plus part of a-f; with u the only accessory element (as said on this page) one: {own}")
cand = [st((x, y)) for x in subsets("abcd", 1) for y in "abcd" if syll(["abd>a", "abd>b"], (x, y)) == sq("abd>c") and direct((x, y), sq("abd>c")) and not triv((x, y))]
nec = [c for c in cand if not acc(["abd>a", "abd>b"], c)]
out("L28", nec == ["ab>c"], f"non-trivial sentences that give abd->c directly and stand as upper sentence over abd->a, abd->b: {cand}; without accessory element {nec}")
out("L29", step(["abd>a", "abd>b"], "ab>c", "abd>c") and triv(sq("abd>a")) and triv(sq("abd>b")), "abd->a, abd->b (trivial), ab->c give abd->c by the syllogism")
n = 0; ok = True
for y in subsets("abcd", 1):
    for x in subsets(y, 1):
        for e in "abcde":
            n += 1; ok &= syll([(y, i) for i in x], (x, e)) == (y, e)
out("L30", ok, f"all {n} direct inferences X->e / Y->e with X in Y in {{a,b,c,d}}: each is a syllogism with the trivial lower sentences Y->x")
m1, m2 = ["ab>u", "cd>v"], ["ab>u", "cd>v", "pq>p", "pq>q"]
out("L31", step(m1, "pquv>w", "abcdpq>w"), "ab->u, cd->v, pquv->w give abcdpq->w")
out("L32", step(m2, "pquv>w", "abcdpq>w") and triv(sq("pq>p")) and triv(sq("pq>q")), "with pq->p, pq->q added the same conclusion")
cand = [st((x, y)) for x in subsets("abcdpq", 1) for y in "uv" if syll([(x, y), sq("cd>v")], sq("pquv>w")) == sq("abcdpq>w")]
small = [c for c in cand if not set(c[:-2]) & set("cdpq")]
out("L33", small == ["ab>u"], f"first sentence X->y that carries the step: {len(cand)}; sharing no letter with the other premises {small}, which is what row 7 repeats")
k1, k2 = acc(m1, "pquv>w"), acc(m2, "pquv>w")
more, avoid = len(k2) > len(k1), len(k2) == 0
out("L34", more, f"accessory elements before {sorted(k1)}, after {sorted(k2)}: does the example increase them?")
out("L35", avoid, f"accessory elements before {sorted(k1)}, after {sorted(k2)}: does the example avoid them?")
out("L36", step(["ab>r", "bc>s"], "rs>r", "abc>r") and triv(sq("rs>r")), "ab->r, bc->s, rs->r (trivial) give abc->r")
out("L37", step(["abc>a", "abc>b"], "ab>r", "abc>r"), "abc->a, abc->b, ab->r give abc->r")
t1 = [m for m in ("rs>r",) if triv(sq(m))]; t2 = [m for m in ("ab>r",) if triv(sq(m))]   # upper sentences of the two figures
out("L38", len(t2) == 0 < len(t1), f"trivial upper sentences: {len(t1)} in the first figure, {len(t2)} in the second: does the example avoid them?")
out("L39", len(t2) > len(t1), f"trivial upper sentences: {len(t1)} in the first figure, {len(t2)} in the second: does the example increase them?")
# general: a syllogism with trivial upper sentence X->x is a direct inference or trivial
ok = True; n = 0
for x in subsets("rst", 1):
    for y in x:
        for k in subsets(x, 1):
            for ants in itertools.product(subsets("abr", 1), repeat=len(k)):
                ms = list(zip(ants, sorted(k))); c = syll(ms, (x, y)); n += 1
                ok &= triv(c) or any(direct(m, c) for m in ms)
out("L40", ok, f"{n} syllogisms with a trivial upper sentence: conclusion always trivial or a direct inference from a lower sentence")
concl = sq("abc>r")
out("L41", sq("ab>r") == concl, "the sentence said to be trivial too, and so in no need of derivation, is the one derived in the figure (abc->r): is it ab->r?")
out("L42", sq("abc>r") == concl and all(triv((x | {"c"}, e)) for x in subsets("abr", 1) for e in "abr" if triv((x, e))), "abc->r is the sentence derived; whenever X->e is trivial, X,c->e is")
ok = True
for x in subsets("abc", 1):
    for r in subsets("rst", 1): ok &= syll([(x, i) for i in r], (r, "w")) == (x, "w")
out("L43", ok, "lower sentences all with the same left side X, delivering the whole of R: X->R, R->w give X->w, the form of the chain rule")
out("L44", instance_of(READ, D) is not None, "A v ~~A v A v A is an instance of A v ~B v C v E")
if __name__ == "__main__":
    for r in R: print("\t".join(r))
