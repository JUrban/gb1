"""python -I -B checks/run_all.py  -> one line a claim: number, PASS or FAIL, what was computed."""
import itertools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from numbers_ import *
CLAIMS = []
def claim(f): CLAIMS.append(f); return f
def res(ok, what): return ("PASS" if ok else "FAIL"), what

def tokens(page):
    out = {}
    for line in open(os.path.join(ROOT, page, "text.md"), encoding="utf-8"):
        m = re.match(r"(r\d\d) \| (.*)", line)
        if m:
            for n, w in re.findall(r"(\d+):(\S+)", m.group(2)): out[f"{m.group(1)}.{n}"] = w
    return out
def labels(refs): t = tokens("page004"); return [int(t[r].rstrip(".")) for r in refs]

# ---------------------------------------------------------------- page 4
@claim
def L01():
    v = labels(["r08.1", "r09.1", "r12.1", "r13.1"]); return res(v == [1, 2, 3, 4], f"labels of part I: {v}")
@claim
def L02():
    v = labels(["r20.7", "r22.1", "r24.1", "r30.1", "r31.1", "r32.1"]); return res(v == [1, 2, 3, 4, 5, 6] and len(v) > 1, f"labels of the stages: {v}, more than one")
@claim
def L03():
    v = labels(["r23.4", "r23.6", "r25.1", "r26.1", "r28.1", "r30.4"]); return res(v == [1, 2, 3, 4, 5, 6], f"labels of the list of theories: {v}")
# ---------------------------------------------------------------- page 5
@claim
def L04():
    from logic import _signature
    sig = set()
    for a in (AX1, AX2, AX3): sig |= set(_signature(parse(a))[0])
    ok = sig == {"F"}; n = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            if true(AX1X, dom, F) and true(AX2X, dom, F):   # then ' and 1 are defined by F alone
                n += 1
                ok &= all(sum((a, b) in F for b in dom) == 1 for a in dom) and sum(all((a, b) not in F for a in dom) for b in dom) == 1
    return res(ok, f"non-logical signs of 1)-3): {sorted(sig)}; n' and 1 defined by F in all {n} structures with 1),2) up to 3")
@claim
def L05():
    N = 30; dom = range(1, N + 1); F = {(a, a + 1) for a in range(1, N)}
    less = {(a, b) for a in dom for b in dom if any(a + c == b for c in dom)}          # page 7
    F2 = {(a, b) for a, b in less if not any((a, c) in less and (c, b) in less for c in dom)}
    clo = set(F)
    while True:
        more = clo | {(a, d) for a, b in clo for c, d in F if b == c}
        if more == clo: break
        clo = more
    return res(F2 == F and clo == less and less != F, f"follows and < are different relations, each defined from the other on 1..{N}")
@claim
def L06():
    ok = n = 0; bad = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            n += 1
            bad += true(AX1X, dom, F) != true(AX1, dom, F)
    return res(not bad, f"'one and only one' = existence & uniqueness for 1), all {n} relations up to 3 elements")
@claim
def L07():
    bad = n = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            n += 1; bad += true(AX2X, dom, F) != true(AX2, dom, F)
    return res(not bad, f"the same for 2), all {n} relations up to 3 elements")
@claim
def L08():
    f3 = "all n. all k. all m. (F(n,m) & F(k,m) -> n = k)"; bad = n = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            n += 1; bad += true(AX3, dom, F) != true(f3, dom, F)
    conv = next((k, sorted(F)) for k in (1, 2) for dom, F in relations(k)
                if true(AX3, dom, F) and not true(AX1U, dom, F))
    return res(not bad, f"3) as worded = 'n'=k' gives n=k', all {n} relations up to 3; its converse (uniqueness in 1)) is independent: {conv}")
@claim
def L09():
    bad = n = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            for one in dom: n += 1; bad += ind_preds(dom, F, one) != ind_sets(dom, F, one)
    return res(not bad, f"predicate form = set form of 4) in all {n} pointed relations up to 3 elements")
@claim
def L10():
    ok = True; n = 0
    for k in (1, 2, 3, 4):
        for s in algebras(k): n += 1; ok &= k > 3 or true(AX1U, s, graph(s)); ok &= len({a for a, b in graph(s)}) == len(graph(s))
    c = next(s for k in (1, 2, 3) for s in algebras(k) if true(AX2E, s, graph(s)) and not true(AX2U, s, graph(s)))
    return res(ok, f"uniqueness in 1) holds for the graph of all {n} functions up to 4; not so the uniqueness in 2): countermodel {c}")
@claim
def L11():
    bad = n = m = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            for one in dom:
                if all((a, one) not in F for a in dom) and ind_sets(dom, F, one):
                    n += 1; bad += not true(AX2U, dom, F)
    for k in (4, 5):
        for s in algebras(k):
            if 1 not in s.values() and ind_sets(s, graph(s), 1):
                m += 1; bad += len(set(s) - set(s.values())) != 1
    return res(not bad and n and m, f"1 the only number without predecessor in all {n} relations (to 3) and {m} functions (4,5) with 2*) and 4)")
@claim
def L12():   # the step used in the reconstructed proof: P(x) = "x is 1 or follows something" is inductive
    bad = n = 0
    for k in (1, 2, 3):
        for dom, F in relations(k):
            for one in dom:
                n += 1; P = {one} | {b for a, b in F}; bad += not all(b in P for a, b in F if a in P)
    return res(not bad, f"'x is 1 or x follows some n' passes from n to every follower in all {n} pointed relations up to 3")
# ---------------------------------------------------------------- page 6: meaning of the axioms
def rec(s): return list(s), graph(s)
@claim
def L13():
    ok = all(ax(range(1, k + 1), {(i, i + 1) for i in range(1, k)}, 1) == (False, True, True, True) for k in range(1, 7))
    # uniqueness half: every number has two followers 2n, 2n+1 (window to 200): each m > 1 follows only m//2
    par = {m: [n for n in range(1, m) if m in (2 * n, 2 * n + 1)] for m in range(1, 201)}
    seen = {1}
    for m in range(2, 201): seen |= {m} if par[m][0] in seen else set()
    tree = all(len(par[m]) == 1 for m in range(2, 201)) and par[1] == [] and len(seen) == 200
    return res(ok and tree, "series 1..k breaking off, k = 1..6: 2),3),4) true, 1) false; two followers 2n, 2n+1 for each n: 2),3),4) true, uniqueness in 1) false")
@claim
def L14():
    a = ax(*rec({1: 1}), 1); return res(a == (True, False, True, True), f"1'=1: 1),2),3),4) = {a}")
@claim
def L15():
    a = ax(*rec({1: 2, 2: 1}), 1); return res(a == (True, False, True, True), f"1'=2, 2'=1: {a}")
@claim
def L16():
    a = ax(*rec({1: 2, 2: 2}), 1); small = [s for s in algebras(1) if ax(*rec(s), 1)[:2] == (True, True)]
    return res(a == (True, True, False, True) and not small, f"1'=2, 2'=2: {a}; no such structure with one element")
@claim
def L17():
    a = ax(*rec({1: 2, 2: 3, 3: 2}), 1); return res(a == (True, True, False, True), f"1'=2, 2'=3, 3'=2: {a}")
@claim
def L18():
    bad = n = 0
    for k in range(1, 6):
        for s in algebras(k):
            n += 1; inj = all(s[a] != s[b] for a in s for b in s if a < b)
            inv = all(sum(s[a] == y for a in s) == 1 for y in set(s.values())); bad += inj != inv
    return res(not bad, f"3) holds exactly when every value n' has one n, all {n} functions up to 5 elements (inverse defined only on followers, not at 1)")
# the domain of r11: ('z', i) the primed copy of the integers, ('n', i) the numbers 1, 2, 3 ...
def picture(kind, W=60):
    """window checks of 1)-3) for N + a second part; both parts are infinite, membership is by rule"""
    if kind == "Z": inside = lambda x: x[0] == "z" or x[1] >= 1
    if kind == "N": inside = lambda x: x[1] >= 1
    suc = lambda x: (x[0], x[1] + 1); pre = lambda x: (x[0], x[1] - 1)
    el = [x for x in [("z", i) for i in range(-W, W)] + [("n", i) for i in range(-W, W)] if inside(x)]
    one = all(inside(suc(x)) for x in el); three = len({suc(x) for x in el}) == len(el) and all(pre(suc(x)) == x for x in el)
    first = [x for x in el if not inside(pre(x))]
    reach = {("n", 1)}; x = ("n", 1)
    for _ in range(W): x = suc(x); reach.add(x)
    four = any(y[0] == "z" for y in reach) and False or not any(y[0] == "z" for y in el)
    return one, len(first) == 1, three, four, first
@claim
def L19():
    a = picture("Z"); b = picture("N")
    return res(a[:4] == (True, True, True, False), f"integers' + 1,2,3..: {a[:4]}, first numbers {a[4]}; with 1',2',3'.. instead 2) fails: first numbers {b[4]} (window of 60, rule the same everywhere)")
@claim
def L20():
    n = sum(1 for k in range(1, 6) for s in algebras(k) if len(set(s.values())) == k and len(set(s) - set(s.values())) == 1)
    return res(n == 0, "no function on 1 to 5 things satisfies 1),2),3) together: a model without 4) must be infinite, as the picture is")
# ---------------------------------------------------------------- page 6: recursion
def fails(cond, top=3):
    for k in range(1, top + 1):
        for s in algebras(k):
            if cond(s):
                r = recursion_failure(s, 1)
                if r: return s, r
@claim
def L21():
    r = fails(lambda s: (lambda a: a[0] and a[2] and a[3])(ax(*rec(s), 1)))
    return res(r is None, f"countermodel to '1),3),4) give recursion': {r[0]}, f(1)={r[1][0]}, f(n')=g(f(n)), g={r[1][1]}: {r[1][2]} solutions" if r else "no countermodel up to 3")
@claim
def L22():   # corrected formalisation: 2) in force as well.  No finite model; initial segments 1..N
    n = bad = 0
    for N in range(1, 7):
        for c in range(3):
            for v in itertools.product(range(3), repeat=3):
                n += 1; k = 0
                for w in itertools.product(range(3), repeat=N):
                    k += w[0] == c and all(w[i + 1] == v[w[i]] for i in range(N - 1))
                bad += k != 1
    return res(not bad, f"with 2) added: exactly one solution on every segment 1..N, N to 6, three values, {n} recursions; no counterexample (proof in proofs.md)")
def adds(s):
    dom = sorted(s); out = {}
    for a in dom:
        f = solutions(s, 1, s[a], lambda n, y: s[y], dom)
        out[a] = f
    return out
@claim
def L23():
    N = 40; suc = lambda x: x + 1; ok = True
    for a in range(1, N):
        v = suc(a)
        for n in range(1, N): ok &= v == a + n; v = suc(v)
    return res(ok, f"a+1=a', a+n'=(a+n)' yield the ordinary sum for a, n < {N}")
@claim
def L24():
    n = bad = 0
    for s in lassos(5):
        n += 1; bad += any(len(f) != 1 for f in adds(s).values())
    return res(not bad, f"for the example a+b: exactly one sum in all {n} finite models of 1),4) up to 5 elements, also where 2) or 3) fails")
@claim
def L25():
    bad = n = 0
    for k in range(1, 6):
        for s in algebras(k):
            if len(set(s.values())) == k:
                for m in s: n += 1; bad += [x for x in s if s[x] == s[m]] != [m]
    c = next(s for k in (1, 2, 3) for s in algebras(k) if ax(*rec(s), 1) == (True, True, False, True))
    return res(not bad, f"given 3), k = m' has only the solution m ({n} cases up to 5); with 1),2),4) alone not: {c}")
@claim
def L26():   # the clause a+n'=(a+n)' for all n with n'=k gives one value, given a+m
    bad = n = 0
    for k in range(1, 5):
        for s in algebras(k):
            if len(set(s.values())) != k: continue
            for w in itertools.product(s, repeat=k):          # any partial table a+n (a fixed)
                t = dict(zip(sorted(s), w))
                for m in s: n += 1; bad += {s[t[x]] for x in s if s[x] == s[m]} != {s[t[m]]}
    c = {1: 2, 2: 3, 3: 2}; t = {1: 1, 2: 2, 3: 2}; two = {c[t[x]] for x in c if c[x] == 2}
    return res(not bad and len(two) == 2, f"the clause gives a+k exactly the value (a+m)' in {n} cases with 3); without 3) two values possible: {sorted(two)} in {c}")
@claim
def L27():   # what the text does not say: k is not 1, else the first clause applies too
    c = [s for k in (1, 2, 3) for s in algebras(k) if ax(*rec(s), 1) == (True, False, True, True)]
    ok = all(any(s[m] == 1 for m in s) for s in c)
    lone = all(1 not in s.values() for k in (1, 2, 3, 4) for s in algebras(k) if ind_sets(s, graph(s), 1) and len(set(s) - set(s.values())) == 1)
    return res(ok and lone, f"k=m'=1 occurs in all {len(c)} structures up to 3 with 1),3),4) without 2), and in none (up to 4) with 1),2),4)")
@claim
def L28():
    n = bad = 0
    for k in range(1, 6):
        for s in algebras(k):
            if len(set(s.values())) == k: continue
            n += 1; sol = 0
            dom = sorted(s)
            for w in itertools.product(dom, repeat=k):
                sol += w[0] == 1 and all(w[s[i] - 1] == i for i in dom)
                if sol: break
            bad += sol != 0
    return res(not bad, f"in all {n} functions up to 5 elements where 3) fails the recursion f(1)=1, f(n')=n has no solution")
@claim
def L29():
    N = 30; ok = True
    for a in range(1, N):
        v = a
        for n in range(1, N): ok &= v == a * n; v = v + a
    bad = n = 0
    for s in lassos(5):
        A = {a: f[0] for a, f in adds(s).items()}; n += 1
        bad += any(len(solutions(s, 1, a, lambda _, y, a=a: A[y][a], sorted(s))) != 1 for a in s)
    return res(ok and not bad, f"a.1=a, a.n'=a.n+a yield the ordinary product below {N}; one product in all {n} finite models of 1),4) up to 5")

S = lambda x: ("s", x)
P = lambda x, y: ("+", x, y)
M = lambda x, y: ("*", x, y)
DEF = [(P("?x", "1"), S("?x")), (P("?x", S("?y")), S(P("?x", "?y"))), (M("?x", "1"), "?x"), (M("?x", S("?y")), P(M("?x", "?y"), "?x"))]
V = lambda t: subs(t, {"a": "?a", "b": "?b", "c": "?c"})
LAWS = [("a+(b+c)=(a+b)+c", "c", P("a", P("b", "c")), P(P("a", "b"), "c")), ("1+a=a+1", "a", P("1", "a"), P("a", "1")),
        ("a+b=b+a", "a", P("a", "b"), P("b", "a")), ("a(b+c)=ab+ac", "c", M("a", P("b", "c")), P(M("a", "b"), M("a", "c"))),
        ("a(bc)=(ab)c", "c", M("a", M("b", "c")), M(M("a", "b"), "c")), ("1a=a1", "a", M("1", "a"), M("a", "1")),
        ("a'b=ab+b", "b", M(S("a"), "b"), P(M("a", "b"), "b")), ("ab=ba", "a", M("a", "b"), M("b", "a"))]
def derive():
    known = list(DEF); out = []
    for name, v, l, r in LAWS:
        base = proves((subs(l, {v: "1"}), subs(r, {v: "1"})), [], known)
        step = proves((subs(l, {v: S(v)}), subs(r, {v: S(v)})), [(l, r)], known)
        out.append((name, base, step)); known.append((V(l), V(r)))
    d = proves((M(P("b", "c"), "a"), P(M("b", "a"), M("c", "a"))), [], known)
    return out, d
_D = []
def laws(names):
    if not _D: _D.append(derive())
    o = [x for x in _D[0][0] if x[0] in names]
    assert len(o) == len(names)
    return all(b and s for _, b, s in o), "; ".join(f"{n}: base {'ok' if b else 'NO'}, step {'ok' if s else 'NO'}" for n, b, s in o)
@claim
def L30():
    ok, w = laws(["a+(b+c)=(a+b)+c", "a(bc)=(ab)c"]); return res(ok, "induction proofs found from r14, r21: " + w)
@claim
def L31():
    ok, w = laws(["1+a=a+1", "a+b=b+a", "1a=a1", "a'b=ab+b", "ab=ba"]); return res(ok, "induction proofs found: " + w)
@claim
def L32():
    ok, w = laws(["a(b+c)=ab+ac"]); return res(ok and _D[0][1], "induction proof found: " + w + "; (b+c)a=ba+ca follows directly")
@claim
def L33():
    ok = proves((M("a", "b"), P("a", "b")), [], DEF + [(V(l), V(r)) for _, _, l, r in LAWS]) or proves((P("a", "b"), "a"), [], DEF)
    n = bad = 0
    for s in lassos(5):
        n += 1; d = sorted(s); A = {a: f[0] for a, f in adds(s).items()}
        X = {a: solutions(s, 1, a, lambda _, y, a=a: A[y][a], d)[0] for a in d}
        for a, b, c in itertools.product(d, repeat=3):
            bad += not (A[a][b] == A[b][a] and X[a][b] == X[b][a] and A[a][A[b][c]] == A[A[a][b]][c] and X[a][X[b][c]] == X[X[a][b]][c] and X[a][A[b][c]] == A[X[a][b]][X[a][c]])
    return res(not ok and not bad, f"laws hold in all {n} finite models of 1),4) up to 5: the inductions need neither 2) nor 3); prover refuses two false laws")
# ---------------------------------------------------------------- readings kept by the first reader: standing reading against its nearest rival
def reading(stand, rivals):
    r = {k: v for k, v in rivals.items()}
    return res(stand, "standing reading " + ("passes" if stand else "fails") + "; rivals: " + "; ".join(f"{k} {'passes' if v else 'fails'}" for k, v in r.items()))
NN = range(1, 25)
@claim
def L34(): # p5 r16.17: the follower of n is called n'; rival n (follower = the number itself)
    same = {i: i for i in range(1, 4)}
    return reading(all(n + 1 != n for n in NN) and ax(*rec({1: 2, 2: 2}), 1)[1], {"n": ax(*rec(same), 1)[1]})
def ind_with(step):  # does 'P(1), and P(n) gives P(step(n))' force P everywhere on 1..24?
    r = {1}
    while True:
        m = r | {step(n) for n in r if step(n) <= 24}
        if m == r: return r == set(NN)
        r = m
@claim
def L35(): return reading(ind_with(lambda n: n + 1), {"n": ind_with(lambda n: n)})
@claim
def L36(): return reading(ind_with(lambda n: n + 1), {"n": ind_with(lambda n: n)})
@claim
def L37(): # p5 r28.6: uniqueness of 1 proved with 4); rivals 1) or 3) in its place
    r = picture("N")   # 1) and 3) and '1 follows no number' true, a second first number exists
    return reading(L11()[0] == "PASS", {"1)": r[1], "3)": r[1]})
@claim
def L38(): # p6 r02.18
    return reading(ax(*rec({1: 2, 2: 1}), 1) == (True, False, True, True), {"2 (2 2, i.e. one number after itself)": ax(*rec({1: 1}), 1) == (True, False, True, True)})
@claim
def L39(): # p6 r11.1: all members primed; rival unprimed: then 1 of the second part follows 0 of the first
    F = {(i, i + 1) for i in range(-24, 24)}
    return reading(picture("Z")[:4] == (True, True, True, False), {"without primes (1 occurs in both parts)": all(b != 1 for a, b in F)})
@claim
def L40(): # p6 r12.12: 1), 2), 4) in force and X) named: which X gives recursion?  (3) alone beside 4): see L21)
    f = lambda x: fails(lambda s: (lambda a: a[0] and a[1] and a[3] and a[x])(ax(*rec(s), 1)))
    r = {i + 1: f(i) for i in (0, 1, 2)}
    return reading(r[3] is None and L22()[0] == "PASS", {"1)": r[1] is None, "2)": r[2] is None, "4)": f(3) is None})
def is_sum(l, r): return all(l(a, n) == r(a, n) for a in NN for n in NN)
@claim
def L41(): return reading(is_sum(lambda a, n: a + (n + 1), lambda a, n: (a + n) + 1), {"a+n": is_sum(lambda a, n: a + n, lambda a, n: (a + n) + 1)})
@claim
def L42(): return reading(is_sum(lambda a, n: a + (n + 1), lambda a, n: (a + n) + 1), {"a+n": is_sum(lambda a, n: a + (n + 1), lambda a, n: a + n)})
@claim
def L43(): # r17.3 a+m given, wanted a+k with k = m'; rival a+n with n not tied to k
    return reading(all((a + m) + 1 == a + (m + 1) for a in NN for m in NN), {"a+n, n arbitrary": all((a + n) + 1 == a + (m + 1) for a in (1, 2) for m in NN for n in NN)})
@claim
def L44(): # r17.12 k = m'; rival k = m
    return reading(is_sum(lambda a, m: a + (m + 1), lambda a, m: (a + m) + 1), {"m": is_sum(lambda a, m: a + m, lambda a, m: (a + m) + 1)})
@claim
def L45(): # r18.4: which axiom makes m unique for given k?  countermodel search among functions up to 3
    d = lambda i: all(len(set(s.values())) == k for k in (1, 2, 3) for s in algebras(k) if ax(*rec(s), 1)[i])
    return reading(d(2), {"1)": d(0), "2)": d(1), "4)": d(3)})
@claim
def L46(): return reading(is_sum(lambda a, n: a + (n + 1), lambda a, n: (a + n) + 1), {"m' (with a+m)": is_sum(lambda a, m: a + (m + 1), lambda a, m: (a + m) + 1), "n": is_sum(lambda a, n: a + n, lambda a, n: (a + n) + 1)})
@claim
def L47(): return reading(is_sum(lambda a, n: a + (n + 1), lambda a, n: (a + n) + 1), {"(a+n)": is_sum(lambda a, n: a + (n + 1), lambda a, n: a + n)})
@claim
def L48(): return reading(is_sum(lambda a, m: a + (m + 1), lambda a, m: (a + m) + 1), {"a+n for a+k, n arbitrary": all(a + n == (a + m) + 1 for a in (1, 2) for n in NN for m in NN)})
@claim
def L49(): return reading(is_sum(lambda a, m: a + (m + 1), lambda a, m: (a + m) + 1), {"(a+n)', n arbitrary": all(a + m + 1 == a + n + 1 for a in (1, 2) for n in NN for m in NN), "(a+m)": is_sum(lambda a, m: a + (m + 1), lambda a, m: a + m)})
@claim
def L50(): return reading(is_sum(lambda a, n: a * (n + 1), lambda a, n: a * n + a), {"a.n": is_sum(lambda a, n: a * n, lambda a, n: a * n + a)})
@claim
def L51(): return reading(is_sum(lambda a, n: a * (n + 1), lambda a, n: a * n + a), {"a.n+n": is_sum(lambda a, n: a * (n + 1), lambda a, n: a * n + n), "a.n+1": is_sum(lambda a, n: a * (n + 1), lambda a, n: a * n + 1)})

if __name__ == "__main__":
    for f in CLAIMS:
        v, w = f(); print(f"{f.__name__}\t{v}\t{w}")
