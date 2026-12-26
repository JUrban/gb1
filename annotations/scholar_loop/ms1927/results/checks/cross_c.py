"""Matters across units, part C (pages 82-117)."""
import sys, itertools as it
sys.path.insert(0, 'tools'); sys.path.insert(0, 'units/n16/checks')
import logic, fol
from logic import taut, valid_upto, satisfiable_upto
from fol import prove
C = {}
def X(k):
    def d(f): C[k] = f; return f
    return d
def subs(D):
    D = list(D)
    for k in range(len(D)+1):
        for c in it.combinations(D, k): yield frozenset(c)
imp = lambda a, b: (not a) or b
d1 = lambda a: a-1 if a else 0
def dl(a, b):
    for _ in range(b): a = d1(a)
    return a
SOL = "((ex a. D(a)) & (all a. all b. (D(a) & D(b) -> a = b)))"

@X('X29')
def _():
    # n16's structure: 0 -> 1 -> 2 -> 1, extra thing j; '=' read as a relation E
    D = [0,1,2,'j']; Z = {0,1,2}; s = {0:1,1:2,2:1,'j':'j'}; d = {0:0,1:'j',2:1,'j':'j'}
    E = {(x,x) for x in D} | {('j',0),('j',2)}
    def eq(prem): return all(imp((x in Z and y in Z or not prem) and (x,y) in E, all(imp(x in S, y in S) for S in subs(D))) for x in D for y in D)
    ax = all((d[s[x]],x) in E and s[x] in Z and (s[x],0) not in E for x in Z) and all(imp(0 in S and all(imp(x in S, s[x] in S) for x in D), Z <= S) for S in subs(D))
    lost = (s[0],s[2]) in E and (0,2) not in E
    A = ax and eq(True) and lost and not eq(False)
    # correctness (p.115): identical numerals or false antecedent -> every instance correct with or without the premise
    T = [('n',k) for k in range(4)] + [('d0',)]           # numerals and one figure that is no numeral
    isn = lambda t: t[0] == 'n'; e = lambda a, b: isn(a) and a == b
    corr = all(imp(e(a,b), imp(a in S, b in S)) and imp(isn(a) and isn(b), imp(e(a,b), imp(a in S, b in S))) for a in T for b in T for S in map(set, subs(T)))
    return A and corr, "with the premise Za & Zb on the equality axiom a'=b' -> a=b is not derivable (4 things); every instance is correct with or without the premise: the premise is harmless for p.115's proof and harmful for p.82's derivation"
@X('X30')
def _():
    n = 6; ok = True; sol = True
    for A in subs(range(n)):
        F = lambda a: a in A and all(c not in A for c in range(a))
        K = [a for a in range(n) if imp(bool(A), F(a)) and imp(not A, a == 0)]
        ok &= len(K) == 1 and all(imp(b in A, K[0] in A and K[0] <= b) for b in range(n)) and imp(K[0] != 0, K[0] in A)
        if not A: sol = any(F(a) for a in range(n))
    br = taut("((E -> F) & (~E -> Z)) <-> (((E -> F) & ~E) -> Z)")
    return ok and not sol and not br, "K_A has exactly one a for all 64 sets below 6 and its a satisfies the three axioms of p.98; the plain least-number formula has none for the empty set (p.83 end, p.84 r10); without p.97 r10's bracket the formula is another one"
@X('X31')
def _():
    # p.85: Ab -> A eps ; eps = b' -> not Ab. Allowed values for A={0,2}, {1,2,3}, ...
    n = 5; al = lambda A: {e for e in range(n) if e in A and not (e and e-1 in A)}
    weak = al({0,2}) == {0,2}; ind = True
    for A in subs(range(n)):
        if A: ind &= min(A) in al(A)
    pr = prove(["A[b] -> A[e(0)]", "e(0) = c' -> ~A[c]", "a != 0 -> a = d(a)'"], "A[b] -> (A[0] | (ex a. (~A[a] & A[a'])))", ['0','b','e(0)','d(e(0))'])
    return weak and ind and pr, "for A={0,2} the choices 0 and 2 are both allowed (p.85), p.98's axioms allow only 0; p.85's formula r19 follows from the two properties and the predecessor formula (proved, ground instances)"
W = 'w'
@X('X32')
def _():
    # numbers and w: w'=w, d(w)=w, D(w,w)=D(n,w)=0, D(w,n)=w
    N = 8; dom = list(range(N)) + [W]; s = lambda a: W if a == W else a+1; d = lambda a: W if a == W else d1(a)
    D = lambda a, b: (0 if b == W else W if a == W else max(a-b, 0))
    le = lambda a, b: D(a,b) == 0
    rec = all(D(a,0) == a and D(a,s(b)) == d(D(a,b)) for a in dom for b in dom) and all(s(a) != 0 and d(s(a)) == a for a in dom) and all(imp(a != 0, a == s(d(a))) for a in dom)
    three = True
    for A in subs(list(range(5)) + [W]):
        v = [e for e in dom if all(imp(b in A, e in A and le(e,b)) for b in A) and imp(e != 0, e in A) and (A or e == 0)]
        three &= len(v) >= 1
    r25 = D(s(d(W)), d(W)) == s(0); shift = all(D(s(a),s(b)) == D(a,b) for a in dom for b in dom)
    lt = lambda a, b: D(b,a) != 0
    return rec and three and shift and not r25 and not lt(W, s(W)), "one model for both units: p.98's three axioms, d and D equations, D(a',b')=D(a,b) hold, induction fails, and a<a' fails at w: p.98 does not supply the a<a' that p.85 r13-r15 needs"
@X('X33')
def _():
    # NEW: with the recursion schema (functionals containing eps/quantifiers, pp.81, 82, 86) induction does follow from (I), (II) of p.98.
    # H[u]: all a. D(a',u') = D(a,u);  G[u] = P[u] & H[u] & D(u',u) = 0';  c(u) = u' if G[u] else 0 ; f(0)=0, f(x')=c(f(x)) ; V[v]: ex x. ~G[x] & f(x)=v ; e = eps V
    R = ["D(a,0) = a", "D(a,b') = d(D(a,b))", "d(a') = a", "a' != 0"]
    st = {}
    st['H0'] = prove(R, "D(a',0') = D(a,0)", ['0','a',"a'"])
    st["H'"] = prove(R + ["D(x',v(0)') = D(x,v(0))"], "D(a',v(0)'') = D(a,v(0)')", ['a',"a'",'v(0)',"v(0)'"])
    st['G0'] = prove(R, "D(0',0) = 0'", ['0',"0'"])
    st["G'"] = prove(["D(x',v(0)') = D(x,v(0))", "D(v(0)',v(0)) = 0'"], "D(v(0)'',v(0)') = 0'", ['0','v(0)',"v(0)'"])
    # G[0], G[u]->G[u'] are now premises
    G = ["G[0]", "G[u] -> G[u']"]
    c = ["G[u] -> c(u) = u'", "~G[u] -> c(u) = 0", "f(0) = 0", "f(x') = c(f(x))"]
    st['f in G at x+1'] = prove(G + c, "G[f(x')]", ['x','f(x)','0'])
    PRED = "a != 0 -> a = d(a)'"
    st['f in G'] = prove(["G[0]", "f(0) = 0", "G[f(x')]", PRED], "G[f(w(0))]", ['0','w(0)','d(w(0))'])
    st['end'] = steps_end()
    return all(st.values()), str(st) if not all(st.values()) else "derivation found and checked step by step: from (I), (II), the predecessor formula, the D equations and one recursion whose clause contains the predicate, P0 and Pa->Pa' give Pb"
CTL = ["x0(0) = y(0)'", "~G[y(0)]", "G[f(x)]", "f(x') = c(f(x))", "G[u] -> c(u) = u'", "f(x0(0)) = e(0)", "~G[x] -> V[f(x)]", "G[u] -> D(u',u) = 0'", "0' != 0"]
def steps_end():
    # e0 = least of V; x = a witness, y = d(x)
    a = prove(["G[0]", "~G[x0(0)]", "a != 0 -> a = d(a)'", "G[u] -> G[u']"], "x0(0) = d(x0(0))' & ~G[d(x0(0))]", ['0','x0(0)','d(x0(0))'])
    b = prove(["x0(0) = y(0)'", "~G[y(0)]", "G[f(x)]", "f(x') = c(f(x))", "G[u] -> c(u) = u'", "f(x0(0)) = e(0)", "~G[x] -> V[f(x)]", "V[b] -> D(e(0),b) = 0", "G[u] -> D(u',u) = 0'", "0' != 0"], "0 != 0", ['0','y(0)','f(y(0))','x0(0)'])
    ctl = prove(CTL, "0 != 0", ['0','y(0)','f(y(0))','x0(0)'])            # control: without (II) no contradiction is found
    return a and b and not ctl
@X('X34')
def _():
    n = 14; R = range(n); lt = lambda a, b: dl(b, a) != 0
    ok = all(dl(a,b) == max(a-b,0) for a in R for b in R) and all(dl(a+1,b+1) == dl(a,b) for a in R for b in R) and all(lt(a,b) or lt(b,a) or a == b for a in R for b in R)
    ex8 = all((dl(a,b) == 0) == (a <= b) for a in R for b in R)
    use = all(dl(a, d1(a)) == 1 for a in range(1, n)) and all((not lt(c, b+1)) or c <= b for b in R for c in R)
    st = prove(["D(a,0) = a","D(a,b') = d(D(a,b))","d(a') = a","D(x',v(0)') = D(x,v(0))"], "D(a',v(0)'') = D(a,v(0)')", ['a',"a'",'v(0)',"v(0)'"])
    return ok and ex8 and use and st, "D of p.116 is the function asked for in exercise 3 of p.8; the facts used on pp.83, 97, 98 (comparability, c<b' -> c<=b, D(a,da)=1) hold for numbers up to 13; the step of D(a',b')=D(a,b) is proved"
@X('X35')
def _():
    # greatest unreduced thread length: two branches with an obstacle each, equal length
    ms = lambda tree: max(tree); one = (5, 5)
    after_one = (4, 5); after_all = (4, 4)
    return ms(after_one) == ms(one) and ms(after_all) < ms(one), "two obstacles of equal greatest length: removing one leaves the greatest length, removing all lowest ones of a round lowers it"
@X('X36')
def _():
    # toy proof of 0=0 (n18 L11), own expansion: 'all x' -> conjunction over a list
    def start(L, avals, bfun=0):
        al = lambda f: all(f(x) for x in L); out = []
        out += [imp(al(lambda x: x == 0), a+1 == 0) for a in avals]          # (x)(x=0) -> a'=0 with each a put in
        out.append(imp(al(lambda a: a+1 == 0), bfun+1 == 0))                 # (a)(a'=0) -> 0'=0
        return out
    bad = not all(start([0],[0])); long_ok = all(start([0,1],[0,1]))
    never = all(any(k+1 not in L for k in L) for L in (list(range(m)) for m in range(1, 10)))
    real = valid_upto("((all x. (x = o)) -> Z) & (Z -> Y) & ~Y -> ~(all x. (x = o))", 3) is None
    return bad and long_ok and never and real, "end-piece list {0}: a starting formula becomes 0=0 -> 0'=0, false; with {0,1} all come out right by luck; every common list {0..n} calls for n+1: the step on which p.116 rests is not proved on pp.91-92"
@X('X37')
def _():
    f = lambda s: valid_upto(s, 3) is None
    a = f(f"{SOL} & (ex a. (D(a) & S(a))) & (ex a. (D(a) & (S(a) -> T(a)))) -> (ex a. (D(a) & T(a)))")
    b = valid_upto("(ex a. D(a)) & (ex a. (D(a) & S(a))) & (ex a. (D(a) & (S(a) -> T(a)))) -> (ex a. (D(a) & T(a)))", 2) is not None
    c = f(f"{SOL} -> ((ex a. (D(a) & T(a))) <-> (all a. (D(a) -> T(a))))")
    d = valid_upto(f"{SOL} -> ((ex a. T(a)) <-> (all a. (D(a) -> T(a))))", 2) is not None
    return a and b and c and d, "the replaced detachment of p.94/95 holds, uniqueness is used; the long form (p.95 r03) is the replacement of T(eps), the short form of r04, r05 is not (2 things)"
@X('X38')
def _():
    # p.99: value of A must not depend on eps. Two eps, the second inside: e2 for B(x, e1). Example with dependence breaks 'first z0'
    n = 3; found = None
    for T in it.product((False,True), repeat=9):
        A = lambda x, e: T[3*x+e]
        if A(0,0): continue
        z = [x for x in range(n) if A(x,0)]
        if z and any(A(t,z[0]) for t in range(n)) and not A(z[0],z[0]): found = T; break
    ok = all((lambda z0: all(imp(t in A, z0 in A and z0 <= t) for t in range(5)))(min(A) if A else 0) for A in subs(range(5)))
    return found is not None and ok, "independent A: putting the first number with A works for all 32 sets; if A changes with the value put for eps the step can fail: p.117 states the condition p.99 leaves out"
@X('X39')
def _():
    ex = valid_upto("(all a. ex b. R(a,b)) -> (ex b. all a. R(a,b))", 2) is not None
    k = 0
    for b in it.product(range(2), repeat=6):
        B = lambda u, x: b[2*x+u]
        for a0 in range(2):
            fs = lambda n: [f for f in it.product(range(2), repeat=4) if f[0] == a0 and all(f[x+1] == B(f[x],x) for x in range(n))]
            for ch in it.product(*[fs(n)[:3] + fs(n)[-2:] for n in range(4)]):
                F = [ch[x][x] for x in range(4)]; k += 1
                if F[0] != a0 or any(F[x+1] != B(F[x],x) for x in range(3)): return False, 'diag'
    desc = all(all(n-x-1 < n-x for x in range(n)) for n in range(1, 20))
    return ex and desc, f"p.79: 'all-exists' does not give 'exists-all'; the step of p.102 r18-r21 is of this kind (descending rows exist for each n, none for all); choosing f_n by p.117 and F(x)=f_x(x) works in all {k} cases tried"
@X('X40')
def _():
    # order without recursion: b >= a iff b lies in every set that contains a and is closed under ' (p.37); initial segment 0..m, ' partial
    m = 7; dom = range(m+1); closed = [S for S in subs(dom) if all(x+1 in S or x == m for x in S)]
    ok = all((all(imp(a in S, b in S) for S in closed)) == (a <= b) for a in dom for b in dom)
    lt = lambda a, b: a+1 <= m and all(imp(a+1 in S, b in S) for S in closed)
    f = all(imp(lt(a,n), lt(a+1,n+1)) for a in range(m-1) for n in range(m)) and all(imp(lt(a,n+1), lt(a,n) or a == n) for a in dom for n in range(m)) and not any(lt(a,0) for a in dom)
    return ok and f, "the order can be had from p.37's 'in every closed set' (functions with value 0 as sets), with the facts p.102 uses (a<n -> a'<n'; a<n' -> a<n or a=n; no a<0), on 0..7"
@X('X41')
def _():
    # p.25 insert, p.26, p.27: infinite sets of places <-> rows without period 0 <-> reals in (0,1]: finite test with periodic rows
    from fractions import Fraction as F
    seen = {}
    for pre in range(0, 4):
        for w in it.product((0,1), repeat=pre):
            for per in range(1, 4):
                for v in it.product((0,1), repeat=per):
                    if not any(v): continue
                    x = sum(F(b, 2**(i+1)) for i, b in enumerate(w)) + F(1, 2**pre)*sum(F(b, 2**(i+1)) for i, b in enumerate(v))/(1-F(1, 2**per))
                    row = (list(w) + list(v)*12)[:12]
                    if seen.setdefault(x, row) != row: return False, str(x)
    return max(seen) == 1 and min(seen) > 0, f"{len(seen)} different periodic rows without period 0 give different reals, all in (0,1]"
@X('X42')
def _():
    # chain of a under phi (p.33/34) = Frege's Phi(a,.) with F(x,y): y = phi(x) (p.37)
    n = 4; ok = True
    for f in it.product(range(n), repeat=n):
        S = [A for A in subs(range(n)) if all(f[x] in A for x in A)]
        for a in range(n):
            chain = frozenset.intersection(*[A for A in S if a in A]); P = {b for b in range(n) if all(imp(a in A and all(imp(x in A, f[x] in A) for x in A), b in A) for A in subs(range(n)))}
            ok &= chain == P
    return ok, "for all 256 maps on 4 things the least chain containing a is the set of the b with Phi(a,b)"
