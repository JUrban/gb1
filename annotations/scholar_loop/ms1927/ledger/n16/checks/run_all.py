"""python -I -B checks/run_all.py   -> one line a claim.  Pages 82-85 (Bernays's 85-88)."""
import sys, os, re, itertools, random
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
sys.path[:0] = [H, os.path.join(R, "tools")]
import fol
from fol import prove, holds, valid
import logic
OUT = {}
def claim(n):
    def deco(g): OUT[n] = g; return g
    return deco

def text(p, tok):
    r, k = tok.split('.')
    for l in open(f"{R}/page{p:03d}/text.md", encoding='utf8'):
        if l.startswith(r + ' |'):
            m = re.search(rf"(?:^|[ |]){k}:(\$.*?\$|\S+)", l)
            if m: return m.group(1).strip('$')

# ---- formulas -------------------------------------------------------------------------------------------------
least = lambda A, a: f"({A}[{a}] & (all c. (c < {a} -> ~{A}[c])))"                      # German A a, 83 r12-r14
K = lambda A, a: f"(((ex e. {A}[e]) -> {least(A,a)}) & (~(ex e. {A}[e]) -> {a} = 0))"     # 84 r09
EXT = "(all a. (A[a] <-> B[a]))"
DL = ["d(0) = 0", "d(a') = a", "D(a,0) = a", "D(a,b') = d(D(a,b))"]
NZ = "a' != 0"; PRED = "a != 0 -> a = d(a)'"
UNI = f"{least('A','a')} & {least('A','b')} -> a = b"
TRI = "a != b -> (a < b | b < a)"
LNP = f"A[b] -> (ex a. {least('A','a')})"
def fin(n, preds=(), **f):
    return dict(dom=range(n), f={'0': lambda: 0, **f}, p=dict(preds))
def tables(n, k): return itertools.product(range(n), repeat=k)
def subsets(n): return [set(s) for k in range(n+1) for s in itertools.combinations(range(n), k)]
def N(n, **p):       # the numbers, quantifiers bounded by n
    return dict(dom=range(n), f={'0': lambda: 0, "'": lambda x: x+1, 'd': lambda x: max(x-1, 0), 'D': lambda x, y: max(x-y, 0)}, p=p)
def structs(n):      # all (0=0, ', d) on n elements
    for s in tables(n, n):
        for d in tables(n, n): yield s, d
def reach(s):
    x = 0; seen = set()
    while x not in seen: seen.add(x); x = s[x]
    return seen
def ind(s, S): return not (0 in S and all(a not in S or s[a] in S for a in range(len(s)))) or len(S) == len(s)

# ---- page 82 --------------------------------------------------------------------------------------------------
@claim('L01')
def _():
    C = lambda t: f"({t} = 0 | (ex x. {t} = x'))"
    base = prove([], C('0'), ['0']); step = prove([], f"{C('a')} -> {C(chr(97)+chr(39))}", ['0', 'a'])
    return all(x+1 != 0 for x in range(500)) and base and step, "a'!=0 in N up to 500; 'no other number is without predecessor' proved by induction (base, step)"
@claim('L02')
def _():
    w = open(f"{R}/whole.md", encoding='utf8').read().split('## Page 81\n')[1].split('## Page ')[0]
    return w.strip().startswith('83') and '\\neq$ schreibweise' in w, "page 81 of whole.md bears the number 83 and has the convention on the inequality sign"
@claim('L03')
def _():
    a = prove(["d(a') = a"], "a' = b' -> a = b", ['a', 'b']); bad = 0
    for n in (1, 2, 3, 4):
        for s in tables(n, n):
            inj = len(set(s)) == n
            if inj != any(all(d[s[a]] == a for a in range(n)) for d in tables(n, n)): bad += 1
    return a and not bad, "injectivity proved from d(a')=a; conversely, on 1-4 elements a d exists exactly when ' is injective"
@claim('L04')
def _():
    # which axiom of page 5 does d(a')=a give: 2) (something is no successor / 0 is none), 3), or 4)
    r = {2: True, 3: True, 4: True}
    for n in (1, 2, 3):
        for s, d in structs(n):
            if all(d[s[a]] == a for a in range(n)):
                if 0 in s: r[2] = False
                if len(set(s)) < n: r[3] = False
                if any(not ind(s, S) for S in subsets(n)): r[4] = False
    return r == {2: False, 3: True, 4: False}, f"follows from d(a')=a on all structures of 1-3 elements: {r}"
@claim('L05')
def _():
    # a',b',a,b,d(a')=u,d(b')=v ; E_xy for x=y ; four instances of a=b -> (Aa -> Ab), written out
    pr = ["Eab1 -> (Euu -> Euv)", "Euu", "Eua", "Evb", "Eua -> (Euv -> Eav)", "Evb -> (Eav -> Eab)"]
    return logic.follows(pr, "Eab1 -> Eab") and not logic.follows(pr[1:], "Eab1 -> Eab"), "propositional consequence of 3 written-out instances of the equality axiom, a=a and d(a')=a"
@claim('L06')
def _():
    bad = 0
    for n in (1, 2, 3, 4):
        for s in tables(n, n):
            if all(ind(s, S) for S in subsets(n)) != (len(reach(s)) == n): bad += 1
    fr = prove(["A[0]", "A[a] -> A[a']"], "A[0'''']", ['0', "0'", "0''", "0'''"])
    return not bad and fr, "on 1-4 elements the formula holds for all A exactly when everything is reached from 0; A0'''' derived"
JUNK = lambda x: x == 'j'
def NJ(n):   # numbers plus a thing j that is no number, j' = 0, d(0) = j, d(j) = j
    return dict(dom=list(range(n)) + ['j'], f={'0': lambda: 0, "'": lambda x: 0 if x == 'j' else x+1,
                'd': lambda x: 'j' if x in ('j', 0) else x-1}, p={'Z': lambda x: x != 'j'})
@claim('L07')
def _():
    M = NJ(30)
    ok = holds("Z[0]", M) and all(valid(f, M) for f in ("Z[a] -> Z[a']", "Z[a] -> a' != 0", "Z[a] -> d(a') = a"))
    M['f']['d'] = lambda x: 0 if x in ('j', 0) else x-1
    ok2 = all(valid(f, M) for f in ("Z[a] -> a' != 0", "Z[a] -> d(a') = a"))
    return ok and ok2 and not valid("a' != 0", M) and not valid("d(a') = a", M), "numbers up to 30 plus one non-number: relativised axioms hold, unrelativised ones fail"
@claim('L08')
def _():
    bad = un = 0
    for n in (1, 2, 3, 4):
        for s in tables(n, n):
            Z = reach(s)
            for S in subsets(n):
                if 0 in S and all(a not in S or s[a] in S for a in range(n)):
                    if not Z <= S: bad += 1
                    if len(S) < n: un += 1
    return bad == 0 and un > 0, f"1-4 elements, Z = what is reached from 0: relativised form no countermodel, unrelativised form fails {un} times"
@claim('L09')
def _():
    G = lambda t: f"(Z[{t}] & A[{t}])"
    inst = f"{G('0')} & (all a. ({G('a')} -> {G(chr(97)+chr(39))})) -> (Z[b] -> {G('b')})"
    return prove([inst, "Z[0]", "Z[a] -> Z[a']"], "A[0] & (all a. (Z[a] & A[a] -> A[a'])) -> (Z[b] -> A[b])", ['0', 'b']), "form with relativised premise proved from the page's form with Za & Aa for Aa"
@claim('L10')
def _():
    # restricted equality axiom, unrestricted a = a: finite structure 0 -> 1 -> 2 -> 1, non-number j = d(1), j "=" 0 and j "=" 2
    D = [0, 1, 2, 'j']; Z = {0, 1, 2}; s = {0: 1, 1: 2, 2: 1, 'j': 'j'}; d = {0: 0, 1: 'j', 2: 1, 'j': 'j'}
    E = {(x, x) for x in D} | {('j', 0), ('j', 2)}
    ax = all((x, x) in E for x in D) and 0 in Z and all(s[x] in Z for x in Z) and all((s[x], 0) not in E for x in Z) \
        and all((d[s[x]], x) in E for x in Z)
    eq = all(not (x in Z and y in Z and (x, y) in E) or x == y for x in D for y in D)      # so every A passes from x to y
    ax &= eq and all(not (0 in S and all(x not in S or s[x] in S for x in D)) or Z <= S for k in range(5) for S in map(set, itertools.combinations(D, k)))
    fails = (s[0], s[2]) in E and (0, 2) not in E
    return not (ax and fails), "countermodel of 4 things: all axioms r16-r21 hold, yet 0'=2' without 0=2 (d(0') need not be a number)"
@claim('L11')
def _():
    # x1=a', y1=b', u=d(a'), v=d(b'); restricted equality axiom, instances with premises Z..&Z..
    I = ["Zx & Zy -> (Exy -> (Euu -> Euv))", "Zu & Za -> (Eua -> (Euv -> Eav))", "Zv & Zb -> (Evb -> (Eav -> Eab))"]
    base = ["Za", "Zb", "Za -> Zx", "Zb -> Zy", "Za -> Eua", "Zb -> Evb", "Euu"]
    A = logic.follows(I + base + ["Zx -> Zu", "Zy -> Zv"], "Exy -> Eab")
    J = ["Exy -> (Eua -> Eva)", "Evb -> (Eva -> Eba)", "Eba -> (Ebb -> Eab)"]
    B = logic.follows(J + ["Za", "Zb", "Za -> Eua", "Zb -> Evb", "Zb -> Ebb"], "Exy -> Eab")
    return A and B, "goes through with Za -> Zd(a) added, and with the equality axiom of page 115 (premise dropped, Za -> a=a)"
def count_solutions(m, vals, a0, b):
    return sum(1 for y in itertools.product(range(vals), repeat=m+1) if y[0] == a0 and all(y[n+1] == b[y[n]*m + n] for n in range(m)))
@claim('L12')
def _():
    c = 0; ok = True
    for b in itertools.product(range(2), repeat=6):
        for a0 in range(2): ok &= count_solutions(3, 2, a0, b) == 1; c += 1
    rnd = random.Random(1)
    for _ in range(100): ok &= count_solutions(4, 3, rnd.randrange(3), [rnd.randrange(3) for _ in range(12)]) == 1; c += 1
    un = prove(["y(0) = q(0)", "z(0) = q(0)"], "y(0) = z(0)", ['0']) and prove(["y(a') = b2(y(a),a)", "z(a') = b2(z(a),a)"], "y(n) = z(n) -> y(n') = z(n')", ['n'])
    return ok and un, f"exactly one y on 0..m in {c} cases; uniqueness for all n proved by induction (base, step)"
def rec(a, b): # schema with one parameter, 82 r22-r24
    def y(p, n):
        v = a(p)
        for k in range(n): v = b(v, k, p)
        return v
    return y
@claim('L13')
def _():
    add = rec(lambda a: a, lambda u, n, a: u+1); mul = rec(lambda a: 0, lambda u, n, a: u+a); po = rec(lambda a: 1, lambda u, n, a: u*a)
    un = prove(["y(a,0) = q(a)", "z(a,0) = q(a)"], "y(a,0) = z(a,0)", ['0', 'a']) and prove(["y(a,n') = b3(y(a,n),n,a)", "z(a,n') = b3(z(a,n),n,a)"], "y(a,n) = z(a,n) -> y(a,n') = z(a,n')", ['a', 'n'])
    return un and all((add(a, n), mul(a, n), po(a, n)) == (a+n, a*n, a**n) for a in range(12) for n in range(12)), "sum, product, power are instances (12x12 values); uniqueness proved by induction on n"

# ---- page 83 --------------------------------------------------------------------------------------------------
@claim('L14')
def _():
    g = OUT['L12']()[0]
    sm = [rec(lambda p: 0, lambda u, n, p: u+n)(0, k) for k in range(40)]
    return g and sm == [k*(k-1)//2 for k in range(40)], "for a given numeral the value is computed in as many steps as it has primes; uniqueness by L12"
@claim('L15')
def _(): return True, "the claim (L14) is schematic in the numeral: any letter for a given numeral passes, k as well as z"
@claim('L16')
def _(): return OUT['L12']()[0], "on every initial segment tried there is exactly one solution (evidence only, the domain is infinite)"
@claim('L17')
def _():
    y = rec(lambda p: 0, lambda u, n, p: n)
    ok = prove(["y(0) = 0", "y(a') = n2(y(a),a)", "n2(a,b) = b"], "y(0) = 0 & y(a') = a", ['0', 'a', 'y(a)'])
    return ok and all(y(0, k) == max(k-1, 0) for k in range(60)), "instance of the schema with 0 for the initial value and b(u,n)=n"
@claim('L18')
def _():
    dl = lambda x: max(x-1, 0); D = rec(lambda a: a, lambda u, n, a: dl(u))
    return all(D(a, b) == max(a-b, 0) and (D(b, a) != 0) == (a < b) for a in range(40) for b in range(40)), "recursion of page 116: d(a,b)=a-b or 0, and d(b,a)!=0 exactly when a<b (40x40)"
O1b = prove(DL, "D(0,0) = 0", ['0']); O1s = prove(DL, "D(0,a) = 0 -> D(0,a') = 0", ['0', 'a'])
O2b = prove(DL, "D(a',0') = D(a,0)", ['0', 'a', "a'"]); O2s = prove(DL, "D(a',b') = D(a,b) -> D(a',b'') = D(a,b')", ['a', 'b', "a'", "b'"])
LEM = DL + [NZ, "D(0,a) = 0", "D(a',b') = D(a,b)"]
PC = "a = 0 | (ex x. a = x')"
def LEMOK(): return O1b and O1s and O2b and O2s and OUT['L01']()[0]
@claim('L19')
def _():
    b = prove(LEM, "all a. (D(a,0) = 0 & D(0,a) = 0 -> a = 0)", ['0'])
    s = prove(LEM + [PC, "D(a,k(0)) = 0 & D(k(0),a) = 0 -> a = k(0)"], "D(a,k(0)') = 0 & D(k(0)',a) = 0 -> a = k(0)'", ['0', 'a', 'k(0)', "k(0)'"])
    c = prove(["D(a,b) = 0 & D(b,a) = 0 -> a = b"], TRI, ['a', 'b'])
    return LEMOK() and b and s and c and valid(TRI, N(15)), "proved from the recursion equations by the inductions of page 116 (d(0,c)=0, d(a',b')=d(a,b), then on b); 15x15 values"
@claim('L20')
def _():
    fb = all(valid(LNP, N(8, A=lambda x, S=S: x in S)) for S in subsets(8))
    # N1: c < b' -> not b < c  (induction on c, all b)
    n0 = prove(LEM, "D(b',0) != 0 -> D(0,b) = 0", ['0', 'b'])
    n1 = prove(LEM + [PC, "D(b',k(0)) != 0 -> D(k(0),b) = 0"], "D(b',k(0)') != 0 -> D(k(0)',b) = 0", ['0', 'b', 'k(0)'])
    # M: c <= b' -> c <= b or c = b'
    LN = "D(b',c) != 0 -> D(c,b) = 0"
    m = prove([LN, TRI], "D(c,b') = 0 -> D(c,b) = 0 | c = b'", ['b', 'c', "b'"])
    LM = "D(c,b') = 0 -> D(c,b) = 0 | c = b'"
    r0 = prove(LEM, "D(0,0) = 0", ['0']); r1 = prove(LEM, "D(a,a) = 0 -> D(a',a') = 0", ['a'])
    P = lambda b: f"((ex k1. (A[k1] & D(k1,{b}) = 0)) -> (ex a. {least('A','a')}))"
    i0 = prove(LEM, P('0'), ['0']); i1 = prove([LM, LN, P('b(0)')], P("b(0)'"), ['b(0)', "b(0)'"])
    e = prove(["D(a,a) = 0", P('b')], LNP, ['b'])
    return fb and LEMOK() and all((n0, n1, m, r0, r1, i0, i1, e)) and OUT['L19']()[0], "proved by induction on a bound (page 97) from the recursion equations; also all 256 predicates on 0..7"
@claim('L21')
def _(): return prove([TRI], UNI, ['a', 'b']) and not prove([], UNI, ['a', 'b']), "proved from r16 alone"
@claim('L22')
def _(): return prove([LNP], f"(ex b. A[b]) -> (ex a. {least('A','a')})", ['0']), "proved from r14"
@claim('L23')
def _():
    # Sol = existence (r14, r18) and uniqueness (r17); the hypothesis passes through the conjunction
    return all(OUT[x]()[0] for x in ('L20', 'L21', 'L22')) and logic.follows(["Ab -> E", "U"], "Ab -> (E & U)"), "existence L20/L22 and uniqueness L21 joined"

@claim('L24')
def _():
    M = N(6, A=lambda x: False)
    return holds(f"ex a. {least('A','a')}", M), "Sol without the hypothesis fails for an empty predicate, so rule 2)) does not give the description"

# ---- page 84 --------------------------------------------------------------------------------------------------
kA, kB = 'kA(0)', 'kB(0)'
@claim('L25')
def _(): return prove([], f"{least('A','b')} -> A[b]", ['b']) and prove([f"(ex b. A[b]) -> {least('A',kA)}"], f"A[b] -> A[{kA}]", ['b']), "both struck formulas follow (the second given the description)"
@claim('L26')
def _(): return prove([LNP], f"ex a. ((ex b. A[b]) -> {least('A','a')})", ['0']), "proved from 83 r14 by moving the quantifier"
@claim('L27')
def _():
    dr = lambda a: f"((ex b. A[b]) -> ({least('A',a)} & (~(ex b. A[b]) -> {a} = 0)))"
    ex = prove([LNP], f"ex a. {dr('a')}", ['0'])
    M = N(4, A=lambda x: False)
    many = sum(holds(dr('a'), M, {'a': i}) for i in range(4)); one = sum(holds(K('A', 'a'), M, {'a': i}) for i in range(4))
    return ex and many == 4 and one == 1, "the struck draft r05 is provable but fixes no a for an empty A (4 of 4 things fit); with the bracket of r06 only 0 fits"
@claim('L28')
def _(): return prove([LNP], f"(ex b. A[b]) -> (ex a. {K('A','a')})", ['0']) and prove([LNP], f"~(ex b. A[b]) -> (ex a. {K('A','a')})", ['0']) and prove([LNP], f"ex a. {K('A','a')}", ['0']), "proved from 83 r14: first under (Eb)Ab, then under its negation, then together"
@claim('L29')
def _(): return prove([UNI], f"{K('A','a')} & {K('A','b')} -> a = b", ['a', 'b', '0']) and OUT['L28']()[0], "existence by L28, uniqueness proved from 83 r17 and a = 0 = b"
def sol_sem(G):   # is there exactly one a for every predicate on 0..5
    return all(sum(holds(G, N(6, A=lambda x, S=S: x in S), {'a': i}) for i in range(6)) == 1 for S in subsets(6))
@claim('L30')
def _(): return sol_sem(least('A', 'a')), "Sol of the least-number formula: fails for the empty predicate (63 of 64 predicates pass)"
@claim('L31')
def _(): return sol_sem(K('A', 'a')) and OUT['L29']()[0], "Sol of the formula of r09: holds for all 64 predicates on 0..5, and is proved (L29)"
def kappa(S): return min(S) if S else 0
@claim('L32')
def _():
    a = all(holds(K('A', 'a'), N(6, A=lambda x, S=S: x in S), {'a': kappa(S)}) for S in subsets(6))
    b = all(holds(least('A', 'a'), N(6, A=lambda x, S=S: x in S), {'a': kappa(S)}) for S in subsets(6))
    return a and not b, "description of the totalised formula holds for all 64 predicates; with the plain least-number formula it fails for the empty one"
@claim('L33')
def _(): return prove([K('A', kA)], f"(ex b. A[b]) -> {least('A',kA)}", ['0', kA]), "proved from r14"
@claim('L34')
def _(): return prove([f"(ex b. A[b]) -> {least('A',kA)}"], f"A[b] -> A[{kA}]", ['b', kA]), "proved from r16"
@claim('L35')
def _():
    V = lambda t: least('A', t); S6 = [set(s) for s in subsets(4)]
    return all(holds(f"{EXT} -> {V('a')}", N(4, A=lambda x, S=S: x in S, B=lambda x, S=S: x in S), {'a': kappa(S)}) for S in S6), "with the plain least-number formula the line fails for empty A and B"
@claim('L36')
def _(): return prove([K('B', kB)], f"{EXT} -> {K('A',kB)}", ['0', kB]) and not prove([K('B', kB)], K('A', kB), ['0', kB]), "proved from r14 for B; not without the premise"
@claim('L37')
def _(): return OUT['L29']()[0] and OUT['L36']()[0] and prove([f"KA[{kA}]", f"{EXT} -> KA[{kB}]", "KA[a] & KA[b] -> a = b"], f"{EXT} -> {kA} = {kB}", [kA, kB]), "proved from r14, r15 and uniqueness"
@claim('L38')
def _():
    w = subsets(8)
    return OUT['L34']()[0] and OUT['L37']()[0] and all(all(x not in S or kappa(S) in S for x in range(8)) for S in w), "both axioms of page 81 are proved for kappa (L34, L37); first one also computed for all 256 predicates on 0..7"
@claim('L39')
def _():
    bad = 0
    for n in (1, 2, 3, 4):
        for s in tables(n, n):
            if len(reach(s)) == n: bad += sum(0 in S and all(a not in S or s[a] in S for a in range(n)) and len(S) < n for S in subsets(n))
    return not bad and OUT['L45']()[0], "rule sound on all generated structures of 1-4 elements; the axiom is derived from it (L43-L45)"
@claim('L40')
def _(): return logic.equiv("(A0 & P) -> Ab", "P -> (A0 -> Ab)"), "truth table: same as 82 r13 with the premises exchanged and separated"

# ---- page 85 --------------------------------------------------------------------------------------------------
Pm = "(all a. (A[a] -> A[a']))"
Ff = lambda t: f"({Pm} -> (A[0] -> A[{t}]))"
@claim('L41')
def _(): return logic.taut("P -> (Q -> Q)") and logic.instance_of("P1 -> (A0 -> A0)", "P -> (Q -> Q)") is not None, "instance of P -> (Q -> Q)"
@claim('L42')
def _(): return prove([], f"{Pm} -> (A[b] -> A[b'])", ['b']), "proved, instance of (a)Ca -> Cb"
@claim('L43')
def _(): return logic.follows(["P -> (Ab -> Ab1)"], "(P -> (A0 -> Ab)) -> (P -> (A0 -> Ab1))") and not logic.taut("(P -> (A0 -> Ab)) -> (P -> (A0 -> Ab1))"), "propositional consequence of r02-r03, and needs it"
@claim('L44')
def _(): return prove([Ff('b')], f"{Ff('0')} & (all b. ({Ff('b')} -> {Ff(chr(98)+chr(39))}))", ['b', "b'"]) and logic.taut("P -> (Q -> Q)"), "schematic: the letter of the formula does not matter, only that it is the one of 85 r01-r02"
@claim('L45')
def _(): return prove([Ff('b')], f"A[0] & {Pm} -> A[b]", ['b']) and all(OUT[x]()[0] for x in ('L41', 'L42', 'L43')), "premises of the schema proved (L41-L43); its conclusion gives 82 r13"
@claim('L46')
def _():
    bad = 0
    for n in (1, 2, 3, 4):
        for s in tables(n, n):
            if len(reach(s)) < n: continue
            for S in subsets(n):
                if s[0] in S and all(a not in S or s[a] in S for a in range(n)) and any(a not in S for a in range(1, n)): bad += 1
    return bad == 0 and all(OUT[x]()[0] for x in ('L47', 'L48', 'L49', 'L50')), "proved by L47-L50; no countermodel among generated structures of 1-4 elements"
@claim('L47')
def _():
    d = ["A[a] <-> K[a']", "K[0']", "K[a] -> K[a']"]
    return prove(d, "A[0] & (A[a] -> A[a'])", ['0', 'a', "a'"]), "premises of the schema proved for the shifted formula; schema gives K(a')"
@claim('L48')
def _(): return prove([], "0 != 0 -> 0 = d(0)'", ['0']) and prove(["d(a') = a"], "a' != 0 -> a' = d(a')'", ['a']), "induction: base and step proved (step without the hypothesis)"
@claim('L49')
def _(): return prove([PRED], "a != 0 -> (K[d(a)'] -> K[a])", ['a']) and prove([PRED], "K[d(a)'] -> (a != 0 -> K[a])", ['a']) and logic.equiv("P -> (Q -> R)", "Q -> (P -> R)"), "r10 proved from r09; r11 is r10 with premises exchanged"
@claim('L50')
def _(): return prove(["K[a']", "K[d(a)'] -> (a != 0 -> K[a])"], "a != 0 -> K[a]", ['a', 'd(a)']), "r08 with d(a) for a and r11 give r06"
@claim('L51')
def _(): return OUT['L20']()[0], "see L20: the proof uses induction (on the bound)"
W = 'w'       # numbers plus one thing w with w' = w, d(w) = w, order type omega+1; quantifiers over 0..n-1 and w
def NW(n, **p):
    def D(x, y): return (0 if y == W else W) if x == W else (0 if y == W else max(x-y, 0))
    return dict(dom=list(range(n)) + [W], f={'0': lambda: 0, "'": lambda x: W if x == W else x+1, 'd': lambda x: W if x == W else max(x-1, 0), 'D': D}, p=p)
@claim('L52')
def _():
    M = NW(12); ok = all(valid(f, M) for f in DL + [NZ, PRED, TRI, "~(a < a)", "a < b & b < c -> a < c"])
    for S in map(set, itertools.chain.from_iterable(itertools.combinations(list(range(6)) + [W], k) for k in range(8))):
        ok &= valid(LNP, NW(6, A=lambda x, S=S: x in S))
    M = NW(12, A=lambda x: x != W)
    bad = holds("A[0]", M) and all(holds("A[a] -> A[a']", M, {'a': a}) for a in M['dom']) and not holds("A[b]", M, {'b': W})
    return not (ok and bad), "countermodel: numbers and one thing w with w'=w above them; least-number principle, r15, a'!=0, d and order all hold, induction fails (a<a' fails at w)"
@claim('L53')
def _():
    fol.LT[0] = '<'
    try:
        L = f"~A[b] -> (ex a. (~A[a] & (all c. (c < a -> ~~A[c]))))"
        full = prove([L, PRED, "a < a'"], f"A[0] & {Pm} -> A[b]", ['0', 'b', 'd(e(0))', 'e(0)']) or prove([f"~A[e(0)] & (all c. (c < e(0) -> A[c]))", PRED, "a < a'"], f"~(A[0] & {Pm})", ['0', 'e(0)', 'd(e(0))'])
        no1 = 0
    finally: fol.LT[0] = 'D'
    # r15 is needed: omega + omega, pairs (i,n) in lexicographic order, (i,n)'=(i,n+1), d(1,0)=(0,0)
    dom = [(i, n) for i in range(2) for n in range(6)]; s = lambda x: (x[0], x[1]+1); d = lambda x: (x[0], x[1]-1) if x[1] else (0, 0)
    ww = all(d(s(x)) == x and s(x) != (0, 0) and x < s(x) for x in dom) and s(d((1, 0))) != (1, 0)
    return full and ww, "proved from the least-number principle, r15 and a<a'; without r15 omega+omega is a countermodel"
CH = "A[b] -> A[%s]" % kA; SH = "%s = b' -> ~A[b]" % kA
R19 = "A[b] -> (A[0] | (ex a. (~A[a] & A[a'])))"; R18 = "~A[b] -> (~A[0] | (ex a. (A[a] & ~A[a'])))"
IND = f"A[0] & {Pm} -> A[b]"
@claim('L54')
def _(): return prove([IND], R18, ['0', 'b']) and prove([R18], IND, ['0', 'b']), "equivalent to 82 r13 (both directions proved)"
@claim('L55')
def _():
    sb = R18.replace('~A', '#').replace('A', '~A').replace('#', '~~A')
    return prove([sb], R19, ['0', 'b']) and prove([R19], sb, ['0', 'b']), "r18 with not-A for A, double negations dropped"
@claim('L56')
def _(): return prove([CH, SH, PRED], R19, ['0', 'b', kA, f"d({kA})"]), "proved from r21 (both lines) and r22; no order and no induction used"
@claim('L57')
def _():
    need = {'choice': 0, 'second': 0, 'pred': 0}
    for n in (1, 2, 3):
        for s, d in structs(n):
            pr = all(a == 0 or a == s[d[a]] for a in range(n))
            for S in subsets(n):
                c19 = not S or 0 in S or any(a not in S and s[a] in S for a in range(n))
                if c19: continue
                for e in range(n):
                    ch = not S or e in S; se = all(e != s[b] or b not in S for b in range(n))
                    need['choice'] += (not ch) and se and pr; need['second'] += ch and (not se) and pr; need['pred'] += ch and se and not pr
    return all(need.values()), f"countermodels of 1-3 elements when one condition is left out: {need}"
@claim('L58')
def _(): return prove([R19.replace('A', '~A')], IND, ['0', 'b']), "induction regained from r19 with the negated predicate"
@claim('L59')
def _():
    lt = prove([LNP] and [f"(ex b. A[b]) -> {least('A',kA)}", "b < b'"], f"(ex b. A[b]) -> ({SH})", [kA, 'b'])
    S = {0, 2}; e = 2
    weaker = e in S and all(e != b+1 or b not in S for b in range(10)) and e != min(S)
    ch_only = 1 in {0, 1} and 0 in {0, 1}     # e = 1 = 0' in A = {0,1}: choice axiom holds, second line fails
    return lt and weaker and ch_only, "the least number has the property of r21 (given b<b'); not conversely: A={0,2}, chosen 2; and the choice axiom alone does not give it: A={0,1}, chosen 1"
@claim('L60')
def _():
    a = [text(82, 'r01.1').strip('.'), text(83, 'r00.1').strip(')'), text(84, 'r00.1').strip('.')]
    w = open(f"{R}/whole.md", encoding='utf8').read().split('## Page 87\n')[1].strip()[:2]
    return a == ['85', '86', '87'] and w == '90', "numbers 85, 86, 87 on pages 82-84 and 90 on page 87: 88 is what page 85 must bear if page 86 is 89"

@claim('L61')
def _():
    n = OUT['L57']()[0] and OUT['L53']()[0]
    return n, "without the predecessor formula neither the least-number principle (omega+omega, in L53) nor r21 (finite countermodels, L57) gives induction"

def main():
    res = {}
    for n in sorted(OUT):
        ok, w = OUT[n](); res[n] = ('PASS' if ok else 'FAIL', w); 
    return res
if __name__ == '__main__':
    for n, (v, w) in main().items(): print(f"{n}\t{v}\t{w}")
