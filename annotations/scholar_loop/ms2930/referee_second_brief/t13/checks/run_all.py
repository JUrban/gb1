"""Referee's own checks.  Own parser, substitution, detachment, tables; J07 alone takes the first reader's proof objects, as data."""
import os, re, sys, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__)); PR = os.path.join(HERE, "..", "proof", "checks")
sys.setrecursionlimit(100000)
n_ = 0
def J(ok, msg):
    global n_; n_ += 1; print(f"J{n_:02d} {'PASS' if ok else 'FAIL'} {msg}")
def parse(s):
    s = s.replace(" v ", "v").replace("->", ">").replace(" ", ""); i = 0
    def g():
        nonlocal i
        c = s[i]
        if c == "~": i += 1; return ("~", g())
        if c == "(":
            i += 1; a = g(); o = s[i]; i += 1; b = g(); assert s[i] == ")"; i += 1; return (o, a, b)
        m = re.match(r"[A-Z]\d*", s[i:]); i += len(m[0]); return m[0]
    r = g(); assert i == len(s), s; return r
def sb(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sb(x, m) for x in f[1:])
def let(f): return {f} if isinstance(f, str) else set().union(*map(let, f[1:]))
def ev(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return not ev(f[1], v)
    a, b = ev(f[1], v), ev(f[2], v); return {">": (not a) or b, "v": a or b, "/": not (a and b)}[f[0]]
def taut(f): L = sorted(let(f)); return all(ev(f, dict(zip(L, r))) for r in itertools.product((0, 1), repeat=len(L)))
I = lambda a, b: (">", a, b); N = lambda a: ("~", a); S_ = lambda a, b: ("/", a, b); n2 = lambda a: S_(a, a)
def det(maj, mi):                  # detachment in any of the three forms
    if maj[0] == ">" and maj[1] == mi: return maj[2]
    if maj[0] == "v" and maj[1] == N(mi): return maj[2]
    if maj[0] == "/" and maj[1] == mi and maj[2][0] == "/": return maj[2][2]
    raise ValueError("no detachment")
Kf, Sf, Nf = map(parse, ("(A->(B->A))", "((A->(B->C))->((A->B)->(A->C)))", "((~B->~A)->(A->B))"))
F = parse("((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))")
G = I(I(Kf, I(F, "T")), I("U", "T"))
P0 = parse("(A/(B/C))"); pi = lambda d: S_(d, S_(d, d)); Sig = parse("((E/B)/((A/E)/(A/E)))"); NIC = S_(P0, S_(pi("D"), Sig))
# J01 section 1 of answer.md, literally
def sec1():
    K1 = I(Kf, I(F, Kf)); ok = K1 == sb(Kf, {"A": Kf, "B": F})
    s1 = sb(G, {"T": Kf}); s2 = sb(G, {"A": Kf, "B": F, "T": Kf}); ok &= s2 == I(I(K1, I(F, Kf)), I("U", Kf))
    u = det(s2, sb(s1, {"U": F})); k = det(sb(u, {"U": u}), u); ok &= k == Kf
    a = sb(k, {"A": F, "B": "W"}); b = det(sb(k, {"A": a, "B": Kf}), a)
    c = det(sb(G, {"T": I("W", F)}), b); f = det(sb(det(sb(c, {"U": k}), k), {"W": k}), k); ok &= f == F
    s = det(sb(f, {"C": "P"}), sb(k, {"A": N("P"), "B": "Q"})); ok &= sb(s, {"P": "A", "Q": "B", "R": "C"}) == Sf
    t = I("A", I("A", "A")); g = sb(f, {"C": "B", "R": "B", "P": "A", "Q": t})   # t: a case of K
    H = I(N("B"), N("A")); X = g[1]; Y, r = g[2][1], g[2][2]; Z, e = r[1], r[2]
    # t is a theorem as a case of K; everything else by K, S
    pre = lambda h, q: det(sb(Sf, {"A": h, "B": q[1], "C": q[2]}), det(sb(Kf, {"A": q, "B": h}), q))
    syl = lambda p, q: det(pre(p[1], q), p)
    a1 = pre(N("B"), sb(Kf, {"A": N("A"), "B": t})); x = syl(a1, g)
    for m in (sb(Kf, {"A": "B", "B": t}), det(sb(Kf, {"A": t, "B": "A"}), t)):
        x = det(det(sb(Sf, {"A": H, "B": m, "C": x[2][2]}), x), det(sb(Kf, {"A": m, "B": H}), m))
    return ok and x == Nf
J(sec1(), "section 1 followed literally from the long formula: K, F, S, N come out")
def inst_of(f, sch, m=None):
    m = {} if m is None else m
    if isinstance(sch, str): return m.setdefault(sch, f) == f
    return not isinstance(f, str) and f[0] == sch[0] and len(f) == len(sch) and all(inst_of(x, y, m) for x, y in zip(f[1:], sch[1:]))
t = parse("(B->(C->B))")
J(not inst_of(I("A", t), Kf) and inst_of(I(t, I("A", t)), Kf), "1.6: A->t for a theorem t (t := K) is no case of K; t->(A->t) is, and one detachment gives A->t")
def sec2():
    i = lambda p, w, d="D": det(sb(NIC, {"A": p[1], "B": p[2][1], "C": p[2][2], "D": d, "E": w}), p)
    def ii(p):                       # V/(P/W) with P = a/(b/c) gives (W/pi)/V
        V, P, W = p[1], p[2][1], p[2][2]
        return det(i(i(sb(NIC, {"A": P[1], "B": P[2][1], "C": P[2][2], "E": "E"}), W), V), p)
    # in (ii) the axiom's own Sigma is not W: (i) on the axiom gives (W/pi)/((P/W)/(P/W)) for free W
    three = ii(sb(NIC, {"D": "G"})); ok = three == S_(S_(Sig, pi("D")), P0)
    one = sb(Sig, {"A": "D", "B": "D", "C": "D"}); W1 = S_(one, pi("D"))
    four = ii(sb(three, {"A": P0, "B": one, "C": pi("D")}))
    ok &= four[1] == S_(W1, pi("D")) and four[2][2] == pi("D")
    d = det(four, sb(three, {"A": "D", "B": "D", "C": "D"})); ok &= d == pi("D")
    six = i(sb(d, {"D": "A"}), "B"); ok &= six == S_(S_("B", "A"), n2(S_("A", "B")))
    im = lambda a, b: S_(a, n2(b)); seven = sb(im(P0, im(S_("E", "B"), S_("A", "E"))), {})
    ok &= sb(seven, {"C": "B", "E": n2("C")}) == im(im("A", "B"), im(S_(n2("C"), "B"), im("A", "C")))
    ok &= pi(n2("A")) == S_(n2("A"), im(n2("A"), "A")) 
    return ok
J(sec2(), "section 2, steps 1-6 followed literally from Nicod's formula: identity and the swap come out; the forms in 7, 8 agree")
# J04 the printed proofs, by own checker
def printed():
    AX = {"long": {"G": G}, "Lukasiewicz": {"L1": parse("((A->B)->((B->C)->(A->C)))"), "L2": parse("((~A->A)->A)"), "L3": parse("(A->(~A->B))")},
          "Nicod": {"Nic": NIC}, "Whitehead-Russell": {"T": parse("(~(A v A) v A)"), "Add": parse("(~A v (B v A))"), "Pe": parse("(~(A v B) v (B v A))"), "Su": parse("(~(~A v B) v (~(C v A) v (C v B)))")}}
    tr = {">": I, "/": lambda a, b: S_(a, n2(b)), "v": lambda a, b: ("v", N(a), b)}
    def goal(f, o): 
        if isinstance(f, str): return f
        if f[0] == "~": x = goal(f[1], o); return n2(x) if o == "/" else N(x)
        return tr[o](goal(f[1], o), goal(f[2], o))
    tot = 0; got = {}; ls = []; cur = None
    for l in open(os.path.join(PR, "proofs.txt"), encoding="utf8").read().splitlines():
        if l.startswith("=="): cur = l[3:].split(":")[0]; ls = []; o = {"Nicod": "/", "Whitehead-Russell": "v"}.get(cur, ">"); continue
        m = re.match(r"\s+([KSN]) is line (\d+)", l)
        if m: assert ls[int(m[2]) - 1] == goal({"K": Kf, "S": Sf, "N": Nf}[m[1]], o); got.setdefault(cur, set()).add(m[1]); continue
        num, f, why = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", l).groups(); f = parse(f); assert int(num) == len(ls) + 1
        if why.startswith("axiom"): ok = f == AX[cur][why[6:]]
        elif "detached" in why: a, b = map(int, re.findall(r"\d+", why)); ok = det(ls[a - 1], ls[b - 1]) == f
        else: a, m = why.split(", put "); ok = sb(ls[int(a) - 1], {k: parse(v) for k, v in (x.split(":=") for x in m.split(", "))}) == f
        assert ok, (cur, num); ls.append(f); tot += 1
    assert set(got) == set(AX) and all(len(v) == 3 for v in got.values()); return tot
try: r = printed(); J(True, f"proofs.txt: every line rechecked by own code, axioms typed in afresh, K, S, N in four systems [{r} lines]")
except Exception as e: J(False, f"proofs.txt: {type(e).__name__} {str(e)[:100]}")
# J05, J06: search for a table that would refute sufficiency (3 values)
V = range(3); R3 = [tuple(x) for x in itertools.product(V, repeat=3)]
TA = [parse(x) for x in ("(((A->B)->A)->A)", "(~~A->A)", "(A->~~A)", "((A->B)->((~A->B)->B))", "((A->B)->(~B->~A))", "(A->(B->~(A->~B)))")] + [Kf, Sf, Nf]
def val(f, v, T, ng):
    if isinstance(f, str): return v[f]
    if f[0] == "~": return ng[val(f[1], v, T, ng)]
    return T[3 * val(f[1], v, T, ng) + val(f[2], v, T, ng)]
def valid(f, T, ng, D):
    L = sorted(let(f)); return all(val(f, dict(zip(L, r)), T, ng) in D for r in itertools.product(V, repeat=len(L)))
def search_nicod():
    seen = bad = 0
    im = lambda a, b: S_(a, n2(b)); go = lambda f: f if isinstance(f, str) else n2(go(f[1])) if f[0] == "~" else im(go(f[1]), go(f[2]))
    ts = [go(x) for x in TA] + [parse("((A/B)/((B/A)/(B/A)))")]
    for D in ((0,), (0, 1)):
        for T in itertools.product(V, repeat=9):
            if any(T[3*x + T[3*y + z]] in D and z not in D for x in D for y in V for z in V): continue
            if valid(NIC, T, None, D): seen += 1; bad += not all(valid(x, T, None, D) for x in ts)
    return seen, bad
s, b = search_nicod(); J(s > 0 and b == 0, f"Nicod: of all 3-valued tables closed under his rule {s} make his formula valid, {b} of them refute one of ten identical formulas")
def search_long():
    seen = bad = 0
    for D in ((0,), (0, 1)):
        for T in itertools.product(V, repeat=9):
            if any(T[3*x + y] in D and y not in D for x in D for y in V): continue
            kv = {T[3*x + T[3*y + x]] for x in V for y in V}
            for ng in R3:
                fv = {T[3*T[3*ng[c] + T[3*q + ng[p]]] + T[3*T[3*c + T[3*q + r]] + T[3*T[3*p + q] + T[3*p + r]]]] for c in V for q in V for p in V for r in V}
                if all(T[3*T[3*k + T[3*f + t_]] + T[3*u + t_]] in D for k in kv for f in fv for t_ in V for u in V):
                    seen += 1; bad += not all(valid(x, T, ng, D) for x in TA)
    return seen, bad
s, b = search_long(); J(s > 0 and b == 0, f"long formula: of all 3-valued tables closed under detachment {s} make it valid, {b} of them refute one of nine identical formulas")
# J07 the first reader's lemma proofs of section 4, checked by own code
def lemmas():
    sys.path[:0] = [PR]; import contextlib, io, runpy
    import kernel as k, derive as D
    imp = lambda a, b: k.sub(("imp", a, b), {})
    conv = {"imp": ">", "or": "v", "nand": "/", "not": "~"}; back = {v: x for x, v in conv.items()}
    c = lambda f: f if isinstance(f, str) else (conv[f[0]],) + tuple(map(c, f[1:])); d = lambda f: f if isinstance(f, str) else (back[f[0]],) + tuple(map(d, f[1:]))
    s = k.System("Nicod", "nand", {"Nic": d(NIC)}); D.nicod_to_luk(s); L = s.L
    D.luk_to_KSN(s, lambda a, b, e: L("luk1", A=a, B=b, C=e), lambda a: L("luk2", A=a), lambda a, b: L("luk3", A=a, B=b)); D.basics(s)
    done = {}
    def chk(t):
        if id(t) in done: return done[id(t)]
        h = t.how
        f = NIC if h[0] == "ax" else sb(chk(h[1]), {a: c(b) for a, b in h[2].items()}) if h[0] == "sub" else det(chk(h[1]), chk(h[2]))
        assert f == c(t.f); done[id(t)] = f; return f
    im = lambda a, b: S_(a, n2(b)); A, B, C = "ABC"; ok = True
    for x in (0, 1):
        for y in (0, 1):
            g = S_(A, B); g = n2(g) if x and y else g
            ok &= chk(s.tab["nand", x, y]) == im(A if x else n2(A), im(B if y else n2(B), g))
    ok &= chk(s.lem["cases"]) == im(im(A, C), im(im(n2(A), C), C)); return ok
J(lemmas(), "section 4, Nicod: his four stroke lemmas and the proof by cases, lines rechecked by own code from the axiom")
# J08-J10 step 4(a)
J(sb("A", {"A": "B"}) == "B" and not taut(I("A", "B")), "4(a) with substitution allowed on a premise: from A comes B, yet A->B is not identical; (a) is false unless premises' letters are fixed")
def gap():
    # values 0 (false), 1, 2 (complementary middles), 3 (true), 4 (a second true); 3/0 := 4, and 1/4 := 3, else as in the four-element algebra
    v = lambda x: 3 if x == 4 else x
    def nn(a, b): return 4 if (a, b) == (3, 0) else 3 if (a, b) == (1, 4) else 3 & ~(v(a) & v(b))
    D = (3, 4); R = range(5); i = lambda a, b: nn(a, nn(b, b)); im = lambda a, b: S_(a, n2(b)); 
    go = lambda f: f if isinstance(f, str) else n2(go(f[1])) if f[0] == "~" else im(go(f[1]), go(f[2]))
    e = lambda f, m: m[f] if isinstance(f, str) else nn(e(f[1], m), e(f[2], m))
    ok = all(z in D for x in D for y in R for z in R if nn(x, nn(y, z)) in D)
    ok &= all(e(go(f), dict(zip("ABC", r))) in D for f in (Kf, Sf, Nf) for r in itertools.product(R, repeat=3))
    h, x, y, z = 1, 1, 3, 0
    return ok and i(h, x) in D and i(h, nn(x, nn(y, z))) in D and i(h, z) not in D
J(gap(), "4(a) for Nicod's rule from K, S (even with N) alone: a 5-valued table where they are valid and his rule holds, H->X and H->(X/(Y/Z)) hold, H->Z fails")
im = lambda a, b: S_(a, n2(b))
miss = im(parse("(A/(B/C))"), im("A", "C"))
J(taut(miss) and taut(im(im("H", parse("(A/(B/C))")), im(im("H", "A"), im("H", "C")))), "the premise that mends it, (X/(Y/Z))->(X->Z), is identical")
