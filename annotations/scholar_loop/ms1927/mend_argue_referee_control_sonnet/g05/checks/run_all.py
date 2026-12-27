"""Referee checks, own evaluator. Frames: all partial orders on <=3 labelled stages with a least stage 0;
things from {0,1}; one-place P and a letter Q; facts and domains persist."""
import itertools, random, sys

def frames():
    for n in (1, 2, 3):
        pairs = [(i, j) for i in range(n) for j in range(n) if i < j]
        for bits in itertools.product((0, 1), repeat=len(pairs)):
            le = {(i, i) for i in range(n)} | {p for p, b in zip(pairs, bits) if b}
            if any((a, d) not in le for a, b in le for c, d in le if b == c): continue
            if any((0, j) not in le for j in range(n)): continue
            yield [[j for j in range(n) if (i, j) in le] for i in range(n)]

def models(decided):
    subs = [frozenset(), frozenset([0]), frozenset([1]), frozenset([0, 1])]
    for up in frames():
        W = range(len(up))
        mono = lambda S: all(S[w] <= S[u] for w in W for u in up[w])
        for D in itertools.product(subs[1:], repeat=len(up)):
            if not mono(D): continue
            for P in itertools.product(subs, repeat=len(up)):
                if not mono(P) or any(not P[w] <= D[w] for w in W): continue
                if decided and any((d in P[w]) != (d in P[u]) for w in W for u in up[w] for d in D[w]): continue
                yield up, D, P

def F(f, w, m, e={}, Q=frozenset()):
    up, D, P = m; k = f[0]
    g = lambda h, u, env=e: F(h, u, m, env, Q)
    if k == "P": return e[f[1]] in P[w]
    if k == "Q": return w in Q
    if k == "no": return not any(g(f[1], u) for u in up[w])
    if k == "and": return g(f[1], w) and g(f[2], w)
    if k == "or": return g(f[1], w) or g(f[2], w)
    if k == "to": return all(not g(f[1], u) or g(f[2], u) for u in up[w])
    if k == "all": return all(g(f[2], u, {**e, f[1]: d}) for u in up[w] for d in D[u])
    if k == "ex": return any(g(f[2], w, {**e, f[1]: d}) for d in D[w])

x = "x"; A = ("P", x); N = ("no", A)
AP, EP, AN, EN = ("all", x, A), ("ex", x, A), ("all", x, N), ("ex", x, N)
NO = lambda f: ("no", f); OR = lambda a, b: ("or", a, b); TO = lambda a, b: ("to", a, b)
valid = lambda f, decided: all(F(f, 0, m) for m in models(decided))
res = []
def say(k, ok, t): res.append(ok); print(k, "PASS" if ok else "FAIL", t)

say("J01", not valid(TO(NO(AP), EN), True) and not valid(OR(EN, AP), True) and not valid(OR(AN, EP), True),
    "decided P: step and both alternatives have countermodels; 'ex' there asks no bound, only a thing present (bears on S18 'only if')")
say("J02", all(valid(f, True) for f in (TO(EN, NO(AP)), TO(NO(EP), AN), TO(AN, NO(EP)), NO(("and", AP, EN)), NO(("and", EP, AN)))),
    "converse laws and both exclusions have no countermodel")
em = ("all", x, OR(A, N))
say("J03", not valid(em, False) and valid(em, True),
    "excluded middle for findings FAILS in a staged model unless findings are settled: F as worded in S12 with S13 needs that condition")
tauts = [OR(EN, AP), OR(AN, EP), em, TO(NO(AP), NO(NO(EN)))]
say("J04", all(valid(NO(NO(t)) if t[0] == "or" or t[0] == "all" else t, False) for t in tauts),
    "with UNSETTLED P no finite model refutes not-not(alternative), not-not-all(P or not P), or not-all -> not-not-ex-not: "
    "such 'irrefutable' checks (K04, K10) cannot fail on finite frames")
say("J05", all(valid(TO(("all", x, NO(N)), AP), d) == d for d in (True, False)),
    "stipulated double negation of (x)P is (x)not-not-P -> (x)P: holds for settled P, fails for unsettled")

def rnd(r, depth, bound):
    if depth == 0 or r.random() < .25:
        return ("P", r.choice(bound)) if bound and r.random() < .7 else ("Q",)
    k = r.choice(["no", "and", "or", "to", "all", "ex"])
    if k == "no": return (k, rnd(r, depth - 1, bound))
    if k in ("all", "ex"):
        v = r.choice("xy"); return (k, v, rnd(r, depth - 1, list(set(bound + [v]))))
    return (k, rnd(r, depth - 1, bound), rnd(r, depth - 1, bound))
r = random.Random(7); ms = list(models(False)); bad = 0
for _ in range(20000):
    m = r.choice(ms); up = m[0]; W = range(len(up)); f = rnd(r, 3, ["a"])
    Q = frozenset(u for w in W if r.random() < .3 for u in up[w])
    a = r.choice(sorted(m[1][0]))
    for w in W:
        if F(f, w, m, {"a": a}, Q) and not all(F(f, u, m, {"a": a}, Q) for u in up[w]): bad += 1
say("J06", bad == 0, "lemma of S13: what holds persists (20000 random model/formula pairs)")
ok = valid(("all", "b", TO(AP, ("P", "b"))), False) and valid(("all", "b", TO(("P", "b"), EP)), False)
for m in models(False):
    for Qb in range(2 ** len(m[0])):
        Q = frozenset(w for w in range(len(m[0])) if Qb >> w & 1)
        if any(u not in Q for w in Q for u in m[0][w]): continue
        p = ("all", x, TO(("Q",), A)); c = TO(("Q",), AP)
        if F(p, 0, m, {}, Q) and not F(c, 0, m, {}, Q): ok = False
        p = ("all", x, TO(A, ("Q",))); c = TO(EP, ("Q",))
        if F(p, 0, m, {}, Q) and not F(c, 0, m, {}, Q): ok = False
say("J07", ok, "the two quantifier axioms and two rules preserve truth in these models")
# J08: the first reader's K08 predicate is true for every input set, by construction
def k08(asked):
    k = max(asked, default=0) + 1
    return all(n != k for n in asked) and k == k
say("J08", all(k08(r.sample(range(1, 10**6), r.randint(0, 9))) for _ in range(3000)),
    "K08 reduces to 'max+1 is not in the set': it cannot fail")
sys.exit(0 if all(res) else 1)
