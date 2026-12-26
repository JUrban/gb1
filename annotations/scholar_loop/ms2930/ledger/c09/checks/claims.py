# one function a claim; read into run_all.py
R = lambda p, *rk: [S(p, *(x if isinstance(x, tuple) else (x,))) for x in rk]

# ---- page 34
@claim("L01")
def _(): return step(R(34, 1, 2), S(34, 3), S(34, 5))
@claim("L02")
def _(): return all(map(trivial, R(34, 7, 8))), "consequent in the antecedent, r07, r08"
@claim("L03")
def _(): return step(R(34, 7, 8), S(34, 9), S(34, 11))
@claim("L04")
def _(): return all(map(trivial, R(34, 12, 13, 14))), "consequent in the antecedent, r12-r14"
@claim("L05")
def _(): return step(R(34, 12, 13, 14), S(34, 15), S(34, 17))
@claim("L06")
def _(): return step(R(34, 18, 17), S(34, 19), S(34, 21))
@claim("L07")
def _():
    m = R(34, 7, 8, 12, 13, 14, 17, 18); g = R(34, 1, 2, 3); mj = R(34, 9, 15, 19)
    ok = all(x[0] == S(34, 21)[0] for x in m) and set(mj) == set(g) and S(34, 21) == S(34, 5)
    return ok, "7 minors all with antecedent abcd, majors = the three given sentences, same conclusion as r05"
@claim("L08")
def _(): return all(map(trivial, R(34, 24, 25))), "r24, r25"
@claim("L09")
def _(): return collect(R(34, 24, 25), S(34, 27, 1))
@claim("L10")
def _(): return chain(S(34, 27, 1), S(34, 27, 2), S(34, 28))
@claim("L11")
def _():
    U = S(34, 5)[0]; mid = (U, "bcd"); t = [(U, x) for x in "bcd"]
    ok = all(map(trivial, t)) and collect(t, mid)[0] and chain(mid, S(34, 15), S(34, 29))[0]
    return ok, "abcd->b,c,d collect to abcd->bcd, chain with bcd->s gives r29"
@claim("L12")
def _(): return collect([S(34, 28), S(34, 29)], S(34, 31))
@claim("L13")
def _(): return chain(S(34, 31), S(34, 32), S(34, 34))
@claim("L14")
def _():
    n = 0; els = "abcrs"
    sub = [frozenset(c) for k in range(1, 4) for c in itertools.combinations(els, k)]
    for M in sub:                                   # major M -> w
        for k in range(1, len(M) + 1):
            for heads in itertools.combinations(sorted(M), k):
                for us in itertools.product([s for s in sub if len(s) <= 2], repeat=k):
                    mins = list(zip(us, heads)); U, w = syl(mins, (M, "w")); n += 1
                    T = {(U, x) for x in U}         # trivial sentences with antecedent U
                    for u, h in mins:               # collecting, then chain
                        if u <= {v for _, v in T}: T.add((U, h))
                    if not M <= {v for _, v in T}: return False, f"fails at {mins}, {M}"
    return True, f"{n} syllogisms (5 elements, 1-3 minors): each is replaced by common-antecedent steps = collecting + chain"

# ---- page 35
@claim("L15")
def _(): return step(R(35, 5, 6, 7), S(35, 8), S(35, 10))
for n_, (sr, pi) in enumerate([(5, 1), (6, 2), (7, 3), (8, 4)]):
    def mk(sr=sr, pi=pi):
        return nested(35, sr) == PR[pi], f"nested form of r{sr:02d} and P{pi} the same formula: {Lg.show(PR[pi])}"
    claim(f"L{16 + n_}")(mk)
@claim("L20")
def _(): return nested(35, 10) == K, f"nested form of r10 and the formula named K the same: {Lg.show(K)}"
@claim("L21")
def _():
    a, e = nestset(K)
    return a == [PR[i] for i in range(5, 12)] and sorted(PR) == list(range(1, 12)), "P5..P11 = antecedents of K in order; 11 premises"
@claim("L22")
def _(): ix = idx(35, 19); return from_idx(ix, "T") and minimal(ix, "T"), f"T by detachment from P{ix}, none superfluous"
@claim("L23")
def _():
    ix = idx(35, 20); ok = from_idx(ix, "S")
    one = [tuple(ix[:i] + [j] + ix[i + 1:]) for i in range(len(ix)) for j in range(1, 12) if j not in ix]
    good = [x for x in one if from_idx(x, "S")]
    fol = Lg.follows([PR[i] for i in ix], "S")
    return ok, f"P{ix}: S not by detachment, not even a two-valued consequence ({fol}); repairs with one index changed: {good}"
@claim("L24")
def _(): ix = idx(35, 21); return from_idx(ix, "R") and minimal(ix, "R"), f"R by detachment from P{ix}, none superfluous"
@claim("L25")
def _():
    ix = idx(35, 22); ex = [Lg._f(x) for x in "RST"]
    return from_idx(ix, "V", ex) and minimal(ix, "V", ex), f"V by detachment from P{ix}, R, S, T"
@claim("L26")
def _():
    ok = Lg._f("V") in detach(PR.values()); need = all(Lg._f("V") not in detach([PR[j] for j in PR if j != i]) for i in PR)
    return ok and need, "V reached from P1..P11 by detachment alone; every one of the 11 is needed"
@claim("L27")
def _():
    def right(f):
        while f[0] == "imp":
            if f[1][0] != "var": return False
            f = f[2]
        return f[0] == "var"
    X = imp([PR[i] for i in range(1, 12)], Lg._f("V"))
    # three-valued table of page 24: w designated, w->A = A, A->w = w, f->A = w, A->A = w, u->f = f
    t = {(x, y): ("w" if x == y or x == "f" or y == "w" else y) for x in "wfu" for y in "wfu"}
    mt = Lg.matrix_taut(X, {"imp": t}, "w", "wfu")
    return all(map(right, PR.values())) and Lg.taut(X) and mt is None, "all P_i variables or right-bracketed; formula identical; value w throughout in the table of page 24"
@claim("L28")
def _():
    X = imp([PR[i] for i in range(1, 12)], Lg._f("V")); Y = imp([PR[i] for i in range(1, 5)], K)
    fr = P[35][24]; pat = r"\mathfrak{P}_1 \to (\mathfrak{P}_2 \to (\mathfrak{P}_3 \to (\mathfrak{P}_4 \to \mathfrak{K})))"
    return X == Y and pat in fr, "r23 written out and r24 with K written out are the same formula sign for sign"
@claim("L29")
def _():
    n = 0; els = "ABCRS"
    sub = [c for k in range(1, 4) for c in itertools.combinations(els, k)]
    for M in sub:
        for k in range(1, len(M) + 1):
            for heads in itertools.combinations(M, k):
                for us in itertools.product([s for s in sub if len(s) <= 2], repeat=k):
                    acc = [x for x in M if x not in heads]; n += 1
                    pr = [imp([("var", x) for x in u], ("var", h)) for u, h in zip(us, heads)] + [imp([("var", x) for x in M], ("var", "W"))]
                    pr += [("var", x) for x in set(itertools.chain(acc, *us))]
                    if ("var", "W") not in detach(pr): return False, f"{us} {heads} {M}"
    return True, f"{n} syllogisms (5 elements, 1-3 minors): consequent reached by detachment alone from minors, major and antecedent"
@claim("L30")
def _():
    s = "(A -> (B -> (E -> (F -> T)))) -> ((B -> (C -> (D -> S))) -> ((A -> (B -> R)) -> (R -> (S -> (T -> (U -> V))))))"
    X = Lg._f(s); same = X == imp([PR[1], PR[2], PR[3]], PR[4]); c = Lg.counter(X)
    return same and c is None, f"is P1->(P2->(P3->P4)): {same}; identical: {c is None} (counter-assignment exists: {c is not None}); the conclusion K is missing"

# ---- page 36
@claim("L31")
def _(): return step([S(36, 3), S(36, 4, 2)], S(36, 6), S(36, 9))
@claim("L32")
def _():
    a, b = step([S(36, 4, 1), S(36, 5), S(36, 8)], S(36, 10), S(36, 12)); return a and S(36, 9) == S(36, 10), b + "; major r10 = derived r09"
@claim("L33")
def _(): return step([S(36, 13), S(36, 17)], S(36, 19), S(36, 22))
@claim("L34")
def _(): return step([S(36, 24), S(36, 26, 1)], S(36, 27), S(36, 30, 1))
@claim("L35")
def _():
    a, b = step([S(36, 31, 1), S(36, 33)], S(36, 36, 1), S(36, 38)); return a and S(36, 31, 1) == S(36, 22) and S(36, 33) == S(36, 30, 1), b + "; minors = r22, r30.1"
@claim("L36")
def _(): return all(map(trivial, [S(36, 14), S(36, 16), S(36, 23), S(36, 25), S(36, 26, 2), S(36, 31, 2), S(36, 32)])), "7 sentences, consequent in the antecedent"
@claim("L37")
def _(): return step([S(36, 14), S(36, 16)], S(36, 18), S(36, 21))
@claim("L38")
def _(): return step([S(36, 23), S(36, 25), S(36, 26, 2)], S(36, 28), S(36, 30, 2))
@claim("L39")
def _(): return step([S(36, 31, 2), S(36, 32)], S(36, 34), S(36, 36, 2))
@claim("L40")
def _(): return step([S(36, 36, 2), S(36, 39, 1)], S(36, 39, 2), S(36, 40))
@claim("L41")
def _(): return step([S(36, 41), S(36, 42, 1)], S(36, 42, 2), S(36, 43))
@claim("L42")
def _(): return step([S(36, 43), S(36, 45, 1)], S(36, 45, 2), S(36, 45, 3))
AX = lambda: {S(36, 4, 1), S(36, 5), S(36, 8), S(36, 3), S(36, 4, 2), S(36, 6)}
LEFT = lambda: [([S(36, 13), S(36, 17)], S(36, 19)), ([S(36, 24), S(36, 26, 1)], S(36, 27)), ([S(36, 31, 1), S(36, 33)], S(36, 36, 1))]
RIGHT = lambda: [([S(36, 14), S(36, 16)], S(36, 18)), ([S(36, 23), S(36, 25), S(36, 26, 2)], S(36, 28)), ([S(36, 31, 2), S(36, 32)], S(36, 34)),
                 ([S(36, 36, 2), S(36, 39, 1)], S(36, 39, 2)), ([S(36, 41), S(36, 42, 1)], S(36, 42, 2)), ([S(36, 43), S(36, 45, 1)], S(36, 45, 2))]
FIRST = lambda: [([S(36, 3), S(36, 4, 2)], S(36, 6)), ([S(36, 4, 1), S(36, 5), S(36, 8)], S(36, 10))]
@claim("L43")
def _():
    a = AX(); old = [sh(M) for m, M in FIRST() if M not in a]; new = [sh(M) for m, M in LEFT() + RIGHT() if M not in a]
    return old == ["rst->w"] and not new and S(36, 38) == S(36, 45, 3) == S(36, 12), f"derived majors: first figure {old}, left column and right column {new}; same end sentence"
@claim("L44")
def _():
    n = m = 0
    for ax in all_systems(3):
        n += 1; m += closure(ax, 3) == brute_closure(ax, 3)
    rnd = random.Random(34); nt = [(U, v) for U in subsets(4) for v in range(4) if not U >> v & 1]; k = 0
    for _ in range(150):
        ax = rnd.sample(nt, rnd.randint(1, 8)); k += closure(ax, 4) == brute_closure(ax, 4)
    return n == m and k == 150, f"all {n} axiom systems on 3 elements and 150 drawn on 4: majors only axioms reaches everything the full rules reach ({m}, {k})"
@claim("L45")
def _():
    m = [S(36, 36, 2), S(36, 39, 1)]; M = S(36, 39, 2); c = syl(m, M)
    der = {x for x in "rtv" if closure_letters(AX(), S(36, 12)[0], x)}
    return "not checkable", f"the letter is covered; the inference above the line gives only {sh(c)}; abcd->x derivable for x in {sorted(der)}: a cancelled r or t is no conclusion here, a cancelled v would be right"
def closure_letters(ax, U, x):
    U = set(U)
    while True:
        new = {v for W, v in ax if W <= U} - U
        if not new: return x in U
        U |= new

# ---- page 37
@claim("L46")
def _():
    a = AX(); der = set()
    def kind(cols):
        bad = []; d = set()
        for m, M in cols:
            bad += [sh(x) for x in m if not trivial(x) and x not in d] + [sh(M) + "(major)" for _ in [0] if M not in a]; d.add(syl(m, M))
        return bad
    l, r = kind(LEFT()), kind(RIGHT())
    return not r, f"right column: exceptions {r}; first version, both columns: minors neither trivial nor derived {l}"
SEC = lambda: [([S(37, 4), S(37, 5)], S(37, 6)), ([S(37, 8), S(37, 9), S(37, 10)], S(37, 7))]
@claim("L47")
def _():
    a = AX(); m = [x for ms, M in SEC() for x in ms]
    return all(x in a for x in m), f"{len(m)} minors, all among the axioms of page 36"
@claim("L48")
def _():
    a = AX(); al = lambda c: all(x in a for ms, M in c for x in ms)
    same = [(set(m), M) for m, M in SEC()] == [(set(m), M) for m, M in FIRST()]
    return same and (al(FIRST()), al(LEFT()), al(RIGHT())) == (True, False, False), "r04-r10 = first figure of page 36, inference for inference; of the three proofs there only this one has axioms as minors throughout"
@claim("L49")
def _(): return step([S(37, 4), S(37, 5)], S(37, 6), S(37, 7))
@claim("L50")
def _():
    c = syl([S(37, 8), S(37, 9), S(37, 10)], S(37, 7)); has = [x for x in forms(37, 12) if "\\to" in x]
    return bool(has) and S(37, 12) == c, f"r08-r10 with major r07 give {sh(c)}; text.md has after the line: {has or 'no formula'}"
@claim("L51")
def _():
    (m1, M1), (m2, M2) = SEC(); c = syl(m1, M1)
    return M2 == c and not accessory(m2, M2), f"conclusion {sh(c)} of the first inference is the major of the second"
@claim("L52")
def _():
    n = bad = 0
    for ax in all_systems(3):
        n += 1; T = goclenian(ax, 3)
        for U, v in closure(ax, 3):
            if not U >> v & 1 and not any(W & U == W for W, w in T if w == v): bad += 1
    rnd = random.Random(37); nt = [(U, v) for U in subsets(4) for v in range(4) if not U >> v & 1]
    for _ in range(300):
        ax = rnd.sample(nt, rnd.randint(1, 8)); T = goclenian(ax, 4); n += 1
        bad += sum(1 for U, v in closure(ax, 4) if not U >> v & 1 and not any(W & U == W for W, w in T if w == v))
    return bad == 0, f"{n} axiom systems (all on 3 elements, 300 on 4): every non-trivial derivable sentence, or one with smaller antecedent, comes with axioms as minors only (accessory allowed)"
FAMS = {n: list(closed_families(n)) for n in (2, 3, 4)}
@claim("L53")
def _():
    bad = 0
    for n in FAMS:
        for fam in FAMS[n]:
            s = sentences(fam, n); bad += sum(abundant(x, s) != abundant_any(x, s) for x in s)
    return bad == 0, f"closed systems on 2, 3, 4 elements ({', '.join(str(len(FAMS[n])) for n in FAMS)}): one element added or several, the same sentences"
def inab(s): return [x for x in s if not triv(x) and not abundant_any(x, s)]
@claim("L54")
def _():
    n = 0; rnd = random.Random(17)
    for k in FAMS:
        for fam in FAMS[k]:
            s = sentences(fam, k); I = inab(s); rnd.shuffle(I); ax = strike(s, k, I); n += 1
            ok = closure(ax, k) == s and all(not reach([y for y in ax if y != x], x[0]) >> x[1] & 1 for x in ax)
            if not ok: return False, f"fails: {fam}"
    return True, f"{n} closed systems (all on 2-4 elements): striking dependent ones out of the inabundant sentences leaves an independent axiom system"
def avoid(ax, s):
    """are all inabundant non-trivial sentences of s derivable so that every derived sentence is inabundant?"""
    I = set(inab(s)); T = set(ax)
    while True:
        new = set()
        for G, w in I - T:
            for W, v in T:
                if v == w and all(G >> p & 1 or any(D & G == D and q == p for D, q in T) for p in range(4) if W >> p & 1): new.add((G, w)); break
        if not new: return I <= T, I - T
        T |= new
@claim("L55")
def _():
    n = 0; rnd = random.Random(18)
    for k in FAMS:
        for fam in FAMS[k]:
            s = sentences(fam, k)
            for _ in range(2):
                I = inab(s); rnd.shuffle(I); ax = strike(s, k, I); n += 1
                if not avoid(ax, s)[0]: return False, f"fails: {fam} {ax}"
    m = sum(avoid(ax, closure(ax, 3))[0] for ax in all_systems(3))
    ex = [(1, 1), (3, 2)]; s = closure(ex, 3); only = [x for x in ex if not abundant_any(x, s)]
    return m == 512, f"{n} independent inabundant axiom systems: no abundant sentence needed; {m} of 512 arbitrary axiom systems on 3 elements: no abundant sentence needed except as axiom; with axioms a->b, ab->w: a->w inabundant {(1, 2) in inab(s)}, derivable without the abundant axiom {bool(reach(only, 1) >> 2 & 1)}"
@claim("L56")
def _(): return Lg.equiv("A & B", "A & (A -> B)"), "A & B and A & (A->B) the same table"
@claim("L57")
def _():
    n, ok, ex = replace_test(lambda G, A, B: f_from([G], A) and f_from([G], B))
    return ok == n, f"'A und B ableitbar' (both from the other axioms G): {ok} of {n} cases independent"
@claim("L58")
def _():
    a = replace_test(lambda G, A, B: f_from([G, B], A)); b = replace_test(lambda G, A, B: f_from([G, B], A) and not f_from([G], A) and not f_from([G, A], B))
    c = replace_test(lambda G, A, B: f_from([G, A], B)); d = replace_test(lambda G, A, B: (f_from([G, B], A) or f_from([G, A], B)) and not f_from([G], A) and not f_from([G], B))
    return b[1] == b[0] > 0, f"'A aus B', A not from the others, B not from A: {b[1]} of {b[0]}; 'A aus B' without provisos {a[1]} of {a[0]}; 'B aus A' {c[1]} of {c[0]}; 'A oder B' {d[1]} of {d[0]}"
@claim("L59")
def _():
    f = Lg.follows(["B"], "A -> B"); t = Lg.counter("A -> B")
    s = [(0, 1), (1, 1)]
    return f and abundant_any((1, 1), s), f"A->B follows from B alone and arises from (empty)->B by adding A; A->B itself identical: {t is None}"
@claim("L60")
def _():
    given = S(34, 1); out = []
    for extra in "cd":
        g = (given[0] | {extra}, given[1]); a = syl([g, S(34, 2)], S(34, 3)) == S(34, 5); out.append((sh(g), a, g == S(34, 9), g in AX()))
    return given == S(34, 9) == S(34, 27, 2) and given in AX(), f"as read = r09 = r27.2 = premise of page 36; with a third letter (sentence, r05 follows, equals r09, premise of page 36): {out}"
@claim("L61")
def _():
    d = S(36, 32); t = (d[0], "t"); m = S(36, 31, 2)
    return syl([m, d], S(36, 34)) == S(36, 36, 2) and syl([m, t], S(36, 34)) is None, "with d the inference r31.2, r32; r34 gives r36.2; with t the major cd->t has no minor for d"
@claim("L62")
def _(): return "not checkable", "words outside the formulas; every calculation of L56-L59 is the same with either reading"
