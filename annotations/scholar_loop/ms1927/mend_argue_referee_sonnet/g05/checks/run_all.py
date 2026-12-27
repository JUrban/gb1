"""Referee's own checks.  Own evaluator: all rooted orders with <= 3 stages (every rooted order, including chains and forks), growing non-empty domains in {0,1},
persistent predicates P, Q and a persistent sentence letter C.  'No countermodel' means: none in this range."""
import itertools

def frames():
    seen = []
    for n in range(1, 4):
        pairs = [(i, j) for i in range(n) for j in range(n) if i < j]
        for bits in itertools.product((0, 1), repeat=len(pairs)):
            le = {(i, i) for i in range(n)} | {p for p, b in zip(pairs, bits) if b}
            if any((a, d) not in le for a, b in le for c, d in le if b == c):
                continue
            if any((0, i) not in le for i in range(n)):
                continue
            seen.append([[j for j in range(n) if (i, j) in le] for i in range(n)])
    return seen
FRAMES = frames()
SUB = [frozenset(), frozenset({0}), frozenset({1}), frozenset({0, 1})]

def persistent(up, choices):
    for v in itertools.product(*choices):
        if all(v[w] <= v[u] for w in range(len(up)) for u in up[w]):
            yield v

def models(preds="P", letter=False, settled=()):
    for up in FRAMES:
        n = len(up)
        for D in persistent(up, [SUB[1:]] * n):
            exts = list(persistent(up, [[s for s in SUB if s <= D[w]] for w in range(n)]))
            sets = []
            for name in preds:
                e = exts
                if name in settled:
                    e = [x for x in exts if all((d in x[w]) == (d in x[u]) for w in range(n) for u in up[w] for d in D[w])]
                sets.append(e)
            ups = [c for c in itertools.product((False, True), repeat=n)
                   if all(not c[w] or c[u] for w in range(n) for u in up[w])] if letter else [None]
            for V in itertools.product(*sets):
                for c in ups:
                    yield up, D, dict(zip(preds, V)), c

def forces(f, w, m, env):
    up, D, V, C = m
    k = f[0]
    if k == "C": return C[w]
    if k in ("P", "Q"): return env[f[1]] in V[k][w]
    if k == "not": return not any(forces(f[1], u, m, env) for u in up[w])
    if k == "and": return forces(f[1], w, m, env) and forces(f[2], w, m, env)
    if k == "or": return forces(f[1], w, m, env) or forces(f[2], w, m, env)
    if k == "imp": return all(not forces(f[1], u, m, env) or forces(f[2], u, m, env) for u in up[w])
    if k == "all": return all(forces(f[2], u, m, {**env, f[1]: d}) for u in up[w] for d in D[u])
    if k == "ex": return any(forces(f[2], w, m, {**env, f[1]: d}) for d in D[w])
    raise ValueError(k)

def valid(f, **kw):
    return all(forces(f, 0, m, {}) for m in models(**kw))

def N(a): return ("not", a)
def I(a, b): return ("imp", a, b)
def A(a, b): return ("and", a, b)
def O(a, b): return ("or", a, b)
def All(a): return ("all", "x", a)
def Ex(a): return ("ex", "x", a)
P, Q, C = ("P", "x"), ("Q", "x"), ("C",)
AP, EP, AN, EN = All(P), Ex(P), All(N(P)), Ex(N(P))
D = dict(settled=("P",))

n = 0
def say(ok, text):
    global n
    n += 1
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {text}")

say(not valid(I(N(AP), EN), **D) and valid(I(EN, N(AP))) and valid(I(N(AP), N(N(EN))), **D),
    "not-all to one-not is refutable (P settled), converse valid, not-all to not-not-one-not valid for settled P")
say(not valid(O(EN, AP), **D) and not valid(O(AN, EP), **D) and valid(N(A(AP, EN))) and valid(N(A(AN, EP))),
    "both alternatives refutable with P settled; each pair excludes itself")
say(valid(N(N(O(EN, AP)))) and valid(N(N(O(AN, EP)))),
    "neither alternative is refuted in any finite model, P settled or not (end stages are classical); that P must be settled for the first can show only in infinitely many stages, not tested")
say(valid(I(All(N(N(P))), AP), **D) and valid(I(Ex(N(N(P))), EP), **D) and not valid(I(All(N(N(P))), AP))
    and not valid(I(Ex(N(N(P))), EP)),
    "stipulated opposite applied twice returns the statement for settled P only")
say(not valid(I(N(AN), EP), **D) and valid(I(N(EN), AP), **D),
    "outer plain denial on the stipulated opposite: double negation fails for 'there is', holds for 'all' (P settled)")
QS = dict(preds="PQ")
rules = [I(AP, I(AP, EP)), I(AP, EP), I(All(I(C, P)), I(C, AP)), I(All(I(P, C)), I(EP, C)),
         I(A(AP, All(Q)), All(A(P, Q))), I(Ex(O(P, Q)), O(EP, Ex(Q))), I(O(EP, Ex(Q)), Ex(O(P, Q))),
         I(I(C, AP), I(I(C, N(AP)), N(C))), I(N(C), I(C, AP))]
say(all(valid(r, letter=True, **QS) for r in rules),
    f"{len(rules)} forms the first reader's K06 leaves out (quantifier rules, and/or, reductio) have no countermodel")
# p79 r03 passes through not-not-Ab -> Ab before the last step
say(not valid(I(N(EN), AP)) and not valid(All(I(N(N(P)), P))) and valid(I(N(EN), AP), **D),
    "not-(Ex)not-P to (x)P (pages 78-79) is refutable when P is NOT settled: 'harmless up to' needs settled P")
# S14 as worded: in its own model the second alternative does not fail
first = ([[0, 1], [1]], (frozenset({0}), frozenset({0, 1})), {"P": (frozenset({0}), frozenset({0}))}, None)
say(not forces(O(EN, AP), 0, first, {}) and forces(O(AN, EP), 0, first, {}),
    "model of S14: first alternative fails, second holds; the mirror model is needed for the second")
# S18: a model in which the denial is not-yet followed by an exception has (x)P denied and (Ex)not-P false;
# 'the search ends' has no formula of its own there other than (Ex)not-P
say(forces(N(AP), 0, first, {}) and not forces(EN, 0, first, {}) and forces(N(N(EN)), 0, first, {}),
    "in that model not-not-(Ex)not-P holds and (Ex)not-P not: the search does end later, so nothing there separates 'search ends' from the conclusion")
