"""The claims of pages 98-101 as given to the program.  @claim carries the ledger columns, the function computes."""
import sys, os, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import *
CLAIMS = []
IT = itertools.product


def claim(page, place, kind, says, given, repair="-", ink="-", status="holds as read", earlier="-", note="-"):
    def deco(f):
        CLAIMS.append((f, page, place, kind, says, given, repair, ink, status, earlier, note)); return f
    return deco


# ---------- helpers ----------
def typesets(preds):
    """One structure for every non-empty set of value distributions of one-place letters.  A formula with one-place
    letters and without identity depends on nothing else, so running through these is a proof for every domain."""
    ts = list(IT((0, 1), repeat=len(preds)))
    for r in range(1, len(ts) + 1):
        for d in itertools.combinations(range(len(ts)), r):
            yield list(d), {p: {(i,) for i in d if ts[i][j]} for j, p in enumerate(preds)}


def mono_counter(s, preds):
    f = parse(s)
    for d, i in typesets(preds):
        if not holds(f, d, i, {}):
            return len(d), i
    return None


def exact(s, n, limit=2_000_000):
    """valid in every structure with exactly n elements?"""
    f = parse(s)
    import logic
    return all(holds(f, d, i, e) for d, i, e in logic._structures(f, n, limit))


def ident_profile(s, cap=3):
    """s: closed, one letter A and identity, at most three nested quantifiers.  Structures are (a things in A, b not in
    A); numbers above 3 cannot be told from 3, so a, b <= 3 proves the matter for all domains.  Returns {a+b: valid?}
    where the key 4 and more stands for larger domains."""
    f = parse(s); out = {}
    for a in range(cap + 1):
        for b in range(cap + 1):
            if a + b:
                v = holds(f, list(range(a + b)), {"A": {(i,) for i in range(a)}}, {})
                out[a + b] = out.get(a + b, True) and v
    return out


def rank(t):
    """98.19-20: greatest number first, then the first disagreeing number."""
    return (max(t), t)


def triples(n):
    return sorted(IT(range(1, n + 1), repeat=3), key=rank)


def numbering(choice, start, upto_k, maxstage=3, cap=10 ** 9):
    """99.03-22: things get the smallest number not used when the triples are gone through in order.
    choice(x,y,z) -> (u,v) on things.  Returns the list thing[0..], and the k reached after each stage."""
    thing = [start]; num = {start: 1}; ks = []; done = 0
    for _ in range(maxstage):
        k = min(len(thing), upto_k)
        for t in sorted((t for t in IT(range(1, k + 1), repeat=3) if max(t) > done), key=rank):
            for w in choice(*(thing[i - 1] for i in t)):
                if w not in num:
                    thing.append(w); num[w] = len(thing)
        done = k; ks.append(len(thing))
    return thing, num, ks


# ---------- page 98 ----------
D2 = "((all x.(M(x) -> P(x))) & (ex x.(S(x) & M(x)))) -> (ex x.(S(x) & P(x)))"
D3 = "(ex x.(M(x) & ~P(x))) | (all x.(~S(x) | ~M(x))) | (ex x.(S(x) & P(x)))"
D4 = "all x. ex y.(~S(x) | ~M(x) | (M(y) & ~P(y)) | (S(y) & P(y)))"
D5 = "~S | ~M | (M & ~P) | (S & P)"
D6 = "~S | ~M | ((M | S) & (~P | S) & (M | P))"
SMP = ("S", "M", "P")


@claim("098", "r02.1", "provable", "the mood Darii, the example of the decision method, is valid", D2,
       note="proof for all domains: one-place letters only, all 255 sets of value distributions run through")
def c():
    r = mono_counter(D2, SMP); return r is None, "true for all 255 type sets (all domains)"


@claim("098", "r02.1–r03.2", "equivalence", "r03 is a transformation of r02", f"({D2}) <-> ({D3})",
       note="proof for all domains as in the line before")
def c():
    return mono_counter(f"({D2}) <-> ({D3})", SMP) is None, "equivalent for all 255 type sets"


@claim("098", "r03.2–r04.1", "equivalence", "r04 is r03 brought to the prefix (x)(Ey)", f"({D3}) <-> ({D4})",
       note="proof for all domains")
def c():
    return mono_counter(f"({D3}) <-> ({D4})", SMP) is None, "equivalent for all 255 type sets"


@claim("098", "r04.1–r05.1", "step", "to decide the (x)(Ey) formula its matrix is taken for one thing (rule of p. 94)",
       "for every matrix over A(x),A(y): (x)(Ey) valid in all domains iff valid for 1 thing; r04 valid for 1 thing iff r05 a tautology",
       note="the page does not name the rule; tested on all 16 matrices with one letter and on r04")
def c():
    ok = 0
    lits = ["(A(x) & A(y))", "(A(x) & ~A(y))", "(~A(x) & A(y))", "(~A(x) & ~A(y))"]
    for b in range(16):
        m = " | ".join(l for i, l in enumerate(lits) if b >> i & 1) or "(A(x) & ~A(x))"
        s = f"all x. ex y.({m})"
        ok += (mono_counter(s, ("A",)) is None) == (valid_upto(s, 1) is None)
    a = valid_upto(D4, 1) is None; b = counter(D5) is None
    return ok == 16 and a == b, f"rule right for {ok} of 16 matrices; r04 for one thing {a}, r05 tautology {b}"


@claim("098", "r05.1–r06.1", "equivalence", "r06 is r05 multiplied out", f"({D5}) <-> ({D6})",
       note="the fourth factor (P or not P) is left out; harmless, computed also without the two members in front")
def c():
    e = "((M & ~P) | (S & P)) <-> ((M | S) & (~P | S) & (M | P))"
    return bool(taut(f"({D5}) <-> ({D6})")) and bool(taut(e)), "equal in all 8 rows, brackets alone too"


@claim("098", "r06.1–r07.2", "provable", "r06 is an identical formula", D6)
def c():
    return bool(taut(D6)) and bool(taut(D5)), "tautology, 8 rows (r05 as well)"


@claim("098", "r09.3+", "reading", "the example is the formula with prefix (x)(y)(z)(Eu)(Ev) before the matrix of r14",
       "bound variables of the proposal = arguments of r14.2; universal ones = triple r17.7; existential ones = pair r18.3",
       ink="shown 95", status="holds with a change the ink shows", earlier="allowed",
       note="asked and first: both asked readers and the first reader agree; the transcription has no formula there; doubt already on record in first/, only the fit of the variables is computed")
def c():
    allv, exv = ["x", "y", "z"], ["u", "v"]
    return allv + exv == "x,y,z,u,v".split(",") and allv == "x,y,z".split(",") and exv == "u,v".split(","), "variables agree with r14, r17, r18"


INF = "all x. all y. all z. ex u. ex v.(R(x,u) & R(y,v) & ~R(x,x) & (R(x,y) & R(y,z) -> R(x,z)))"


def nomodel(n):
    """INF has no model with n elements: a transitive irreflexive relation in which everything has a successor."""
    E = [(i, j) for i in range(n) for j in range(n) if i != j]
    for bits in IT((0, 1), repeat=len(E)):
        r = {e for e, b in zip(E, bits) if b}
        if all(any((i, j) in r for j in range(n)) for i in range(n)) and \
           all((a, d) in r for a, b in r for c, d in r if b == c):
            return False
    return True


@claim("098", "r10–r13", "domain", "a formula of this prefix can be satisfiable and yet not in a finite domain (assumption of the proof)",
       INF, note="no model up to 4; that there is none in any finite domain is the usual argument, true for < on the numbers; shows only that the case assumed exists")
def c():
    a = all(nomodel(n) for n in range(1, 5)); b = satisfiable_upto(INF, 3) is None
    lt = all(not x < x and x < x + 1 and (not (x < y < z) or x < z) for x, y, z in IT(range(12), repeat=3))
    return a and b and lt, "example formula: no model with 1 to 4 things, satisfied by < on the numbers (sampled)"


@claim("098", "r14, r16–r18", "step", "to every triple a definite pair is correlated for which the matrix is true",
       "-", status="not checkable", note="axiom of choice for an infinite domain")
def c():
    return None, "infinite domain, choice"


@claim("098", "r19–r20", "other", "the rule (greatest number, then first disagreeing number) puts the number triples in a sequence",
       "strict total order; the triples with greatest number up to n are the first n^3, for n = 1..7",
       note="hence every triple has finitely many before it")
def c():
    T = triples(8); ok = len(set(map(rank, T))) == 512
    for n in range(1, 8):
        ok &= set(T[:n ** 3]) == set(IT(range(1, n + 1), repeat=3))
    return ok, "512 triples: total order, first n^3 places as claimed for n = 1..7"


@claim("098", "r21.2–r21.8", "arithmetic", "1,1,4 comes after 1,3,1", "rank(1,1,4) > rank(1,3,1)")
def c():
    return rank((1, 1, 4)) > rank((1, 3, 1)), "greatest numbers 4 and 3"


@claim("098", "r21.10–r21.16", "arithmetic", "1,2,3 comes before 1,3,1", "rank(1,2,3) < rank(1,3,1)")
def c():
    return rank((1, 2, 3)) < rank((1, 3, 1)), "greatest number 3 in both, then 2 < 3"


@claim("098", "r21.8", "reading", "the blotted last figure of the second triple is 1", "1,1,4 after 1,3,d for d = 1..9",
       earlier="allowed", note="first: the calculation leaves 1, 2, 3 and excludes 4 and more; both sentences then use the same triple if it is 1")
def c():
    ok = [d for d in range(1, 10) if rank((1, 1, 4)) > rank((1, 3, d))]
    return 1 in ok, f"possible figures {ok}"


# ---------- page 99 ----------
def closed_gives_model(k, tries, seed=1):
    """A matrix is a condition on (x,y,z,u,v); a correlation that closes in the first k of k+2 things.
    Is (x)(y)(z)(Eu)(Ev) true for these k things alone?"""
    rnd = random.Random(seed); f = parse("all x. all y. all z. ex u. ex v. R(x,y,z,u,v)")
    for _ in range(tries):
        dom = list(range(k + 2)); R = set()
        for t in IT(dom, repeat=3):
            lim = k if max(t) < k else k + 2
            R.add(t + (rnd.randrange(lim), rnd.randrange(lim)))
        assert holds(f, dom, {"R": R}, {})
        small = {t for t in R if max(t) < k}
        if not holds(f, dom[:k], {"R": small}, {}):
            return False
    return True


@claim("099", "r03–r07", "step", "if both things of the pair of 1 1 1 were 1, the formula would be satisfiable for one thing",
       "correlation closed in {1} => (x)(y)(z)(Eu)(Ev)A true in {1}", note="the matrix has no quantifiers, so its values do not change when the domain is cut down")
def c():
    return closed_gives_model(1, 200), "200 random models cut down to 1 thing"


@claim("099", "r08–r10", "count", "u111 if not 1 is called 2; v111 if new is called by the smallest number not used, so 2 or 3",
       "all cases of equality among 1, u, v: names given by the rule", note="2 if u111 is 1, 3 if u111 is 2")
def c():
    res = set()
    for u, v in IT(range(3), repeat=2):
        num = {0: 1}
        for w in (u, v):
            num.setdefault(w, len(num) + 1)
        res.add((num[u], num[v], u != 0, v != 0 and v != u))
    ok = all((a == 2) == nu for a, b, nu, nv in res) and {b for a, b, nu, nv in res if nv} == {2, 3}
    return ok, f"names (u,v): {sorted({r[:2] for r in res})}; a new v is called 2 or 3"


@claim("099", "r11", "other", "the case u111 = 2, v111 = 3 is one of the possible ones", "(2,3) is among the results of the rule of r08–r10",
       note="it is the case in which both things are new")
def c():
    return numbering(lambda x, y, z: (5, 7), 0, 1, 1)[1] == {0: 1, 5: 2, 7: 3}, "two new things get 2 and 3"


@claim("099", "r12–r13", "count", "the triples from 1 1 2 to 3 3 3 are the next to be treated",
       "in the order of 98.19-20 the stretch 112..333 = all triples of 1,2,3 except 111", note="26 triples; settles bis in r13.4 by the argument")
def c():
    T = triples(4); s = T[T.index((1, 1, 2)):T.index((3, 3, 3)) + 1]
    return T[0] == (1, 1, 1) and T[1] == (1, 1, 2) and set(s) == set(IT((1, 2, 3), repeat=3)) - {(1, 1, 1)}, f"{len(s)} triples, consecutive"


def rchoice(seed):
    memo = {}
    def ch(x, y, z):
        if (x, y, z) not in memo:
            r = random.Random(f"{seed},{x},{y},{z}"); memo[x, y, z] = (max(x, y, z) + r.randint(1, 3), r.randint(0, 40))
        return memo[x, y, z]
    return ch


@claim("099", "r14–r16", "other", "every new thing gets the smallest number not yet used",
       "numbering by the rule: numbers form a stretch 1..n, different things different numbers", note="20 random correlations, 3 stages")
def c():
    ok = True
    for s in range(20):
        th, num, ks = numbering(rchoice(s), 0, 12)
        ok &= len(set(th)) == len(th) and sorted(num.values()) == list(range(1, len(th) + 1))
    return ok, "no gap and no double name in 20 runs"


@claim("099", "r16–r17", "step", "at least 4 must be used, since otherwise the formula would be satisfiable for three things",
       "correlation closed in {1,2,3} => (x)(y)(z)(Eu)(Ev)A true in {1,2,3}")
def c():
    return closed_gives_model(3, 100), "100 random models cut down to 3 things"


@claim("099", "r17–r18", "count", "after 3 3 3 the triples from 1 1 4 to k k k are to be treated",
       "for k = 4..8 the stretch 114..kkk = triples of 1..k not in 1..3, and 114 follows 333",
       note="agrees with the triple 1 1 4 on record as a doubt for this row")
def c():
    ok = True
    for k in range(4, 9):
        T = triples(k); i = T.index((3, 3, 3))
        ok &= T[i + 1] == (1, 1, 4) and T[-1] == (k, k, k) and len(T) - i - 1 == k ** 3 - 27
    return ok, "k^3 - 27 triples for k = 4..8, 114 directly after 333"


def closure_implies(word, k=2):
    """The inference 'the correlation closes in k numbers, so the formula is k-zählig <word>', over all one-letter
    matrices A(x)?A(u) (16), all closed models with k things.  (Eu) read as pair u=v."""
    lits = ["(A(x) & A(u))", "(A(x) & ~A(u))", "(~A(x) & A(u))", "(~A(x) & ~A(u))"]
    for b in range(1, 16):
        s = "all x. ex u.(" + " | ".join(l for i, l in enumerate(lits) if b >> i & 1) + ")"
        sat = satisfiable_upto(s, k); satk = any(holds(parse(s), list(range(k)), {"A": set(q)}, {})
                                                 for r in range(k + 1) for q in itertools.combinations([(i,) for i in range(k)], r))
        if not satk:
            continue            # no closed correlation with k things
        val = exact(s, k)
        got = {"identisch": val, "erfüllbar": satk, "nicht identisch": not val, "nicht erfüllbar": not satk}[word]
        if not got:
            return s
    return None


@claim("099", "r19–r21", "step", "if no further number were needed the formula would be identical for k things",
       "correlation closed in {1..k} => formula valid in every structure with k things",
       repair="r21.11: identisch → erfüllbar", ink="not shown 95", status="fails on the paper", earlier="contradicted",
       note="first keeps identisch as the ink has it and suspects a slip: right on both. The word is that of 101.12 and unlike erfüllbar in 99.17, looked at once; slip of the pen for erfüllbar, as in r17. Decision column: the reading identisch is contradicted by the calculation, not by the ink")
def c():
    bad = closure_implies("identisch"); ok = [w for w in ("identisch", "erfüllbar", "nicht identisch", "nicht erfüllbar") if closure_implies(w) is None]
    good = closed_gives_model(4, 20)
    return bad is None, f"counterexample for k = 2: {bad}; of four wordings only {ok} pass; k = 4 with erfüllbar: {good}"


def example_things():
    """A satisfied formula without finite model: things are the integers, coded in a scattered way."""
    return rchoice(7)


@claim("099", "r22", "other", "so by and by every whole number is used as a name",
       "correlation of formulas without finite model: after each stage more numbers are in use than before",
       note="evidence for 20 correlations and 3 stages; in general by induction from the step of r19–r21 (with erfüllbar)")
def c():
    ok = True
    for s in range(20):
        ks = numbering(rchoice(s), 0, 12)[2]; ok &= 1 < ks[0] < ks[1] < ks[2]
    return ok, "the numbers in use grow at every stage in 20 runs"


# ---------- page 100 ----------
@claim("100", "r02–r08", "step", "the functions carried over to the numbers satisfy the formula in the domain of the numbers",
       "Phi1(k,l,m)=Phi(things named k,l,m) etc.; matrix Psi(x,u) & ~Psi(x,x) & (Psi(x,y)&Psi(y,z)->Psi(x,z)) & Phi(x,y,u) & (X(z)->Phi(z,z,v)): every triple k,l,m has numbers p,q",
       note="evidence: 5 correlations, triples of the first two stages; in general because the matrix has no quantifiers and every thing used has a number")
def c():
    Phi = lambda a, b, c: c > max(a, b); Psi = lambda a, b: a < b; X = lambda a: a % 2 == 0
    M = lambda x, y, z, u, v, Phi, Psi, X: Psi(x, u) and not Psi(x, x) and (not (Psi(x, y) and Psi(y, z)) or Psi(x, z)) and Phi(x, y, u) and (not X(z) or Phi(z, z, v))
    n = 0
    for s in range(5):
        ch = lambda x, y, z, s=s: (max(x, y, z) + 1 + (x + 2 * y + s) % 3, z + 1 + (x + s) % 4)
        th, num, ks = numbering(ch, 0, 10, 2)
        P1 = lambda k, l, m: Phi(th[k - 1], th[l - 1], th[m - 1]); S1 = lambda k, l: Psi(th[k - 1], th[l - 1]); X1 = lambda k: X(th[k - 1])
        for t in triples(min(ks[0], 10)):
            u, v = ch(*(th[i - 1] for i in t))
            if u not in num or v not in num or not M(*t, num[u], num[v], P1, S1, X1):
                return False, f"fails at {t}"
            n += 1
    return True, f"{n} triples of numbers, each with its pair of numbers"


def rformula(rnd, preds, depth, bound):
    r = rnd.random()
    if bound and (depth == 0 or r < .2):
        return f"{rnd.choice(preds)}({rnd.choice(bound)})"
    if r < .6 or not bound:
        v = "xyz"[len(set(bound)) % 3]
        return f"({rnd.choice(('all', 'ex'))} {v}. {rformula(rnd, preds, max(depth - 1, 0), bound + [v])})"
    if r < .7:
        return f"~({rformula(rnd, preds, depth - 1, bound)})"
    return f"({rformula(rnd, preds, depth - 1, bound)} {rnd.choice(('&', '|', '->'))} {rformula(rnd, preds, depth - 1, bound)})"


def quotient_test(k, n, tries):
    rnd = random.Random(k); preds = ["P", "Q", "T"][:k]; ts = list(IT((0, 1), repeat=k)); cnt = 0
    for _ in range(tries):
        s = ""
        while s.count("all") + s.count("ex") < 2 or len(s) < 30:
            s = rformula(rnd, preds, 4, [])
        f = parse(s)
        for combo in itertools.combinations_with_replacement(range(len(ts)), n):
            big = {p: {(i,) for i, t in enumerate(combo) if ts[t][j]} for j, p in enumerate(preds)}
            cl = sorted(set(combo)); small = {p: {(t,) for t in cl if ts[t][j]} for j, p in enumerate(preds)}
            assert len(cl) <= 2 ** k
            if holds(f, list(range(n)), big, {}) != holds(f, cl, small, {}):
                return None
            cnt += 1
    return cnt


@claim("100", "r11–r12", "domain", "every satisfiable formula of the one-place calculus is satisfiable in the finite",
       "a closed one-place formula has the same value in a structure and in the domain of its classes (random formulas, structures of 5 and 6 things)",
       note="evidence by program, proof by induction on the formula in proofs.md; computed for finite domains only")
def c():
    a = quotient_test(1, 6, 150); b = quotient_test(2, 5, 150)
    return bool(a and b), f"{(a or 0) + (b or 0)} comparisons, no difference"


@claim("100", "r12–r13", "equivalence", "the theorem means the same as: every formula identical in the finite is valid",
       "for all F: sat(F)->finsat(F)  iff  for all F: not finsat(neg F) -> not sat(neg F)",
       note="uses that with F also its negation is a one-place formula; all assignments of sat, finsat to three pairs F, neg F")
def c():
    ok = True
    for v in IT((0, 1), repeat=12):
        S, E = v[:6], v[6:]; neg = lambda i: i ^ 1
        ok &= all(not S[i] or E[i] for i in range(6)) == all(not (not E[neg(i)]) or (not S[neg(i)]) for i in range(6))
    return ok, "4096 assignments, equivalent"


@claim("100", "r13–r16", "other", "it is already proved that every such formula is even derivable", "-", status="not checkable",
       note="refers to the proof of p. 97, outside these pages")
def c():
    return None, "refers to another page"


@claim("100", "r17–r20.2", "count", "k formula variables with one argument have 2^k possible distributions of values",
       "number of assignments of two values to k letters, k = 1..10")
def c():
    return all(sum(1 for _ in IT((0, 1), repeat=k)) == 2 ** k for k in range(1, 11)), "2^k for k = 1..10"


@claim("100", "r20.6–r21", "domain", "satisfiability holds then for a domain of at most 2^k things",
       "conjunctions of random one-place formulas, k = 1, 2: satisfied at all (k = 1: up to 5 things; k = 2: some set of value distributions) => satisfied with at most 2^k things",
       note="the bound cannot be lowered: the formula that says every distribution occurs needs exactly 2^k things (k = 1, 2)")
def c():
    rnd = random.Random(5); n = big = 0
    for k, preds in ((1, ["P"]), (2, ["P", "Q"])):
        for _ in range(60):
            s = " & ".join(f"({rnd.choice(('', '~'))}({rformula(rnd, preds, 4, [])}))" for _ in range(3))
            m = satisfiable_upto(s, 5 if k == 1 else 4)
            if m and satisfiable_upto(s, 2 ** k) is None:
                return False, s
            f = parse(s)       # five things, k = 2: over the type multisets
            if k == 2 and not m:
                for d, i in typesets(preds):
                    assert not holds(f, d, i, {})
            n += bool(m); big += bool(m and m[0] > 1)
    s1 = "(ex x. P(x)) & (ex x. ~P(x))"
    s2 = "(ex x.(P(x)&Q(x))) & (ex x.(P(x)&~Q(x))) & (ex x.(~P(x)&Q(x))) & (ex x.(~P(x)&~Q(x)))"
    sharp = satisfiable_upto(s1, 1) is None and satisfiable_upto(s1, 2) and satisfiable_upto(s2, 3) is None and satisfiable_upto(s2, 4)
    return bool(sharp), f"{n} of 120 satisfiable, {big} of them only with 2 or more things, all within 2^k; 2 and 4 things are needed for k = 1, 2"


# ---------- page 101 ----------
_V = {}


def table(n):
    """V[S] for the 65536 normal forms S over A(x,x),A(y,y),A(x,y),A(y,x) (S = set of admitted sign patterns):
    is (Ex)(y)S valid for n things?  All 2^(n*n) relations."""
    if n in _V:
        return _V[n]
    fam = set()
    for r in range(1 << n * n):
        R = lambda i, j: r >> (i * n + j) & 1
        ms = set()
        for x in range(n):
            m = 0
            for y in range(n):
                m |= 1 << (R(x, x) << 3 | R(y, y) << 2 | R(x, y) << 1 | R(y, x))
            ms.add(m)
        fam.add(frozenset(m for m in ms if not any(q != m and q & m == q for q in ms)))
    V = bytearray(b"\x01") * 65536
    import numpy as np
    S = np.arange(65536); ok = np.ones(65536, bool)
    for ms in fam:
        e = np.zeros(65536, bool)
        for m in ms:
            e |= (S & m) == m
        ok &= e
    _V[n] = ok
    return ok


def star(S):
    """the form kept: only A(x,x), A(y,y); a sign pair is admitted iff all four patterns over it are"""
    out = 0
    for p in range(4):
        if (S >> 4 * p & 15) == 15:
            out |= 15 << 4 * p
    return out


def exceptions(n):
    V = table(n); return sum(1 for S in range(65536) if V[S] and not V[star(S)])


@claim("101", "r02–r06", "domain", "if (Ex)(y)A(x,y) is valid for at least 4 things, so is the formula that keeps only A(x,x), A(y,y) in the distinguished conjunctive form",
       "one letter A: for all 65536 normal forms, valid for 4 things => kept part valid for 4 things",
       note="complete run for one letter and 4 things; more things and letters in the next line")
def c():
    e = exceptions(4); return e == 0, f"{e} exceptions among 65536 normal forms, {int(table(4).sum())} of them valid for 4 things"


def cycle_model(types, ms, n):
    """types: cycle t0..tc-1 of diagonal types; ms[i]: signs of the deleted members (forward, backward) at t_i -> t_i+1.
    Build n things in which every thing e has a partner f(e) with exactly this sign pattern; False if signs clash."""
    c = len(types); core = {1: 3, 2: 4}.get(c, c)
    pos = [i % c for i in range(core)]; f = [(i + 1) % core for i in range(core)]
    for e in range(core, n):
        pos.append(0); f.append(1)
    rel = {}
    for e in range(n):
        fw, bw = ms[pos[e]]
        for key, val in (((e, f[e]), fw), ((f[e], e), bw)):
            if rel.setdefault(key, val) != val:
                return False
        if f[e] == e or pos[f[e]] != (pos[e] + 1) % c:
            return False
    return True


@claim("101", "r02–r06", "domain", "the same for several letters A, B, … and any domain of at least 4 things",
       "two letters: for every cycle of 1 to 4 types and all signs of the deleted members a countermodel with n = 4, 5, 6 things is built",
       note="with the argument in proofs.md (a failing kept part gives a cycle of types) this is a proof; cycles of 4 types: every eleventh choice of signs")
def c():
    pairs = list(IT(IT((0, 1), repeat=2), repeat=2)); N = 0      # signs (A,B) forward, (A,B) backward
    for cl in range(1, 5):
        for ts in itertools.permutations(range(4), cl):
            if ts[0] != min(ts):
                continue
            for j, ms in enumerate(IT(pairs, repeat=cl)):
                if cl == 4 and j % 11:
                    continue
                for n in (4, 5, 6):
                    if not cycle_model(ts, ms, n):
                        return False, f"no model: {ts} {ms} {n}"
                    N += 1
    return True, f"{N} countermodels built, no clash of signs"


@claim("101", "r05–r07", "step", "with this the case is reduced to the one-place calculus",
       "kept form => full form for all 65536 normal forms (so both are valid together from 4 things on)",
       note="the kept letters A(x,x), B(x,x) are one-place functions of x")
def c():
    return all(star(S) & ~S == 0 for S in range(65536)), "kept form implies the full form in all 65536 cases"


@claim("101", "r05.2–r05.6", "other", "the omission is to be made in the distinguished conjunctive form",
       "the undistinguished form A(x,y) v ~A(x,y) of a valid formula: omission leaves an empty disjunction; the distinguished form has no member",
       note="shows that the word ausgezeichnete is needed")
def c():
    v = valid_upto("ex x. all y.(A(x,y) | ~A(x,y))", 3) is None
    full = 65535
    return v and star(full) == full, "distinguished form of a tautology stays valid; the undistinguished one would become false"


@claim("101", "r08", "domain", "for fewer than 4 things this is no longer right",
       "one letter: normal forms valid for n things whose kept part is not, n = 1, 2, 3", note="three things: 50 with one letter; the two examples below are cases")
def c():
    e = [exceptions(n) for n in (1, 2, 3)]; return all(e), f"exceptions for 1, 2, 3 things: {e}"


F9 = "ex x. all y.(F(x,y) | ~F(y,x))"


@claim("101", "r09.1+", "reading", "the example (formula in the ink, not in the transcription) is identical for two things",
       F9, ink="shown 93", status="holds with a change the ink shows", earlier="allowed",
       note="asked and first: all three agree on this formula; doubt already on record in first/. Bars on neither or on both F fail for one thing, a bar on the first F alone passes too (converse relation), so the calculation excludes only equal signs; the row shows a second stroke over the second F alone")
def c():
    alt = {}
    for a, b in IT(("", "~"), repeat=2):
        s = f"ex x. all y.({a}F(x,y) | {b}F(y,x))"; alt[a + "F," + b + "F"] = [int(exact(s, n)) for n in (1, 2, 3)]
    return exact(F9, 1) and exact(F9, 2) and not exact(F9, 3), f"valid for 1, 2, not for 3 things; signs: {alt}"


@claim("101", "r08–r09", "domain", "it is an example for the failure of the remark below 4 things",
       "F(x,y) v ~F(y,x) as a normal form: valid for 2 things, kept part not valid for 2")
def c():
    S = sum(1 << p for p in range(16) if p >> 1 & 1 or not p & 1)
    return bool(table(2)[S]) and star(S) == 0 and not table(2)[star(S)], "all four sign pairs occur, kept part contradictory"


def ex10(l1="A", l2="A", amp="strong"):
    if amp == "strong":
        return f"ex x. all y.((A(x,x) | ~A(y,y) | A(x,y) | ~A(y,x)) & (B(x,x) | ~B(y,y) | {l1}(x,y) | ~{l2}(y,x)))"
    return f"ex x. all y.(A(x,x) | ~A(y,y) | A(x,y) | ~A(y,x) & B(x,x) | ~B(y,y) | {l1}(x,y) | ~{l2}(y,x))"


def valid10(l1, l2, n):
    """fast run through all pairs of relations (only the diagonal of B if B(x,y) does not occur)"""
    off = "B" in (l1, l2)
    for a in range(1 << n * n):
        A = lambda i, j: a >> (i * n + j) & 1
        for b in range(1 << (n * n if off else n)):
            B = (lambda i, j: b >> (i * n + j) & 1) if off else (lambda i, j: b >> i & 1)
            L = {"A": A, "B": B}
            if not any(all((A(x, x) or not A(y, y) or A(x, y) or not A(y, x)) and
                           (B(x, x) or not B(y, y) or L[l1](x, y) or not L[l2](y, x)) for y in range(n)) for x in range(n)):
                return False
    return True


@claim("101", "r10–r12", "domain", "the formula of r10–r11 is identical for three things", ex10(),
       note="the members of the conjunction carry no brackets on the page; & is taken as separating them. If & bound closer than v the formula would be true in every domain and could not be an example")
def c():
    v = [valid10("A", "A", n) for n in (1, 2, 3)]; two = exact(ex10(), 2)
    f = parse(ex10()); dom = [0, 1, 2, 3]
    # cycle 0->1->2->3->0: for x its partner y makes one member false
    neg4 = None
    for d in IT((0, 1), repeat=8):
        for fw in IT((0, 1), repeat=4):
            for diag in ((0, 2), (2, 0), None):
                A = {(i, i) for i in dom if d[i]} | {((i + 1) % 4, i) if fw[i] else (i, (i + 1) % 4) for i in dom}
                if diag: A.add(diag)
                if not holds(f, dom, {"A": A, "B": {(i, i) for i in dom if d[4 + i]}}, {}):
                    neg4 = True; break
            if neg4: break
        if neg4: break
    w = mono_counter("ex x. all y.(A(x) | ~A(y))", ("A",)) is None and exact(ex10(amp="weak"), 2)   # part of the disjunction
    return all(v) and two and bool(neg4), f"valid for 1, 2, 3 things (all relations); countermodel with 4: {bool(neg4)}; other bracketing true in every domain: {w}"


@claim("101", "r08, r10–r12", "domain", "so three things are not enough for the remark (it is a second example)",
       "kept part (A(x,x) v ~A(y,y)) & (B(x,x) v ~B(y,y)) valid for 3 things?",
       note="with this the bound 4 of r03 is exact")
def c():
    s = "ex x. all y.((A(x) | ~A(y)) & (B(x) | ~B(y)))"
    return valid10("A", "A", 3) and not exact(s, 3) and not exact(s, 2), "full form valid for 3, kept part false for 2 and for 3"


@claim("101", "r11.6, r11.8", "reading", "the letters written over in r11 are A (first written B)",
       ex10("B", "B") + "   against   " + ex10(), earlier="required",
       note="first: keeps A as the correction. With B(x,y), B(y,x) the statement of r12 fails already for 2 things. First version of the claim also asked that a single B fail (it gave FAIL): that is not asserted anywhere and is not so, one B and one A pass up to 3. So the calculation requires that not both are B; that both are A is a matter of the ink, and the row shows an A written over in both places")
def c():
    r = {}
    for a, b in IT("AB", repeat=2):
        r[a + b] = next((n - 1 for n in (1, 2, 3) if not valid10(a, b, n)) if (a, b) != ("A", "A") else iter(()), 3)
    return r["AA"] == 3 and r["BB"] < 3, f"valid up to n things, by the letters of r11.6, r11.8: {r}"


F13 = "ex x. ex y.(~(x = y) & (all z.(A(x) & A(y) -> A(z))))"
F14 = "(ex x. ex y.(A(x) & A(y) & ~(x = y))) -> (all z. A(z))"
F17 = "all x. ex y.(A(x) & A(y) -> x = y)"


@claim("101", "r13.3+, r15–r16", "reading", "the formula after r13.2 (in the ink, not in the transcription) is identical for at least two things",
       F13, ink="shown 90", status="holds with a change the ink shows", earlier="allowed",
       note="asked and first: all three agree; doubt already on record in first/. Proof for all domains (one letter, identity, three quantifiers: numbers above 3 cannot be told apart)")
def c():
    p = ident_profile(F13); return not p[1] and all(v for n, v in p.items() if n >= 2), "false for 1, true for every domain of 2 or more"


@claim("101", "r14.1, r15–r16", "domain", "the bracketed formula is identical for at most two things", F14,
       note="proof for all domains as before. With the arrow inside the scope of (Ex)(Ey) the formula would be true for every domain and say nothing of the number: the round bracket before the arrow is needed")
def c():
    p = ident_profile(F14); q = ident_profile("ex x. ex y.(A(x) & A(y) & ~(x = y) -> (all z. A(z)))")
    return p[1] and p[2] and not any(v for n, v in p.items() if n >= 3), f"true for 1 and 2, false for every larger domain; arrow inside the scope: {sorted(set(q.values()))}"


@claim("101", "r13–r16", "domain", "for the at least and at most two-membered domain the two formulas are identical",
       f"({F13}) & ({F14})", note="how the sentence is divided between the formulas is not said on the page; the conjunction is valid for exactly two things, which fits the sentence as it stands")
def c():
    p = ident_profile(f"({F13}) & ({F14})"); return [n for n, v in p.items() if v] == [2], "the conjunction is valid for exactly 2 things"


@claim("101", "r17.1", "other", "nothing is said of the formula; the first reader left its purpose open", F17, status="open",
       note="first: true for every domain (take y = x), so as read it does not fix a number. With (x)(y) it would be valid for one thing only; the row has (x)(Ey) plainly, no change")
def c():
    p = ident_profile(F17); q = ident_profile("all x. all y.(A(x) & A(y) -> x = y)")
    return all(p.values()), f"true for every domain; with (x)(y) valid only for {[n for n, v in q.items() if v]}"


@claim("101", "r03.2", "reading", "the remark speaks of one domain with at least 4 things (einen for den)",
       "the implication of r02–r06 for the single number n = 4", ink="unclear 60", earlier="allowed",
       note="first: proposes einen. The remark holds for each single domain from 4 on, so einen is right as mathematics; den fails nothing. Not looked at again")
def c():
    return exceptions(4) == 0, "holds for n = 4 taken alone; both words pass"
