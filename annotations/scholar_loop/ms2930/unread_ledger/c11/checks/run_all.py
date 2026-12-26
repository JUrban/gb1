"""All checks of the ledger: one line a claim.  python -I -B checks/run_all.py"""
import itertools, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import logic
import unread as U
from unread import closure, derivable, cut, s

# ---------------------------------------------------------------- page 42: the table of pages 41 and 42
V5 = ["w", "f", "a", "b", "c"]; V4 = ["w", "f", "a", "b"]


def imp(x, y):
    return "w" if x == y or x == "f" else y


def con(x, y):
    if x == y: return x
    if x == "w": return y
    if y == "w": return x
    return "f"


def dis(x, y):
    if x == y: return x
    if x == "f": return y
    if y == "f": return x
    return "w"


def tables(vals, neg):
    P = list(itertools.product(vals, repeat=2))
    return {"not": neg, "imp": {p: imp(*p) for p in P}, "and": {p: con(*p) for p in P}, "or": {p: dis(*p) for p in P}}


NEG5 = dict(w="f", f="w", a="b", b="c", c="a")          # row 1
NEG4 = dict(w="f", f="w", a="b", b="a")                 # only to fill the table; no negation is claimed there
T5, T4 = tables(V5, NEG5), tables(V4, NEG4)
CONST = {v: v for v in V5}


def val(formula, T=T4, **v):
    return logic.matrix_value(logic.parse(formula), {**CONST, **v}, T)


def always_w(formula, vals, T):
    """None if always w, else the first assignment that gives something else (A, B, C the variables)."""
    names = [n for n in "ABC" if n in formula]
    for t in itertools.product(vals, repeat=len(names)):
        v = dict(zip(names, t))
        if val(formula, T, **v) != "w":
            return v
    return None


II3 = "(A -> B) -> ((A -> C) -> (A -> (B & C)))"
III3 = "(B -> A) -> ((C -> A) -> ((B | C) -> A))"
I_ = ["A -> (B -> A)", "(A -> (A -> B)) -> (A -> B)", "(A -> (B -> C)) -> (B -> (A -> C))",
      "(B -> C) -> ((A -> B) -> (A -> C))"]
REST = I_ + ["(A & B) -> A", "(A & B) -> B", "A -> (A | B)", "B -> (A | B)", III3]
V_ = ["(A -> B) -> (~B -> ~A)", "(A -> ~A) -> ~A", "~~A -> A"]
DIST = ["(A & (B | C)) -> ((A & B) | (A & C))", "((A | B) & (A | C)) -> (A | (B & C))"]


def L01():
    bad = [x for x in ("A -> w", "f -> A", "w -> (A | ~A)", "(A & ~A) -> f") if always_w(x, V5, T5)]
    return not bad, "the four formulas of the remark on p. 41 are always w with this negation" if not bad else str(bad)


def L02():
    bad = [x for x in REST if always_w(x, V5, T5)]
    schema = all(imp(x, con(y, z)) == "w" for x in V5 for y in V5 for z in V5 if imp(x, y) == "w" and imp(x, z) == "w")
    mp = all(y == "w" for y in V5 if imp("w", y) == "w")
    v = always_w(II3, V5, T5)
    return not bad and schema and mp and v is not None, f"I, II 1-2, III always w: {not bad}; schema and detachment keep w; II 3 not w at {v}"


def L03():
    # with V: D = ~(A -> ~B) gives A and gives B; the weak schema gives D -> A & B; A -> (B -> D)
    steps = ["~(A -> ~B) -> A", "~(A -> ~B) -> B", "A -> (B -> ~(A -> ~B))"]
    t = all(logic.taut(x) for x in steps)
    last = logic.follows(["D -> A2", "D -> B2", "B -> (C -> D)", "A2 & B2 -> E", "D -> A2 & B2"], "B -> (C -> E)")
    ii3 = logic.follows(["P -> B", "P -> C", "B -> (C -> E)"], "P -> E")
    fails = [x for x in V_ if always_w(x, V5, T5)]
    return t and last and ii3 and bool(fails), f"the three pure ->,~ steps are tautologies, II 3 follows; the table refutes {len(fails)} of 3 formulas V, as it must"


def L04():
    closed = all(g(x, y) in V4 for g in (imp, con, dis) for x in V4 for y in V4)
    bad = [x for x in DIST if always_w(x, V4, T4)]
    rest = [x for x in REST if always_w(x, V4, T4)]
    return closed and not bad and not rest, f"values w,f,a,b closed: {closed}; distributive laws always w: {not bad}; I, II 1-2, III too: {not rest}"


def L05():
    vs = [always_w(x, V5, T5) for x in DIST]
    return all(v is not None for v in vs), f"with c both distributive laws fail: {vs}"


def L06():
    v = always_w(II3, V4, T4); return v is not None, f"II 3 is not w at {v}"


def L07():
    inst = logic.subst(II3, dict(A="w", B="a", C="b"))
    page = "(w -> a) -> ((w -> b) -> (w -> (a & b)))"
    ok = inst == logic.parse(page)
    return ok, f"substitution gives the formula of the page; value {val(page)}"


def chain(parts):
    vs = [val(p) for p in parts]
    return len(set(vs)) == 1, vs


def L08():
    ok, vs = chain(["(w -> a) -> ((w -> b) -> (w -> (a & b)))", "a -> (b -> (a & b))", "a -> (b -> f)", "a -> f", "f"])
    part = val("w -> a") == "a" and val("w -> b") == "b" and val("w -> (a & b)") == val("a & b") == "f" and val("b -> f") == "f"
    return ok and part and vs[0] == "f", f"values {vs}, inner steps {part}"


def L09():
    return logic.taut(III3) and always_w(III3, V4, T4) is None and always_w(III3, V5, T5) is None, "III 3 is a tautology and always w in the table, with and without c"


def L10():
    ok = logic.subst(III3, dict(A="f", B="a", C="b")) == logic.parse("(a -> f) -> ((b -> f) -> ((a | b) -> f))")
    return ok, "substitution gives the formula of the page"


def L11():
    ok, vs = chain(["(a -> f) -> ((b -> f) -> ((a | b) -> f))", "f -> (f -> (w -> f))", "f -> (f -> f)", "f -> w", "w"])
    part = val("a -> f") == "f" and val("b -> f") == "f" and val("a | b") == "w" and val("w -> f") == "f" and val("f -> f") == "w"
    return ok and part, f"values {vs}, inner steps {part}"


def L12():
    a, b = always_w(II3, V4, T4), always_w(III3, V4, T4)
    return a is not None and b is None, f"II 3 fails at {a}, its dual III 3 never fails"


def L13():
    c = U.strict()
    return c == ["~(p & -q)"], f"of 27 formulas n(np & nq), n = nothing, -, ~, all models to 3 worlds leave {c}"


def L14():
    return logic.equiv("~(p & ~q)", "p -> q"), "same truth table as p -> q"


# ---------------------------------------------------------------- pages 43 and 44
AX = U.AX_READ + [("df", "w"), ("guvr", "s")]
# page 44: Untersaetze, Obersatz, Schlusssatz
STEPS = [([("guvr", "s")], ("uvwrfks", "s"), ("guvwrfk", "s")),
         ([("kuvw", "r")], ("guvwrfk", "s"), ("guvwfk", "s")),
         ([("abc", "u"), ("cd", "v"), ("df", "w"), ("gi", "k")], ("guvwfk", "s"), ("abcdfgi", "s")),
         ([("gh", "f")], ("abcdfgi", "s"), ("abcdghi", "s"))]


def syll(step):
    unders, ober, concl = step
    front = set(ober[0]) - {r for _, r in unders}
    if not {r for _, r in unders} <= set(ober[0]): return False
    for l, _ in unders: front |= set(l)
    return front == set(concl[0]) and ober[1] == concl[1]


def L15():
    ok = all(o[1] == c[1] for _, o, c in STEPS); return ok, "in the 4 inferences of p. 44 major and conclusion end alike"


def L16():
    ok = all(o[1] == "s" for _, o, _ in STEPS) and STEPS[-1][2] == ("abcdghi", "s")
    linked = all(STEPS[i][2] == STEPS[i + 1][1] for i in range(3))
    return ok and linked, "all 4 majors end in s like the sentence to be proved; each is the conclusion before it"


def L17():
    # forward proof: every minor abcdghi -> x, trivial or concluded before, every major an axiom
    T = set("abcdghi"); known = set(T); n = 0; ch = True
    while ch:
        ch = False
        for l, r in AX:
            if r not in known and set(l) <= known: known.add(r); n += 1; ch = True
    return "s" in known and n == 7, f"the example has such a proof: {n} inferences, every minor with the front abcdghi"


def goclenian(target, axioms, start):
    """From the trivial sentence with front `start`, one axiom as minor at a time, to a front inside the target's."""
    seen = {frozenset(start)}; todo = [frozenset(start)]
    while todo:
        F = todo.pop()
        if F <= set(target[0]): return True
        for l, r in axioms:
            if r in F and r not in l:
                G = frozenset((F - {r}) | set(l))
                if G not in seen: seen.add(G); todo.append(G)
    return False


def random_systems(k, seed=1):
    rnd = random.Random(seed); L = "abcdefg"
    for _ in range(k):
        ax = []
        for _ in range(rnd.randint(2, 6)):
            r = rnd.choice(L); l = rnd.sample([x for x in L if x != r], rnd.randint(1, 3)); ax.append(("".join(l), r))
        t = rnd.choice(L); front = "".join(rnd.sample([x for x in L if x != t], rnd.randint(1, 3)))
        yield ax, (front, t)


def L18():
    n = d = 0; bad = None
    for ax, t in random_systems(1500):
        a = derivable(t, ax); b = goclenian(t, ax, t[1]); n += 1; d += a
        if a != b: bad = (ax, t)
    return bad is None, f"1500 random systems, {d} derivable sentences: each has such a proof, no other has" if bad is None else str(bad)


def L19():
    # without accessory elements every element of the major's front must be the right side of an axiom used as minor
    R = {r for _, r in AX}; T = set("abcdghi"); found = False
    for n in range(0, 7):
        for extra in itertools.combinations(sorted(R - {"s"}), n):
            F = set(extra) | {"s"}; seen = set()
            while F <= R and frozenset(F) not in seen:
                seen.add(frozenset(F)); F = set().union(*(set(l) for l, r in AX if r in F))
                if F <= T: found = True
    return not found, "example: from all 64 trivial fronts no proof without accessory elements"


def L20():
    ok = derivable(U.TARGET, U.AX_READ); return ok, f"front abcdghi yields only {''.join(sorted(closure('abcdghi', U.AX_READ)))}"


def L21():
    w, z = U.row17_w_family(), U.row17_s_family()
    ok = "df" in w and any(set(x) == set("guvr") for x in z) and U.right_sides() == ["s", "w"] and derivable(U.TARGET, AX)
    return ok, f"needed: Y -> w and Z -> s; {len(w)} Y and {len(z)} Z fit the sums of p. 44, rows 2 and 11 of p. 44 leave one each"


def L22():
    need = [a for a in AX if not derivable(U.TARGET, [b for b in AX if b != a])]
    return derivable(U.TARGET, AX), f"derivable; {len(need)} of 7 axioms indispensable"


def L23():
    return s(r for _, r in AX) == s("uvwrfks") and "s" in "uvwrfks", "the front of row 21 is exactly the set of the 7 right sides; the sentence is trivial"


def L24():
    return U.row22() == s("abcdghi"), f"letters no axiom yields: {U.row22()}"


def L25(): return syll(STEPS[0]), "front " + s(STEPS[0][2][0])
def L26(): return syll(STEPS[1]), "front " + s(STEPS[1][2][0])
def L27(): return syll(STEPS[2]), "front " + s(STEPS[2][2][0])
def L28(): return syll(STEPS[3]), "front " + s(STEPS[3][2][0])


def L29():
    used = [u for un, _, _ in STEPS for u in un]
    return sorted(used) == sorted(AX), f"{len(used)} minors, each of the 7 axioms once"


def L30():
    a = logic.follows(["A -> B", "B -> C"], "A -> C")
    b = logic.valid_upto("(all x. (A(x) -> B(x))) & (all x. (B(x) -> C(x))) -> (all x. (A(x) -> C(x)))", 3)
    return a and b is None, "follows; as sentences on predicates no countermodel up to 3"


def L31():
    ok = logic.follows(["A -> B"], "~(~B -> ~A)")
    return ok, "with the long bar as negation: refuted at A -> B true, " + ("" if ok else str(logic.counter("(A -> B) -> ~(~B -> ~A)")))


def L32():
    b = logic.valid_upto("(all x. (A(x) -> B(x))) -> (all x. (~B(x) -> ~A(x)))", 3)
    return logic.follows(["A -> B"], "~B -> ~A") and b is None, "with the long bar as the line of inference it follows; no countermodel up to 3"


def L33():
    ok = logic.follows(["A -> B"], "(A & C) -> (B & C)")
    b = logic.valid_upto("(all x. (A(x) -> B(x))) -> (all x. (A(x) & C(x) -> B(x) & C(x)))", 3)
    first = logic.follows(["A -> B"], "B -> C")
    return ok and b is None, f"follows from the formula above the line; the candidate computed first (B -> C) follows: {first}"


# ---------------------------------------------------------------- page 46
def L34():
    return logic.valid_upto("(ex x. A(x)) <-> ~(all x. ~A(x))", 4) is None, "no countermodel up to 4 (one predicate: 2 suffice)"


def L35():
    return logic.valid_upto("(ex x. ~A(x)) <-> ~(all x. A(x))", 4) is None, "no countermodel up to 4 (one predicate: 2 suffice)"


def L36():
    return logic.valid_upto("(all x. (A(x) -> B(x))) & (ex x. A(x)) -> (ex x. B(x))", 4) is None, "no countermodel up to 4 (two predicates: 4 suffice)"


FORM = {"a": "(all x. (A(x) -> B(x)))", "e": "(all x. (A(x) -> ~B(x)))", "i": "(ex x. (A(x) & B(x)))", "o": "(ex x. (A(x) & ~B(x)))"}


def L37():
    # general = closed under shrinking the domain; particular = closed under enlarging it (domains of 1 to 3 elements)
    def val_(k, dom):       # dom: tuple of (A, B) pairs
        return {"a": all(not a or b for a, b in dom), "e": all(not a or not b for a, b in dom),
                "i": any(a and b for a, b in dom), "o": any(a and not b for a, b in dom)}[k]
    cells = list(itertools.product((0, 1), repeat=2)); gen, par = set("aeio"), set("aeio")
    for n in (2, 3):
        for dom in itertools.product(cells, repeat=n):
            for k in "aeio":
                if val_(k, dom) and not val_(k, dom[1:]): gen.discard(k)
                if val_(k, dom[1:]) and not val_(k, dom): par.discard(k)
    return gen == set("ae") and par == set("io"), f"general: {sorted(gen)}, particular: {sorted(par)}"


def L38():
    a = logic.valid_upto(f"{FORM['a']} <-> ~{FORM['o']}", 4); e = logic.valid_upto(f"{FORM['e']} <-> ~{FORM['i']}", 4)
    return a is None and e is None, "the diagonals of the square contradict each other, no countermodel up to 4 (suffices)"


# syllogisms: complete decision, a structure is the set of inhabited types (S, M, P)
TYPES = list(itertools.product((0, 1), repeat=3)); IX = dict(S=0, M=1, P=2)
STRUCT = [[t for t, b in zip(TYPES, bits) if b] for bits in itertools.product((0, 1), repeat=8)]


def cat(k, x, y, D):
    i, j = IX[x], IX[y]
    if k == "a": return all(t[j] for t in D if t[i])
    if k == "e": return not any(t[i] and t[j] for t in D)
    if k == "i": return any(t[i] and t[j] for t in D)
    return any(t[i] and not t[j] for t in D)


FIG = {1: ("MP", "SM"), 2: ("PM", "SM"), 3: ("MP", "MS"), 4: ("PM", "MS")}       # rows 24 and 25


def valid(mood, fig, existential=False):
    p, q = FIG[fig]
    for D in STRUCT:
        if existential and not all(any(t[i] for t in D) for i in range(3)): continue
        if cat(mood[0], *p, D) and cat(mood[1], *q, D) and not cat(mood[2], "S", "P", D): return False
    return True


NAMES = {1: "barbara celarent darii ferio", 2: "cesare camestres festino baroco",
         3: "darapti disamis datisi felapton bocardo feriso", 4: "bamalip camenes dimatis fesapo fresison"}
PAPER = {1: "barb cel dar ferio", 2: "ces camest fest bar", 3: "darap disa datisi fel boc feriso",
         4: "bamal camenes dim fesap fresison"}


def mood(name): return "".join(ch for ch in name if ch in "aeio")[:3]


def L39():
    n = 0; bad = []
    for f in NAMES:
        for full, ab in zip(NAMES[f].split(), PAPER[f].split()):
            n += 1
            if not (full.startswith(ab) and valid(mood(full), f, True)): bad.append(full)
    return n == 19 and not bad, f"{n} names in 4 rows (4, 4, 6, 5), each valid in its figure if S, M, P are not empty"


def L40():
    odd = sorted(x for f in NAMES for x in NAMES[f].split() if not valid(mood(x), f))
    return odd == sorted("darapti felapton bamalip fesapo".split()), f"invalid when classes may be empty: {odd}"


def L41():
    M = ["".join(m) for m in itertools.product("aeio", repeat=3)]
    a = {(m, f) for m in M for f in FIG if valid(m, f)}; b = {(m, f) for m in M for f in FIG if valid(m, f, True)}
    names = {(mood(x), f) for f in NAMES for x in NAMES[f].split()}
    weak = b - names
    return len(a) == 15 and a <= names and all(m[2] in "io" for m, _ in weak), f"of 256: {len(a)} valid, all among the names; {len(b)} with classes not empty, the {len(weak)} left out are weakened moods"


def L42():
    want = {(p, q) for p in ("MP", "PM") for q in ("SM", "MS")}
    return set(FIG.values()) == want and len(FIG) == 4, "the four pairs of premises are all arrangements of M with P and M with S"


if __name__ == "__main__":
    for i in range(1, 43):
        ok, what = globals()[f"L{i:02d}"]()
        print(f"L{i:02d}\t{'PASS' if ok else 'FAIL'}\t{what}")
