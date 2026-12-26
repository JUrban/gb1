"""Own ground prover: propositional case splitting with congruence closure for equality.  Nothing of proof/ is used.
Terms are nested tuples ('name', args...); formulas ('=',s,t) ('~',F) ('&',..) ('|',..) ('->',F,G)."""
def neg(F): return ('~', F)
def nnf(F, pos=True):
    h = F[0]
    if h == '~': return nnf(F[1], not pos)
    if h == '->': return nnf(('|', neg(F[1]), F[2]), pos)
    if h in '&|':
        return (h if pos else ('|' if h == '&' else '&'),) + tuple(nnf(G, pos) for G in F[1:])
    return (F, pos)                                  # literal: (atom, sign)
def islit(F): return isinstance(F[0], tuple)
def closure(eqs, terms):
    sub = set()
    def add(t):
        if t not in sub:
            sub.add(t); [add(s) for s in t[1:]]
    for t in terms: add(t)
    par = {t: t for t in sub}
    def find(t):
        while par[t] != t: t = par[t]
        return t
    for s, t in eqs: par[find(s)] = find(t)
    ch = True
    while ch:
        ch = False; sig = {}
        for t in sub:
            if len(t) == 1: continue
            k = (t[0],) + tuple(find(s) for s in t[1:])
            if k in sig:
                a, b = find(sig[k]), find(t)
                if a != b: par[a] = b; ch = True
            else: sig[k] = t
    return find
def value(F, find, neq):
    """True / False / None of a formula in the present branch"""
    if islit(F):
        (_, s, t), pos = F; a, b = find(s), find(t)
        v = True if a == b else False if frozenset((a, b)) in neq else None
        return v if v is None else v == pos
    vs = [value(G, find, neq) for G in F[1:]]; stop = F[0] == '|'
    return stop if stop in vs else None if None in vs else not stop
def refute(fs, lits, terms, budget):
    budget[0] -= 1
    if budget[0] < 0: raise RuntimeError('budget')
    while True:
        find = closure([(a[1], a[2]) for a, s in lits if s], terms)
        neq = set()
        for a, s in lits:
            if not s:
                x, y = find(a[1]), find(a[2])
                if x == y: return True
                neq.add(frozenset((x, y)))
        new = []; rest = []
        for F in fs:
            v = value(F, find, neq)
            if v is False: return True
            if v is True: continue
            if F[0] == '&' and not islit(F): rest += F[1:]; new.append(None); continue
            if not islit(F): F = ('|',) + tuple(G for G in F[1:] if value(G, find, neq) is None)
            if not islit(F) and len(F) == 2: F = F[1]
            if islit(F): new.append(F)
            else:
                rest.append(F)
                if F[0] == '&': new.append(None)
        fs = rest
        if not new: break
        lits = lits + [x for x in new if x]
    if not fs: return False
    F = min(fs, key=len); others = [G for G in fs if G is not F]
    return all(refute(others + [G], lits, terms, budget) for G in F[1:])
def proves(prem, goal):
    fs = [nnf(P) for P in prem] + [nnf(goal, False)]; terms = []
    def coll(F):
        if islit(F): terms.extend(F[0][1:])
        else: [coll(G) for G in F[1:]]
    [coll(F) for F in fs]
    return refute(fs, [], terms, [20000])
