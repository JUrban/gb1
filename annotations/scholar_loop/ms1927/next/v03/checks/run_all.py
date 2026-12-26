"""Checks for answer.md.  Finite calculations only; what is proved for all cases is argued in answer.md."""
import itertools, math
from fractions import Fraction as F
from functools import lru_cache
def out(k, ok, msg): print(k, 'PASS' if ok else 'FAIL', msg)

# K01 the schema of the note: value at n+1 by substitution from the value at n and earlier functions (numbers from 1)
def rec(g, h): 
    def f(a, n):
        v = g(a)
        for i in range(1, n): v = h(a, i, v)
        return v
    return f
suc = lambda x: x + 1
add = rec(lambda a: suc(a), lambda a, i, v: suc(v))
mul = rec(lambda a: a, lambda a, i, v: add(v, a))
pw = rec(lambda a: a, lambda a, i, v: mul(v, a))
out('K01', all(add(a,b)==a+b and mul(a,b)==a*b for a in range(1,16) for b in range(1,16))
    and all(pw(a,b)==a**b for a in range(1,5) for b in range(1,5)), 'sum, product, power arise by the schema of the note')

# K02 such a recursion is expressible by + and . alone: Goedel's beta codes its course of values
def beta(c, d, i): return c % (1 + (i + 1) * d)
def code(s):
    d = math.factorial(max(len(s), *s)); c, M = 0, 1
    for i, a in enumerate(s):
        m = 1 + (i + 1) * d
        assert math.gcd(M, m) == 1
        c += M * (((a - c) * pow(M, -1, m)) % m); M *= m
    return c, d
def certified(g, h, a, n):
    s = [g(a)]
    for i in range(1, n): s.append(h(a, i, s[-1]))
    c, d = code(s)
    return beta(c,d,0)==g(a) and all(beta(c,d,i)==h(a,i,beta(c,d,i-1)) for i in range(1,n))
out('K02', all(certified(lambda a: a, lambda a,i,v: v*a, a, n) for a in range(1,4) for n in range(1,6))
    and all(certified(lambda a: a, lambda a,i,v: v+a, a, n) for a in range(1,7) for n in range(1,7))
    and all(code(s) and [beta(*code(s),i) for i in range(4)]==list(s) for s in itertools.product(range(4),repeat=4)),
    'beta function codes the course of values (product, power; all 256 sequences of length 4 below 4)')

# K03 a wider, nested recursion also has a finite certificate, so its graph is definable by + and . as well
def ack_table(m, n):
    T = {}
    def A(m, n):
        if (m,n) not in T: T[m,n] = n+1 if m==0 else A(m-1,1) if n==0 else A(m-1, A(m,n-1))
        return T[m,n]
    A(m,n); return T
def good(T):
    for (m,n),v in T.items():
        if m==0: ok = v==n+1
        elif n==0: ok = T.get((m-1,1))==v
        else: ok = (m,n-1) in T and T.get((m-1,T[m,n-1]))==v
        if not ok: return False
    return True
out('K03', all(good(ack_table(m,n)) for m in range(3) for n in range(6)) and ack_table(2,3)[2,3]==9,
    'nested recursion: finite tables checked clause by clause')

# K04 without the operations: a relation definable from Seq and = is, for some K, a union of cells
# (min(x,K+1), min(y,K+1), x-y if |x-y|<=K, else 'far'): Seq cannot tell which of two far numbers is larger.
#  Closure "uy<vx & R(x,y) -> R(u,v)" forces cell -> cell.
def strongly(K):
    N = 2*(K+3)**2; L = K+1
    cell = lambda x,y: (min(x,L), min(y,L), x-y if abs(x-y)<=K else 'far')
    lo, hi = {}, {}
    for x in range(1,N+1):
        for y in range(1,N+1):
            c, q = cell(x,y), F(x,y)
            lo[c] = min(lo.get(c,q),q); hi[c] = max(hi.get(c,q),q)
    E = {c: [d for d in hi if lo[d] < hi[c]] for c in hi}
    def reach(E, s):
        S, st = {s}, [s]
        while st:
            for d in E[st.pop()]:
                if d not in S: S.add(d); st.append(d)
        return S
    s = next(iter(E)); B = {c: [d for d in E if c in E[d]] for c in E}
    return len(reach(E,s)) == len(E) == len(reach(B,s))
out('K04', all(strongly(K) for K in range(1,6)),
    'Seq and = alone, K=1..5: closed unions of cells are only the empty and the full one, so none satisfies S(R)')

# K05 the clauses of truth fix exactly one set of sentences of rank <= n, and the sets increase with n
# toy language: atoms with fixed values, not, and, (x) over two things
base = {'p1':True,'p2':False}
S0 = [('at',a) for a in base]
S1 = [('no',('at','p1')),('no',('at','p2')),('et',('at','p1'),('at','p2')),('all','p',None)]
S2 = [('no',S1[1]),('no',S1[3]),('et',S1[0],('at','p1'))]
rank = {**{s:0 for s in S0}, **{s:1 for s in S1}, **{s:2 for s in S2}}
def clause(s, X):
    if s[0]=='at': return base[s[1]]
    if s[0]=='no': return s[1] not in X
    if s[0]=='et': return s[1] in X and s[2] in X
    return all(('at','p%d'%i) in X for i in (1,2))
Ts = []
allS = list(rank)
for n in range(3):
    sol = []
    for bits in range(2**len(allS)):
        X = {s for i,s in enumerate(allS) if bits>>i&1}
        if all((s in X) == (rank[s]<=n and clause(s,X)) for s in allS): sol.append(X)
    Ts.append(sol)
out('K05', all(len(t)==1 for t in Ts) and Ts[0][0] < Ts[1][0] < Ts[2][0], 'truth clauses up to rank n: one solution each among 512 sets; increasing')

# K06 from the cut alone the set of numbers is recovered (ternary digits 0 and 1)
def real(X): return sum((F(1,3**k) for k in X), F(0))
def decode(cut, m):          # cut(q): is q < alpha ?
    got, q = set(), F(0)
    for k in range(1, m+1):
        t = q + F(1,3**k)
        # digit 1 exactly if alpha >= t, i.e. every rational below t lies in the cut; t - 1/(4*3^k) decides it
        if cut(t - F(1,4*3**k)): got.add(k); q = t
    return got
ok = True
for m in (8,):
    for r in range(1,m+1):
        for X in itertools.combinations(range(1,m+1), r):
            a = real(X); ok &= decode(lambda q: q < a, m) == set(X) and 0 < a < F(1,2)
out('K06', ok, 'cut -> set: all 255 non-empty subsets of 1..8 recovered')

# K07 V for an increasing chain of cuts is the cut of the upper bound, and codes the union of the sets
chain = [{2},{2,3},{2,3,5},{2,3,5,6}]
box = [(x,y) for x in range(1,61) for y in range(1,61)]
V = {(x,y) for x,y in box if any(F(x,y) < real(X) for X in chain)}
top = real(set().union(*chain))
out('K07', V == {(x,y) for x,y in box if F(x,y) < top} and decode(lambda q: any(q < real(X) for X in chain), 6) == {2,3,5,6},
    'V of a chain is the cut of the upper bound and gives back the union')

# K08 the claim does not hold of every P: if P holds of one R only, V is that R; a family closed under unions keeps V
R = {(x,y) for x,y in box if F(x,y) < F(2,3)}
V1 = set().union(*[Q for Q in [R]])
fam = [frozenset(c) for r in range(4) for c in itertools.combinations(range(3), r)]
out('K08', V1 == R and all(frozenset().union(*P) in fam for r in range(1,9) for P in itertools.combinations(fam, r)),
    'V stays inside for P true of one R, and inside a family closed under unions')
