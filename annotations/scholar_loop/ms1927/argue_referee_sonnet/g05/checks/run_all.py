"""Referee's own checks for item g05 (independent of proof/checks and of the unit's kripke.py).
Finite Kripke models: rooted trees with <= 4 stages, growing non-empty domains in {0,1,2}, persistent P and Q.
'valid' means: no countermodel within that bound."""
import itertools

FRAMES = [[[0]], [[0, 1], [1]], [[0, 1, 2], [1, 2], [2]], [[0, 1, 2], [1], [2]],
          [[0, 1, 2, 3], [1, 2, 3], [2, 3], [3]], [[0, 1, 2, 3], [1, 2, 3], [2], [3]]]

def subsets(s):
    s = sorted(s)
    return [frozenset(c) for r in range(len(s) + 1) for c in itertools.combinations(s, r)]

def models(settled=False, things=2):
    base = [s for s in subsets(range(things)) if s]
    for up in FRAMES:
        W = range(len(up))
        ups_w = [u for u in subsets(W) if all(set(up[w]) <= u for w in u)]
        for D in itertools.product(base, repeat=len(up)):
            if any(not D[w] <= D[v] for w in W for v in up[w]):
                continue
            for P in itertools.product(*[subsets(D[w]) for w in W]):
                if any(not P[w] <= P[v] for w in W for v in up[w]):
                    continue
                if settled and any((d in P[w]) != (d in P[v]) for w in W for v in up[w] for d in D[w]):
                    continue
                for Q in ups_w:
                    yield up, D, P, Q

# formulas as python functions of (model, stage)
def Pa(d): return lambda m, w: d in m[2][w]
Qf = lambda m, w: w in m[3]
def NOT(f): return lambda m, w: not any(f(m, v) for v in m[0][w])
def AND(f, g): return lambda m, w: f(m, w) and g(m, w)
def OR(f, g): return lambda m, w: f(m, w) or g(m, w)
def IMP(f, g): return lambda m, w: all((not f(m, v)) or g(m, v) for v in m[0][w])
def ALL(B): return lambda m, w: all(B(d)(m, v) for v in m[0][w] for d in m[1][v])
def EX(B): return lambda m, w: any(B(d)(m, w) for d in m[1][w])
NP = lambda d: NOT(Pa(d))
A, E, AN, EN = ALL(Pa), EX(Pa), ALL(NP), EX(NP)

def valid(f, **kw):
    return all(f(m, 0) for m in models(**kw))

results = []
def say(k, ok, text):
    results.append(ok)
    print(k, "PASS" if ok else "FAIL", text)

say("J01", not valid(IMP(NOT(A), EN), settled=True) and valid(IMP(EN, NOT(A))),
    "(a): not-all -> one-not has a countermodel with P settled; the converse has none")
say("J02", not valid(OR(EN, A), settled=True) and not valid(OR(AN, E), settled=True),
    "(b): neither stipulated alternative holds (P settled)")
say("J03", valid(NOT(AND(A, EN))) and valid(NOT(AND(E, AN))),
    "S16: the members of both stipulated pairs exclude each other, P settled or not")
say("J04", valid(NOT(NOT(OR(EN, A)))) and valid(NOT(NOT(OR(AN, E)))),
    "finite frames force not-not of both alternatives even with P NOT settled, so a bounded search cannot see whether P-settled is needed")

# infinite chain: stages n = 0,1,2,..., domain all naturals, P(k) holds at stage n iff k <= n (not settled)
P_at = lambda k, n: k <= n
never_counter = all(P_at(k, max(n, k)) for n in range(400) for k in range(400))   # so (Ex)not-P is forced nowhere
never_all = all(not P_at(n + 1, n) for n in range(10000))                          # so (x)P is forced nowhere
say("J05", never_counter and never_all,
    "infinite chain, P(k) from stage k: (Ex)not-P and (x)P are forced at no stage, so their disjunction is REFUTED; answer.md s.5 (R145) needs 'P settled' (witnesses m=max(n,k), k=n+1)")

# S13: the four quantifier rules of page 76, as rules (premise true for every thing at every stage -> conclusion true)
def true_everywhere(m, B):
    return all(B(d)(m, v) for v in m[0][0] for d in m[1][v])
def rule_ok():
    for m in models(things=2):
        if true_everywhere(m, lambda d: IMP(Qf, Pa(d))) and not IMP(Qf, A)(m, 0): return False
        if true_everywhere(m, lambda d: IMP(Pa(d), Qf)) and not IMP(E, Qf)(m, 0): return False
        if not true_everywhere(m, lambda d: IMP(A, Pa(d))): return False
        if not true_everywhere(m, lambda d: IMP(Pa(d), E)): return False
    return True
say("J06", rule_ok(), "S13: the two quantifier axioms and two rules of page 76 preserve truth in these models")
R = Qf
S = E
andor = [IMP(AND(R, S), R), IMP(AND(R, S), S), IMP(R, OR(R, S)), IMP(S, OR(R, S)),
         IMP(R, IMP(S, AND(R, S))), IMP(IMP(R, A), IMP(IMP(S, A), IMP(OR(R, S), A))),
         IMP(R, IMP(NOT(R), A))]
say("J07", all(valid(f) for f in andor),
    "S13: the & and v formulas and ex falso of page 76 hold (the proof's own K06 tests none with & or v)")
say("J08", valid(ALL(lambda d: OR(Pa(d), NP(d))), settled=True),
    "S13: excluded middle for findings holds when P is settled")
say("J09", not valid(IMP(NOT(NOT(Qf)), Qf)) and not valid(OR(Qf, NOT(Qf))),
    "the lecture's own truth-value laws of denial (p75) are NOT preserved by staged models: S13 can only mean weaker rules")
say("J10", valid(IMP(ALL(lambda d: NOT(NP(d))), A), settled=True) and valid(IMP(EX(lambda d: NOT(NP(d))), E), settled=True),
    "S9: with the stipulated opposites double negation returns to the statement itself (P settled), so S9 is false for them")
say("J11", not valid(IMP(NOT(NOT(E)), E), settled=True),
    "S9: for the plain denial of 'there is' double negation does fail")
say("J12", valid(NOT(NOT(OR(EN, A))), settled=True) and not valid(OR(EN, A), settled=True)
    and not valid(IMP(NOT(NOT(OR(EN, A))), OR(EN, A)), settled=True),
    "closure for S9 read as a general law: not-not of the alternative holds, the alternative does not, so plain double negation fails on it")
raise SystemExit(0 if all(results) else 1)
