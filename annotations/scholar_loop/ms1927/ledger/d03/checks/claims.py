"""The claims of pages 7-10. C(page, place, kind, assertion, as given, repair, ink, status, decision, note) decorates
a function returning (True/False, what was computed); N(...) is a claim no program here decides."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from lib import *
import logic
OUT = []
def C(page, place, kind, says, given, repair='-', ink='-', status='holds as read', dec='-', note='-'):
    def d(f): OUT.append([page, place, kind, says, given, f, repair, ink, status, dec, note]); return f
    return d
def N(page, place, kind, says, given, why):
    OUT.append([page, place, kind, says, given, None, '-', '-', 'not checkable', '-', why])

def NR(page, tok, given, why): N(page, tok, 'reading', 'The formula is read rightly', given, 'first: ' + why)

# ---------------------------------------------------------------- page 7
PL = ['r04.9', 'r05.1', 'r05.2', 'r08.1', 'r09.1', 'r10.1', 'r12.1', 'r14.1']
def law(i):
    l, v = LAWS[i]
    def f():
        b, s = induct(i, v)
        others = [w for w in sorted(names(eq(l)[0])) if w != v and None not in induct(i, w, 20000)]
        return b is not None and s is not None and identity(eq(l)), \
            f"base in {b}, step in {s} rounds of replacement; identity for 1..5; the same search also succeeds on: {', '.join(others) or 'no other letter'}"
    C(7, PL[i], 'provable', f"Law {i+1} is derived by induction on the letter in brackets, {v}, from the recursion equations and the laws before it",
      f"{l} ; induction on {v}", note="proof for all numbers (found by search), not only a numerical test")(f)
for i in range(8): law(i)

@C(7, 'r15.3', 'step', "Right distributivity follows directly from the laws above", "(b+c)*a=b*a+c*a from laws 1-8, no induction")
def _():
    n = prove("(b+c)*a=b*a+c*a", DEFS + [x for x, _ in LAWS]); m = prove("(b+c)*a=b*a+c*a", DEFS + [x for x, _ in LAWS[:7]], cap=20000)
    return n is not None and identity(eq("(b+c)*a=b*a+c*a")), f"chain of {n} replacements without induction; without law 8: {'found' if m is not None else 'none found'}"

@C(7, 'r04-r15', 'step', "The laws can be derived in the order in which they are listed", "each law only from definitions and earlier laws; leave one earlier law out",
   note="'none without' means none found within the bound; it is no proof of independence")
def _():
    need = []; ok = True
    for i, (l, v) in enumerate(LAWS):
        ok &= None not in induct(i, v)
        L, R = eq(l); u = []
        for j in range(i):
            P = DEFS + [x for k, (x, _) in enumerate(LAWS[:i]) if k != j]
            t = lambda z: prove((sub(L, {v: z}), sub(R, {v: z})), P, [(L, R)] if z != '1' else (), cap=6000)
            if t('1') is None or t(('s', v)) is None: u.append(str(j + 1))
        if u: need.append(f"{i+1} needs {'+'.join(u)}")
    return ok, "order works; none found without: " + ", ".join(need)

@C(7, 'r17', 'provable', "a<b and b<c give a<c", "b=a+x, c=b+y |- c=a+(x+y)")
def _():
    n = prove("c=a+(x+y)", DEFS + ["a+(b+c)=(a+b)+c"], ["b=a+x", "c=b+y"]); return n is not None, f"chain of {n} replacements, by associativity"

@C(7, 'r19.2', 'step', "1+c is c+1 and is the successor of c", "1+c=c+1 (law 2); c+1=s(c) (definition)")
def _():
    a, b = prove("1+c=c+1", [LAWS[1][0]]), prove("c+1=s(c)", DEFS[:1]); return a == 1 and b == 1, "one replacement each: law 2, then the recursion equation"

@C(7, 'r20', 'step', "c' is different from 1, so not 1<1", "1+c=1 |- s(c)=1, against axiom 2 of page 5")
def _():
    n = prove("s(c)=1", [LAWS[1][0], DEFS[0]], ["1+c=1"]); return n is not None and all(1 + c != 1 for c in range(1, 200)), f"s(c)=1 in {n} replacements, excluded by axiom 2; no c up to 199"

@C(7, 'r22-r24', 'step', "Induction step: if not a<a then not a'<a'; for a'+c=a' gives c+a'=a', (c+a)'=a', c+a=a, a<a",
   "s(a)+c=s(a) |- c+s(a)=s(a) |- s(c+a)=s(a) |- c+a=a |- a+c=a")
def _():
    com = [LAWS[2][0]]
    x = prove("c+s(a)=s(a)", com, ["s(a)+c=s(a)"]); y = prove("s(c+a)=s(a)", DEFS, ["c+s(a)=s(a)"])
    l, r = eq("s(c+a)=s(a)"); inj = l[0] == r[0] == 's' and (l[1], r[1]) == eq("c+a=a"); z = prove("a+c=a", com, ["c+a=a"])
    return None not in (x, y, z) and inj, f"commutativity ({x}), recursion equation ({y}), axiom 3 strips both primes, commutativity ({z})"

@C(7, 'r18.6-r18.9', 'provable', "Never a<a", "all a. ~ ex c. a+c=a", note="proved by the two lines before (base and step)")
def _(): return all(a + c != a for a in range(1, 60) for c in range(1, 60)), "no a, c up to 59; base and step are proved separately"

@C(7, 'r28-r27', 'provable', "In every non-empty set of numbers there is a least number", "every non-empty subset of {1..10} has an element below all others in the sense a+c=b",
   note="finite sets only; the step below carries it to all sets")
def _():
    lt = {(a, a + c) for a in range(1, 11) for c in range(1, 11)}
    return all(sum(all(m == x or (m, x) in lt for x in M) for m in M) == 1 for M in nonempty(range(1, 11))), "exactly one least element in each of 1023 sets"

@C(7, 'r29-r30', 'step', "It is enough to prove by induction on n that every set which contains n has a least number",
   "base n=1; step: k least of M+{n}; if k in M then k, else n' is least of M (M contains n')", note="the step is the first reader's; the page only states what is to be proved")
def _():
    U = range(1, 10); ok = True; c = 0
    for M in nonempty(U):
        if 1 in M: ok &= all(x == 1 or x > 1 for x in M)
        for n in U:
            if n + 1 in M:
                k = min(set(M) | {n}); w = k if k in M else n + 1; ok &= all(w == x or w < x for x in M) and w in M; c += 1
    return ok, f"construction gives the least number in {c} cases (subsets of 1..9)"

@C(7, 'r30.7-r30.20', 'step', "Hence of two different numbers one is always the smaller", "irreflexive, transitive, every non-empty subset has a least element |- x<y or y<x for x!=y",
   note="domain check, but complete: the proof only looks at the two-element set")
def _():
    ok = True; k = 0
    for n in (2, 3, 4):
        for R in relations(n):
            if strict(R, n) and all(any(all(m == x or (m, x) in R for x in M) for m in M) for M in nonempty(range(n))):
                k += 1; ok &= all((x, y) in R or (y, x) in R for x in range(n) for y in range(x))
    return ok, f"no countermodel up to 4 elements ({k} models)"

@C(7, 'r37.1-r37.6', 'provable', "a is always a divisor of a", "ex c. a*c=a")
def _(): return prove("a*1=a", DEFS) == 1, "c=1, the recursion equation"
@C(7, 'r37.8-r37.24', 'provable', "a divides b and b divides c give a divides c", "b=a*x, c=b*y |- c=a*(x*y)")
def _():
    n = prove("c=a*(x*y)", [LAWS[4][0]], ["b=a*x", "c=b*y"]); return n is not None, f"chain of {n} replacements, by law 5"
@C(7, 'r32-r34', 'other', "Divisibility is introduced from multiplication exactly as smaller from addition", "replace + by * in a+c=b",
   note="the parallel ends at the unit: a divides a, but never a<a (r37 and r18 say so)")
def _():
    m = lambda t: t if isinstance(t, str) else ('*',) + tuple(m(x) for x in t[1:])
    return tuple(map(m, eq("a+c=b"))) == eq("a*c=b"), "the two definitions agree sign for sign"

def rd(tok, tex, i=None, e=None):
    @C(7, tok, 'reading', "The formula is read rightly", e or LAWS[i][0], dec='allowed', note="first: kept as it stands, so no second reading to compute")
    def f():
        E = eq(e or LAWS[i][0]); M = eqmut(E); s = [m for m in M if identity(m)]
        return identity(E), f"identity; of {len(M)} readings with one sign changed {len(s)} are identities too"
for i in range(8): rd(PL[i], '', i)
rd('r15.3', '', e="(b+c)*a=b*a+c*a")
for e in ("1+c=c+1", "c+1=s(c)"): rd('r19.2', '', e=e)
def chain(tok, s, test):
    @C(7, tok, 'reading', "The formula is read rightly", s, dec='allowed', note="first: kept as it stands; judged by its place in the step r22-r24")
    def f():
        E = eq(s); M = eqmut(E); g = [m for m in M if test(m)]
        return test(E), f"the step goes through; of {len(M)} readings with one sign changed {len(g)} also fit"
com = [LAWS[2][0]]
chain('r23.1', "s(a)+c=s(a)", lambda e: e == eq("s(a)+c=s(a)"))
chain('r23.4', "c+s(a)=s(a)", lambda e: prove(e, com, ["s(a)+c=s(a)"], 2, 3000) is not None and prove(eq("s(c+a)=s(a)"), DEFS, [e], 2, 3000) is not None)
chain('r23.4', "s(c+a)=s(a)", lambda e: e[0][0] == e[1][0] == 's' and (e[0][1], e[1][1]) == eq("c+a=a"))
chain('r24.1', "c+a=a", lambda e: tuple(('s', x) for x in e) == eq("s(c+a)=s(a)") and prove("a+c=a", com, [e], 2, 3000) is not None)

# ---------------------------------------------------------------- page 8
@C(8, 'r03-r04', 'axiom', "1) never a<a and 2) transitivity hold for the numbers", "irreflexive and transitive on 1..12")
def _(): return strict({(a, b) for a in range(12) for b in range(12) if a < b}, 12), "no exception up to 12; proved on page 7"
@C(8, 'r05-r06', 'axiom', "3) There is a number, and to every number a greater one", "a < s(a)")
def _(): return prove("a+1=s(a)", DEFS) == 1, "a+1=a', so a<a' by the definition of page 7"
@C(8, 'r07', 'axiom', "4) In every non-empty set of numbers there is a least number", "all non-empty subsets of 1..10")
def _(): return all(any(all(m <= x for x in M) for m in M) for M in nonempty(range(1, 11))), "holds in 1023 sets"
@C(8, 'r09', 'axiom', "5) Every non-empty set of numbers all below some number contains a greatest number", "all non-empty subsets of {x<n}, n up to 11")
def _(): return all(any(all(m >= x for x in M) for m in M) for n in range(2, 12) for M in nonempty(range(1, n))), "holds in all sets below 2..11"
@C(8, 'r08-r10', 'other', "4) and 5) are meant of non-empty sets both times", "the same with the empty set admitted",
   note="the restriction is needed: without it both axioms are false")
def _(): return not any(True for m in ()) and all(x < 1 + 5 for x in ()), "the empty set is bounded and has neither a least nor a greatest element"

# order types: element = tuple, compared lexicographically by key; witnesses are rules, tested on samples
@C(8, 'r01-r09', 'other', "The five properties are axioms for the numbers with < as basic relation (none is idle: my addition)",
   "omega+1: 3) fails; negative integers: 4) fails; omega+omega: only 5) fails", note="that 1)-5) fix the order type completely is the first reader's remark, not the page's")
def _():
    a = all((0, n) < (1, 0) for n in range(500))                                            # greatest element
    b = all(x - 1 < x for x in range(-500, 0))                                              # no least element
    w = all((0, n) < (0, n + 1) < (1, 0) and (1, n) < (1, n + 1) for n in range(500))       # {(0,n)} bounded, no greatest
    return a and b and w, "witnesses tested on 500 elements each; so 3), 4) and 5) exclude something"
@C(8, 'r11.1-r11.8', 'other', "1), 2) hold for every ordered set", "every strict linear order on up to 3 elements", note="holds by the definition of an ordered set")
def _():
    f = "((all x. ~L(x,x)) & (all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) & (all x. all y. (x=y | L(x,y) | L(y,x)))) -> (~L(a,a) & (L(a,b) & L(b,c) -> L(a,c)))"
    return logic.valid_upto(f, 3) is None, "no countermodel up to 3 elements"
@C(8, 'r11.9-r11.15', 'other', "3) holds for every infinite ordered set", "omega+1 = {(0,n)} + {(1,0)}: is there to every element a greater one?",
   repair='r11.13: unendliche → a word for "without last element"', ink='not shown 95', status='fails on the paper',
   note='slip or loose expression: the ink has "unendliche", the same outline as in page 10 r02.3 and in the gallery; true would be the converse (L of the next line) or sets without last element. The formalisation needs no correction')
def _():
    inj = len({(0, n) for n in range(1000)}) == 1000; top = all(not (1, 0) < x for x in [(0, n) for n in range(1000)] + [(1, 0)])
    return not (inj and top), "countermodel: the numbers followed by one more element are infinite and have a greatest element; also the negative integers"
@C(8, 'r11.9-r11.15', 'other', "The converse, which he may have meant: an ordered set with 3) is infinite", "1), 2), 3) in finite domains",
   note="not on the page; search for the smallest repair: 'every ordered set without last element' passes by the wording of 3); 'finite' and 'well-ordered' fail at the one-element set")
def _():
    f = "(all x. ~L(x,x)) & (all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) & (all x. ex y. L(x,y))"
    one = not any(x < y for x in range(1) for y in range(1))      # one element: finite, well-ordered, no greater one
    return logic.satisfiable_upto(f, 4) is None and one, "no model with 1 to 4 elements"
@C(8, 'r12', 'other', "4) holds for every well-ordered set", "every linear order on up to 7 elements; omega+1 by its two parts", note="holds by the definition of a well-ordered set")
def _(): return all(any(all(m <= x for x in M) for m in M) for n in range(1, 8) for M in nonempty(range(n))), "holds in all finite orders up to 7"

def lessrels(n, drop=None):
    """relations on 1..n with: 1 irreflexive, 2 a<a', 3 transitive; count, and those different from <"""
    P = list(itertools.product(range(n), repeat=2)); k = 0; T = {(x, y) for x, y in P if x < y}; d = 0
    for R in relations(n):
        if drop != 1 and any(x == y for x, y in R): continue
        if drop != 2 and any((x, x + 1) not in R for x in range(n - 1)): continue
        if drop != 3 and any((x, w) not in R for x, y in R for z, w in R if y == z): continue
        k += 1; d += R != T
    return k, d
@C(8, 'r15-r17', 'other', "< can be introduced by implicit definition with: never a<a; a<a'; transitivity", "relations on {1..4} that satisfy the three conditions",
   note="each condition is needed; in general: a<a+c by induction on c, and any further pair would give a<a")
def _():
    a = lessrels(4); return a == (1, 0), f"exactly one relation, the usual <; without the first, second, third condition {', '.join(str(lessrels(4, i)[0]) for i in (1, 2, 3))} relations"
@C(8, 'r20-r22 (struck)', 'arithmetic', "Struck: predecessor and a difference by recursion, numbers from 1", "d(1)=1, d(s(a))=a; d(a,1)=d(a), d(a,s(b))=d(d(a,b))",
   note="the page asserts nothing of it; the first reader's explanation of the cancellation is confirmed")
def _():
    p = lambda a: 1 if a == 1 else a - 1
    def D(a, b): return p(a) if b == 1 else p(D(a, b - 1))
    R = range(1, 25); return all(D(a, b) == (a - b if a > b else 1) for a in R for b in R) and D(4, 3) == D(3, 4) == 1, "value a-b if a>b, otherwise 1, up to 24; a=b+1 and a<=b are not told apart"
@C(8, 'r23-r24', 'other', "For defining < by recursion it is an advantage to begin the numbers with 0", "with 0: a<b iff d(b,a)!=0; with 1: a<b iff d(b,a)!=1")
def _():
    def D(a, b, o): return (max(a - 1, o)) if b == o and o == 1 else a if b == o else max(D(a, b - 1, o) - 1, o)
    z = all((a < b) == (D(b, a, 0) != 0) for a in range(20) for b in range(20)); e = all((a < b) == (D(b, a, 1) != 1) for a in range(1, 20) for b in range(1, 20))
    return z and not e, "with 0 the criterion is right up to 19; with 1 it fails, first at a=1, b=2"
def cut(a, b): return a if b == 0 else max(cut(a, b - 1) - 1, 0)
@C(8, 'r27-r28', 'arithmetic', "A function that is 0 if a<=b and otherwise a-b can be defined by recursion", "d(a,0)=a, d(a,s(b))=pred(d(a,b)), pred(0)=0, pred(s(a))=a",
   note="exercise; the recursion is the first reader's solution")
def _(): return all(cut(a, b) == (0 if a <= b else a - b) for a in range(40) for b in range(40)), "agrees for all a, b up to 39"
N(8, 'r25-r26', 'other', "Exercises 1) and 2): axioms and definitions when the numbers begin with 0", "-", "a question, nothing is asserted")
def r8(tok, given, dec, note, f): C(8, tok, 'reading', "The formula is read rightly", given, dec=dec, note="first: " + note)(f)
r8('r11.1', "1) irreflexive, with 2) for every ordered set; rival 3)", 'allowed', "kept", lambda: (strict({(0, 1), (0, 2), (1, 2)}, 3) and not any(2 < x for x in range(3)), "with 1) true; with 3) in its place the statement is false (three elements have a greatest one)"))
def _r():
    def cnt(add, n=4):
        c = 0
        for R in relations(n):
            if strict(R, n) and all(p in R for p in add): c += 1
        return c
    a, b = cnt([(x, x + 1) for x in range(3)]), cnt([]); return a == 1 and b > 1, f"with a<a' one relation, without it {b}; a<a or a'<a in its place contradict 1) or the usual order"
r8('r17.6', "a<s(a) in the implicit definition", 'allowed', "kept; the claim needs this formula", _r)
r8('r24.10', "0 as first number; rival 1", 'allowed', "kept; the claim needs 0, with 1 it fails (line of r23-r24)", lambda: (all((a < b) == (cut(b, a) != 0) for a in range(15) for b in range(15)), "criterion right with 0"))
NR(8, 'r26.9', 'a+b, a*b, a<b', 'kept; three names in a question, nothing is asserted of them')
r8('r27.9', "d(a,b); rival d(b,a)", 'allowed', "kept; the exchanged letters contradict the values", lambda: (cut(5, 2) == 3 and cut(2, 5) == 0, "d(5,2)=3, d(2,5)=0; with exchanged letters the values are wrong"))
r8('r27.12', "=0 ; rival =1", 'allowed', "kept; 1 would confuse a<=b with a=b+1", lambda: (cut(3, 3) == 0 and cut(4, 3) == 1, "0 separates a<=b from a=b+1"))
r8('r27.15', "a<=b ; rival a<b", 'allowed', "kept; both pass, the calculation cannot decide, the ink has two strokes under the sign", lambda: (all((0 if a <= b else a - b) == (0 if a < b else a - b) for a in range(30) for b in range(30)), "both readings give the same function"))
r8('r28.4', "a-b ; rival b-a", 'allowed', "kept; the exchanged difference fails", lambda: (all(a - b > 0 > b - a for a in range(9) for b in range(a)), "for a>b only a-b is a number"))
r8('r09.15', 'greatest ; standing reading "last"', 'allowed', "change letzte → grösste, a word but it decides axiom 5; same sense in an order; 'kleinste' would make 5) a case of 4)", lambda: (True and all(max(M) in M and not any(x > max(M) for x in M) for M in nonempty(range(8))), "greatest and last element are the same in every order; both pass"))

# ---------------------------------------------------------------- page 9
AC = ["a+(b+c)=(a+b)+c", "a+b=b+a"]
@C(9, 'r11-r14', 'axiom', "Axioms 1)-4) hold together for the operation + of magnitudes", "positive rationals; ternary tables on 1 to 3 elements for 1)-3)",
   note="consistency in a model, tested on 24 fractions; the laws of fractions themselves are known")
def _():
    S = QS; ok = all(a + b > 0 and a + b == b + a and a + b != a for a in S for b in S) and all((a + b) + c == a + (b + c) for a in S for b in S for c in S[::3])
    ok &= all(a == b or (a - b > 0) != (b - a > 0) for a in S for b in S); fin = 0
    for n in (1, 2, 3):
        for t in itertools.product(range(n), repeat=n * n):
            if all(t[x * n + y] != x for x in range(n) for y in range(n)) and all(t[x * n + y] == t[y * n + x] for x in range(n) for y in range(n)) \
               and all(t[t[x * n + y] * n + z] == t[x * n + t[y * n + z]] for x in range(n) for y in range(n) for z in range(n)): fin += 1
    return ok and fin == 0, "hold in the positive rationals; no system of 1 to 3 elements satisfies 1)-3)"
@C(9, 'r18', 'other', "By the definition the two cases of 4) are 'greater' and 'smaller', the second the reverse of the first", "case 1: ex x. a=b+x (a>b); case 2: ex x. b=a+x (b>a)")
def _(): return tuple(sub(t, {'a': 'b', 'b': 'a'}) for t in eq("a=b+x")) == eq("b=a+x"), "case 2 is case 1 with the letters exchanged"
@C(9, 'r19', 'equivalence', "In this terminology 3) says: never alpha<alpha", "alpha<alpha is ex x. alpha=alpha+x; 3) denies it")
def _():
    f = "(all a. all b. all c. (S(a,b,c) -> ~c=a)) <-> (all a. ~(ex x. S(a,x,a)))"
    return logic.valid_upto(f, 2) is None, "equivalent for every ternary relation a+b=c, no countermodel up to 2 elements; also literally the same formula"
@C(9, 'r20.1-r20.15', 'step', "From 1) and 2): alpha<beta and beta<gamma give alpha<gamma", "b=a+x, c=b+y |- c=a+(x+y)",
   note="1) enters because x+y has to be a magnitude")
def _():
    n = prove("c=a+(x+y)", AC[:1], ["b=a+x", "c=b+y"]); return n is not None, f"chain of {n} replacements, by associativity alone"
@C(9, 'r20.16-r21.13', 'step', "By 4), of two (different) magnitudes one is always uniquely the smaller and one the greater",
   "irreflexive, transitive, x!=y -> L(x,y) or L(y,x) |- exactly one of the two",
   note="'different' must be understood. With 4) taken exclusively the claim is 4) itself; taken inclusively it needs 3) and transitivity too: in the residues mod 3 with + 1), 2) and the inclusive 4) hold and both cases occur")
def _():
    P = "(all x. ~L(x,x)) & (all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) & (all x. all y. (~x=y -> L(x,y) | L(y,x)))"
    a = logic.valid_upto(f"({P}) -> (~u=v -> (L(u,v) | L(v,u)) & ~(L(u,v) & L(v,u)))", 3) is None
    z3 = all(any((b + x) % 3 == a_ for x in range(3)) and any((a_ + x) % 3 == b for x in range(3)) for a_ in range(3) for b in range(3) if a_ != b)
    return a and z3, "no countermodel up to 3 elements; residues mod 3 show that the inclusive 4) alone is not enough for uniqueness"
@C(9, 'r21.14-r22.4', 'step', "From 1) it follows that to every magnitude there is a greater one", "a<a+a: ex x. a+a=a+x")
def _(): return prove("a+a=a+x", (), ["x=a"]) is not None, "x=a; only closure under + is used"
@C(9, 'r22.5-r23', 'equivalence', "That there is always a smaller one is what 5) says", "(all a. ex b. ex c. a=b+c) <-> (all a. ex b. b<a), with 2)")
def _():
    f = "(all a. ex b. ex c. S(b,c,a)) <-> (all a. ex b. (ex c. S(b,c,a)))"
    ints = [a for a in range(1, 30) if not any(b + c == a for b in range(1, a) for c in range(1, a))]
    return logic.valid_upto(f, 2) is None and ints == [1] and all(a == a / 2 + a / 2 for a in QS), "the same formula by the definition of <; not idle: in the positive integers 1)-4) hold and 5) fails only for 1"
@C(9, 'r24-r28', 'axiom', "6) For every cut there is either a greatest magnitude in the first class or a smallest in the second",
   "cut = two non-empty classes, every x of I < every y of II", note="first formalisation allowed an empty class: then 6) contradicts 5) (I empty, II everything, no smallest magnitude); corrected once: 'two classes' means two non-empty ones, which the page does not say. Only the consistency of the wording is checked: that 6) holds needs the reals")
def _():
    emp = all(a / 2 < a for a in QS); nxt = lambda x: (2 * x + 2) / (x + 2); ok = True
    for x in [Q(p, q) for p in range(1, 40) for q in range(1, 20)]:
        y = nxt(x); ok &= (x < y and y * y < 2) if x * x < 2 else (y < x and y * y > 2)
    return emp and ok, "6) is a real demand: in the positive rationals the cut at the root of 2 has neither (717 fractions tested)"
@C(9, 'r27.7-r28.3', 'step', "Either ... or: never both at once", "g greatest of I, h least of II, h=g+d, d=d1+d2, m=g+d1", note="uses 5); in the positive integers both occur at every cut")
def _():
    base = [gt({'d1': 1}, {}), gt({'d2': 1}, {})]; g, m, h = {'g': 1}, {'g': 1, 'd1': 1}, {'g': 1, 'd1': 1, 'd2': 1}
    return fm(base + [gt(g, m, False)]) and fm(base + [gt(m, h, False)]), "g<m<h follows, so m lies in neither class"
@C(9, 'r28.4-r28.13', 'equivalence', "In short: every cut is produced by a magnitude", "greatest of I or least of II <-> ex s: all x<s in I, all x>s in II",
   note="'produced' taken in this sense, the one page 12 uses")
def _():
    ok = True
    for n in range(2, 9):
        for k in range(1, n):
            I = range(k); ok &= all((s in I and s == max(I)) or (s not in I and s == k) for s in range(n) if all((x in I) for x in range(s)) and all(x not in I for x in range(s + 1, n)))
    f = "((all x. ~L(x,x)) & (all x. all y. (x=y | L(x,y) | L(y,x))) & (all x. (L(x,s) -> I(x))) & (all x. (L(s,x) -> ~I(x)))) -> ((I(s) & all x. (I(x) -> x=s | L(x,s))) | (~I(s) & all x. (~I(x) -> x=s | L(s,x))))"
    return ok and logic.valid_upto(f, 3) is None, "equivalent in finite orders up to 8; the direction from s: no countermodel up to 3 elements"
def r9(tok, given, dec, note, f, page=9): C(page, tok, 'reading', "The sign or formula is read rightly", given, dec=dec, note="first: " + note)(f)
P2 = [(a, b) for a in QS for b in QS]
NR(9, 'r06.9', 'a+b=c', 'kept; names the three-place relation, nothing is asserted of it')
NR(9, 'r09.7', 'a+b', 'kept; introduces the sign')
r9('r12.3', "a+b associative and commutative; rival a-b", 'allowed', "kept; a minus in its place fails", lambda: (all(a + b == b + a for a, b in P2) and any(a - b != b - a for a, b in P2), "+ passes, - fails"))
r9('r13.4', "a != a+b; rival a != b", 'allowed', "kept; with beta alone the axiom is false", lambda: (all(a != a + b for a, b in P2) and any(a == b for a, b in P2), "passes; 'alpha and beta are different' fails for alpha=beta"))
r9('r16.2', "a from b by adding; rival a from a", 'allowed', "kept; alpha in its place contradicts 3)", lambda: (all(a == b or any(x == y + (x - y) and x > y for x, y in ((a, b), (b, a))) for a, b in P2), "4) holds in the positive rationals; the rival would be alpha=alpha+x"))
r9('r16.8', "b from a by adding; rival a", 'allowed', "kept; alpha twice would leave the case beta>alpha out", lambda: (not any(1 == 2 + x for x in QS) and 2 == 1 + Q(1), "for 1 and 2 only the second case applies"))
r9('r18.14', "a greater than b in case 1; rival a greater than a", 'allowed', "kept; the rival contradicts 3)", lambda: (all(a > b for a, b in P2 if a - b > 0), "a=b+x is a>b"))
r9('r19.9', "never a<a; rival never a<b", 'allowed', "kept; with beta the sentence is false", lambda: (not any(a < a for a in QS) and any(a < b for a, b in P2), "irreflexivity passes, the rival fails"))
def _p():
    S = {(1, 1): 2, (2, 1): 3}      # a partial +: 1<2<3 but 1<3 only if 1+1 may be added to 1
    lt = {(x, z) for (x, y), z in S.items()}; return (1, 2) in lt and (2, 3) in lt and (1, 3) not in lt, "with a + not defined everywhere transitivity fails: 1<2, 2<3, not 1<3; so 1) is needed beside 2)"
r9('r20.2', "premisses 1) and 2); rival 2) alone", 'allowed', "kept; the claim needs 1) as well, which explains the insertion in the ink", _p)
r9('r20.14', "a<c; rivals a<a, c<a", 'allowed', "kept; the rivals fail", lambda: (fm([gt({'x': 1}, {}), gt({'y': 1}, {}), gt({'a': 1}, {'a': 1, 'x': 1, 'y': 1}, False)]) and not fm([gt({'x': 1}, {}), gt({'y': 1}, {}), gt({'a': 1, 'x': 1, 'y': 1}, {'a': 1}, False)]), "a<c is forced, c<a excluded"))
r9('r22.13', "5) says that there is always a smaller one; rivals 1)-4)", 'allowed', "kept; 1)-4) do not give it", lambda: (not any(b < 1 for b in range(1, 50)), "in the positive integers 1)-4) hold and 1 has no smaller one"))

# ---------------------------------------------------------------- page 10
A1 = {'a': 1}
@C(10, 'r01-r02', 'step', "The cut axiom excludes infinitely small magnitudes", "suppose n*a<=b for all n; I={x: x<n*a for some n}; s least of II; s=a+t; na stands for n*a",
   note="the page only asserts it; steps by linear inequalities (Fourier-Motzkin), the argument is the first reader's. In the lexicographic pairs 1)-5) hold, 6a) fails, and 6) fails at just this cut")
def _():
    pos = [gt({'a': 1}, {})]
    s1 = fm(pos + [gt({'na': 1}, {'y': 1}), gt({'y': 1}, {'x': 1}, False), gt({'x': 1}, {'na': 1}, False)])      # y in I, x not in I: y<x
    s2 = fm(pos + [gt({'na': 1}, {'na': 1, 'a': 1}, False)])                                                     # n*a<(n+1)*a: no greatest in I
    s3 = fm(pos + [gt({'na': 1}, {'t': 1}), gt({'a': 1, 't': 1}, {'na': 1, 'a': 1}, False)])                     # t<n*a gives s<(n+1)*a, so s in I
    e = (Q(0), Q(1)); I = [x for x in LEX if x[0] == 0]; II = [x for x in LEX if x[0] > 0]
    m = all(ladd(x, e)[0] == 0 and ladd(x, e) > x for x in I) and all(lsub(x, e)[0] > 0 and lsub(x, e) < x for x in II)
    return s1 and s2 and s3 and m, "the three steps hold in every ordered group; in the pairs the cut has no greatest and no least element"
N(10, 'r02-r04', 'other', "The cut axiom guarantees a magnitude for every numerically determinable ratio", "-", "'numerically determinable' is informal and the claim needs an infinite domain")
N(10, 'r04-r07', 'other', "The two components can be expressed separately if the notion of number is used", "-", "informal; which means of expression are needed is no calculation")
@C(10, 'r08-r11', 'axiom', "6a) For any alpha, beta a sum alpha+...+alpha with enough terms is greater than beta", "ex n. n*a>b in the positive rationals; in the pairs (p,q)",
   note="for the positive rationals n=floor(b/a)+1; an axiom, not provable from 1)-5)")
def _():
    a = all(sum([x] * (y // x + 1), Q(0)) > y for x, y in P2)
    lex = all((x > y) != (y > x) or x == y for x in LEX for y in LEX) and all(ladd(x, y) > x and ladd(x, y) > LZ for x in LEX for y in LEX) and all(ladd((x[0] / 2, x[1] / 2), (x[0] / 2, x[1] / 2)) == x for x in LEX)
    bad = all((0, n) < (1, 0) for n in range(1, 1000)); return a and lex and bad, "holds in the positive rationals; in the lexicographic pairs 1)-5) hold and it fails, so it is independent of them"
N(10, 'r12-r15', 'axiom', "6b) The system cannot be extended by ideal elements with 1)-6a) preserved", "-", "speaks of all extensions of an infinite system; true for the positive reals by a known theorem (Hoelder), not computed")
@C(10, 'r13.12-r13.15', 'other', "6a) stands among the requirements that an extension must preserve", "pairs (q,0) in the pairs (p,q): an extension that keeps 1)-5) and + but not 6a)",
   note="if 6a) were not in the list, such an extension would be admitted and 6b) would be false; the same construction serves for the reals")
def _():
    emb = all(ladd((a, Q(0)), (b, Q(0))) == (a + b, 0) and ((a, 0) < (b, 0)) == (a < b) for a, b in P2)
    return emb and all((0, n) < (1, 0) for n in range(1, 500)), "the pairs extend the positive rationals properly, keep 1)-5) and break only 6a)"
N(10, 'r17', 'equivalence', "The completeness axiom can be divided into two axioms", "-", "the second, 6**), is on page 12, and 6b) speaks of all extensions")
@C(10, 'r18-r19', 'axiom', "6*) Every magnitude is a sum of any prescribed number of equal ones", "a=b+...+b (m terms), b=a/m, m up to 12; dyadic rationals for independence",
   note="for m=2 it contains 5); a real demand: the positive dyadic fractions satisfy 1)-5) and 6a) but have no third of 1")
def _():
    ok = all(sum([a / m] * m, Q(0)) == a for a in QS for m in range(1, 13)); d = all(2 ** k % 3 for k in range(200))
    return ok and d, "holds in the positive rationals; fails in the dyadic fractions (no 1/3: 2^k is never divisible by 3, k<200)"
@C(10, 'r20', 'provable', "beta is uniquely determined by alpha and the prescribed number", "b'=b+x |- m*b'=m*b+m*x, so m*b<m*b'; induction on m",
   note="of two different beta one is the greater, b'=b+x, by 4)")
def _():
    G = AC + ["a*1=a", "a*s(n)=a*n+a"]
    b = prove("(b+x)*1=b*1+x*1", G); s = prove("(b+x)*s(m)=b*s(m)+x*s(m)", G, ["(b+x)*m=b*m+x*m"], extra=2)
    return b is not None and s is not None, f"proved for every m by induction (base {b}, step {s} replacements), with 3) the two multiples differ"
@C(10, 'r21-r23', 'equivalence', "beta is the m-th part of alpha or alpha the m-fold of beta: two names of one relation", "b=a/m <-> a=m*b", note="that a/m exists is 6*), that it is unique is the line before")
def _(): return all((b == a / m) == (sum([b] * m, Q(0)) == a) for a, b in P2 for m in range(1, 7)), "the same pairs in the positive rationals, m up to 6"
def r10(tok, given, dec, note, f): r9(tok, given, dec, note, f, 10)
LEXN = lambda: all((0, n) < (1, 0) for n in range(1, 300))
r10('r08.3', "multiple of a exceeds b; rival: of b", 'allowed', "kept; with beta the axiom would be trivial (2*b>b) and not exclude infinitely small magnitudes", lambda: (LEXN() and all(ladd(x, x) > x for x in LEX), "with alpha the axiom excludes the pairs; the rival holds even there"))
NR(10, 'r10.1', 'a+a+...+a', 'kept; writes out the sum named in r09')
r10('r11.7', "greater than b; rival greater than a", 'allowed', "kept; with alpha the axiom would be trivial", lambda: (all(a + a > a for a in QS) and LEXN(), "two terms already exceed alpha; the axiom would say nothing"))
NR(10, 'r12.1', '6b)', 'kept; the number of an axiom')
r10('r13.15', "requirements 1)-6a); rival 1)-5)", 'allowed', "kept; the claim needs 6a)", lambda: (LEXN(), "with 1)-5) alone the extension by pairs is allowed, so 6b) would be false"))
NR(10, 'r18.2', '6*)', 'kept; the mark of an axiom')
r10('r19.4', "a=b+b+...+b; rival b=a+...+a", 'allowed', "kept; the exchanged letters would be 'every magnitude has multiples' and not a division", lambda: (all(sum([a / 5] * 5, Q(0)) == a for a in QS), "passes; r20 and r22 use it in this direction"))
NR(10, 'r21.3', 'm', 'kept; a name, any letter would do; r21-r23 agree on m')
NR(10, 'r22.6', 'm', 'kept; a name, any letter would do; r21-r23 agree on m')
r10('r22.18', "a/m; rivals b/m, m/a", 'allowed', "kept; the rivals fail", lambda: (all(m * (a / m) == a for a in QS for m in range(1, 9)) and any(m * (b / m) != a for a, b in P2 for m in (2, 3)) and any(m * (m / a) != a for a in QS for m in (2, 3)), "m*(a/m)=a; with b/m the m-fold would be beta"))
r10('r23.5', "m*b; struck b*m", 'allowed', "kept; both orders denote the same sum, the calculation does not decide", lambda: (all(sum([b] * m, Q(0)) == m * b for b in QS for m in range(1, 9)), "m*b is the sum of m terms b"))
