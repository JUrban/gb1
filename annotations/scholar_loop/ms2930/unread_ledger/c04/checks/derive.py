"""The derivations behind the axiom systems of page 16, each a chain of substitutions and detachments (cd.D)."""
from cd import *
def comp(d):
    """composition of proved implications by the syllogism d = (P->Q)->((Q->R)->(P->R))"""
    def T(*fs):
        r = fs[0]
        for f in fs[1:]: r = D(D(d, r), f)
        return r
    return T
# --- Frege
def frege_third():           # exchange of premises from the first two formulas alone
    return prove(lam('f', lam('x', lam('y', ap('f', 'y', 'x')))))
def frege_last_three():      # from the first two and the converse contraposition
    r = ('c', REV); k = ('c', AX_K)
    dne = prove(lam('n', ap(r, ap(r, ap(k, 'n')), 'n')))
    dni = D(REV, dne)
    con = prove(lam('f', ap(r, lam('x', ap(('c', dni), ap('f', ap(('c', dne), 'x')))))))
    return con, dni, dne
def frege_reverse():         # the converse contraposition from the last three
    return prove(lam('g', lam('a', ap(('c', DNE), ap(ap(('c', CON), 'g'), ap(('c', DNI), 'a'))))))
# --- Lukasiewicz
def lukasiewicz():
    t = {1: SYL, 2: L3, 3: L2}
    t[4] = D(t[1], t[1]); t[5] = D(t[4], t[4]); t[6] = D(t[4], t[1]); t[7] = D(t[5], t[6])
    t[9] = D(t[1], t[3]); t[10] = D(t[9], t[6])
    t[11] = D(D(t[10], L3), L3)
    t[12] = D(t[9], t[11]); t[13] = D(t[7], t[12]); t[14] = D(t[1], t[13]); t[15] = D(t[14], t[2])
    t[17] = D(t[9], t[15]); k = t[18] = D(D(t[5], t[17]), t[3])
    t[19] = D(t[1], k); t[20] = D(t[19], t[15]); c = t[21] = D(t[5], t[20]); b = t[22] = D(c, t[1])
    t[24] = D(c, t[3]); peirce = t[27] = D(t[15], t[24])
    T = comp(t[1])
    w = T(t[1], peirce)
    s = T(D(b, b), T(c, D(b, w)))
    rev = prove(lam('g', lam('a', ap(('c', L3), lam('n', ap(('c', L2), 'a', ap('g', 'n')))))), k, s)
    return k, s, rev, w, t
# --- Whitehead and Russell, X -> Y read as ~X v Y
def oo(t): return t if isinstance(t, str) else O(N(oo(t[1])), oo(t[2])) if t[0] == 'i' else (t[0],) + tuple(oo(x) for x in t[1:])
TAUT, ADD = O(N(O(A, A)), A), O(N(A), O(B, A))
PERM, SUM = O(N(O(A, B)), O(B, A)), O(N(O(N(A), B)), O(N(O(C, A)), O(C, B)))
def russell():
    def T(*fs):
        r = fs[0]
        for g in fs[1:]: r = D(D(SUM, g), r)
        return r
    sl = lambda f: D(SUM, f)
    ins = T(T(ADD, PERM), ADD)
    exch = T(sl(sl(ADD)), T(PERM, T(sl(ins), TAUT)))
    con2 = T(sl(PERM), exch, sl(TAUT), PERM)
    s = T(sl(SUM), exch, sl(con2))
    iden = T(ADD, TAUT)
    dni = D(PERM, iden)
    dne = D(PERM, D(sl(dni), D(PERM, iden)))
    rev = T(PERM, sl(dne))
    return ADD, s, rev, exch
# --- the last formula of the page
F_ = I(I(N(C), I(Q, N(P))), I(I(C, I(Q, R)), I(I(P, Q), I(P, R))))
G_ = I(I(AX_K, I(F_, T)), I(U, T))
def single():
    w = D(G_, G_); k = D(w, G_); x = D(G_, w); f = D(D(x, k), k)
    s = D(F_, AX_K)
    i = ap(('c', s), ('c', AX_K), ('c', AX_K)); K_ = ('c', AX_K)
    rev = prove(lam('g', ap(('c', F_), lam('n', ap(K_, ap('g', 'n'))), K_, ap(K_, i))), AX_K, s)
    return k, f, s, rev
if __name__ == "__main__":
    print(covers(frege_third(), AX_C), [covers(a, b) for a, b in zip(frege_last_three(), (CON, DNI, DNE))], covers(frege_reverse(), REV))
    l = lukasiewicz(); print([(n, x is not None) for n, x in l[4].items() if x is None], [covers(a, b) for a, b in zip(l, (AX_K, AX_S, REV))])
    r = russell(); print([covers(a, oo(b)) for a, b in zip(r, (AX_K, AX_S, REV))])
    z = single(); print([covers(a, b) for a, b in zip(z, (AX_K, F_, AX_S, REV))])
