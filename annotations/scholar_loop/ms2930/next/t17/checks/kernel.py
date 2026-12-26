"""Proof checker for exactly the rules the argument uses, plus the derivation of the theorem.
Formulas: ('at',P,letters) ('not',F) ('imp'|'and'|'or',F,G) ('all'|'ex',v,F).
Free letters and bound letters are two disjoint sorts (page 63 r21; page 59 r22-r23)."""
BOUND = set("xyzw") | {"z0"}
FREE = set("abcde") | {"c0"}
QUANT = ("all", "ex"); BIN = ("imp", "and", "or")

def wf(F, inside=()):
    """formula by 63 r21: a bound letter only inside its quantifier, none bound twice"""
    k = F[0]
    if k == "at": return all(t in FREE or t in inside for t in F[2])
    if k == "not": return wf(F[1], inside)
    if k in BIN: return wf(F[1], inside) and wf(F[2], inside)
    return k in QUANT and F[1] in BOUND and F[1] not in inside and wf(F[2], inside + (F[1],))

def letters(F):
    k = F[0]
    if k == "at": return set(F[2])
    if k == "not": return letters(F[1])
    if k in BIN: return letters(F[1]) | letters(F[2])
    return {F[1]} | letters(F[2])

def put(F, m):
    """every occurrence of a letter, also behind a quantifier, by the map m"""
    k = F[0]
    if k == "at": return ("at", F[1], tuple(m.get(t, t) for t in F[2]))
    if k == "not": return ("not", put(F[1], m))
    if k in BIN: return (k, put(F[1], m), put(F[2], m))
    return (k, m.get(F[1], F[1]), put(F[2], m))

def at(F, p):
    for i in p: F = F[i]
    return F

def repl(F, p, G):
    if not p: return G
    return F[:p[0]] + (repl(F[p[0]], p[1:], G),) + F[p[0] + 1:]

class Refused(Exception): pass

def need(ok, why):
    if not ok: raise Refused(why)

def step(F, rule):
    """one application of one rule to the line F; Refused if the rule does not allow it"""
    k = rule[0]
    if k == "put":                              # 63 r13: free letter for free letter, everywhere
        _, u, t = rule
        need(u in FREE and t in FREE, "not free letters"); G = put(F, {u: t})
    elif k == "all":                            # 63 r08-r10, only with a and x
        need(F[0] == "imp", "no implication"); _, A, B = F
        need("a" not in letters(A), "a in the antecedent"); need("x" not in letters(B), "x in B(a)")
        G = ("imp", A, ("all", "x", put(B, {"a": "x"})))
    elif k == "ex":
        need(F[0] == "imp", "no implication"); _, B, A = F
        need("a" not in letters(A), "a in the consequent"); need("x" not in letters(B), "x in B(a)")
        G = ("imp", ("ex", "x", put(B, {"a": "x"})), A)
    elif k == "ren":                            # 59 r04-r05: one quantifier, new letter not in its scope
        _, p, v, w = rule; S = at(F, p)
        need(S[0] in QUANT and S[1] == v and w in BOUND, "no such quantifier")
        need(w not in letters(S[2]), "collision")
        G = repl(F, p, (S[0], w, put(S[2], {v: w})))
    else: raise Refused("no rule")
    need(wf(G), "no formula")
    return G

def places(F, v, p=()):
    k = F[0]
    if k == "at": return []
    if k == "not": return places(F[1], v, p + (1,))
    if k in BIN: return places(F[1], v, p + (1,)) + places(F[2], v, p + (2,))
    return ([p] if F[1] == v else []) + places(F[2], v, p + (2,))

def derive(A, B, u="b", v="y", dual=False):
    """The proof of 66 r15-r25 and 62 r15-r17 for ANY free letter u and bound letter v.
    Returns [(rule, line)]; every line is produced by step(), i.e. accepted by the rules."""
    side = 1 if dual else 2
    F = ("imp", B, A) if dual else ("imp", A, B)
    out = [("premise", F)]
    def do(*r): out.append((r, step(out[-1][1], r)))
    def rename_all(p, s, t):
        for q in places(at(out[-1][1], p), s): do("ren", p + q, s, t)
    used = letters(F) | {u, "a"}
    c = next((t for t in ("c", "d", "e", "c0") if t not in used)) if u != "a" and "a" in letters(F) else None
    if c: do("put", "a", c)                     # 66 r16, r18
    if u != "a": do("put", u, "a")              # 66 r19-r20
    had = v != "x" and "x" in letters(B)
    if had: rename_all((side,), "x", v)         # 66 r23-r24
    do("ex" if dual else "all")                 # 66 r25
    if c: do("put", c, "a")                     # 62 r15
    if had:                                     # 62 r15-r16, by a third letter as in 62 r10
        do("ren", (side,), "x", "z0"); rename_all((side, 2), v, "x"); do("ren", (side,), "z0", v)
    elif v != "x": do("ren", (side,), "x", v)
    return out

def goal(A, B, u="b", v="y", dual=False):
    M = put(B, {u: v})
    return ("imp", ("ex", v, M), A) if dual else ("imp", A, ("all", v, M))
