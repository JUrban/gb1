"""Checks for 94 r04.4.  Own evaluator; no outside files."""
import itertools as it, random
random.seed(94)
def rep(ok,k,t): print(k,'PASS' if ok else 'FAIL',t)
def cls(n,j):            # things j, j+1, ..., n-1 (counted from 0) are not told apart
    return [min(i,j) for i in range(n)]
def ones(n): return list(it.product((0,1),repeat=n))
def blind1(n,j): c=cls(n,j); return [f for f in ones(n) if all(f[i]==f[c[i]] for i in range(n))]
def rels(n): return ({(a,b):v[a*n+b] for a in range(n) for b in range(n)} for v in it.product((0,1),repeat=n*n))
def blind2(n,j):         # by definition: value unchanged when blind things are exchanged, argument by argument
    c=cls(n,j); return [r for r in rels(n) if all(r[a,b]==r[c[a],c[b]] for a in range(n) for b in range(n))]
# K01 all 256 matrices F(A(x),A(y),A(u)), prefix (x)(y)(Eu)
def val1(F,fs,n): return all(any(F>>(4*f[x]+2*f[y]+f[u])&1 for u in range(n)) for f in fs for x in range(n) for y in range(n))
ok=True;nv=0
for F in range(256):
    two=val1(F,ones(2),2);nv+=two
    for n in (3,4,5):
        ok&= two==val1(F,ones(n),n)==val1(F,blind1(n,1),n)==val1(F,blind1(n,2),n)
rep(ok,'K01',f'(x)(y)(Eu), one one-place letter, all 256 matrices ({nv} valid): two things = all functions = blind from 2nd on = blind from 3rd on, n=3,4,5')
# K02 numbers of blind relations: those of the quotient
B3=blind2(4,2);B2=blind2(4,1)
rep(len(B3)==2**9 and len(B2)==2**4,'K02','two-place functions on 4 things: blind from 3rd on 512 = those on 3 things; from 2nd on 16 = those on 2')
# K03 quotient keeps truth for every prefix (random matrices in R)
at=[(p,q) for p in range(3) for q in range(3)]
def rF(k,w,vars_=3): # random CNF in atoms R(v_p,v_q)
    a=[(p,q) for p in range(vars_) for q in range(vars_)]
    return [[(random.choice(a),random.randint(0,1)) for _ in range(w)] for _ in range(k)]
def ev(F,r,v): return all(any(r[v[p],v[q]]==s for (p,q),s in c) for c in F)
def tr(pre,F,r,n,v=()):
    if len(v)==len(pre): return ev(F,r,v)
    g=(tr(pre,F,r,n,v+(d,)) for d in range(n))
    return all(g) if pre[len(v)]=='A' else any(g)
ok=True;c=[0,0]
for pre in it.product('AE',repeat=3):
    for _ in range(6):
        F=rF(3,2)
        for r in random.sample(B3,40):
            q={(a,b):r[a,b] for a in range(3) for b in range(3)}
            t=tr(pre,F,r,4);c[t]+=1;ok&= t==tr(pre,F,q,3)
rep(ok and min(c)>100,'K03',f'blind from 3rd on, 4 things against its 3 classes: same truth value, all 8 prefixes ({c[1]} true, {c[0]} false; samples)')
# K04 page's prefix, two-place letter
R2=list(rels(2));R3=list(rels(3));ok=True;c=[0,0]
for _ in range(400):
    k=random.choice((1,1,2));F=rF(k,random.choice((3,4,5)),5)
    pre='AAEEE'
    v2=all(tr(pre,F,r,2) for r in R2); v3=all(tr(pre,F,r,3) for r in R3)
    vb=all(tr(pre,F,r,4) for r in random.sample(B3,60)) if v2 else None
    c[v2]+=1; ok&= v2==v3 and vb in (None,True)
rep(ok and min(c)>20,'K04',f'(x)(y)(Eu)(Ev)(Ew), two-place letter: valid on 2 iff valid on 3 classes ({c[1]} valid, {c[0]} not; samples)')
# K05 outside the prefix the two senses differ
def three(fs,gs,n): # not: three things pairwise different in (A,B)
    return all(not any(len({(f[a],g[a]) for a in t})==3 for t in it.combinations(range(n),3)) for f in fs for g in gs)
def two_only(n,j): return three(blind1(n,j),blind1(n,j),n)
rep(three(ones(2),ones(2),2) and two_only(4,1) and not two_only(4,2),'K05','"no three things pairwise different in A,B": valid on 2 and for blind-from-2nd, refuted for blind-from-3rd')
# K06 two things needed: (x)(y)(Eu)(not A(x) v A(y))
F=sum(1<<(4*a+2*b+u) for a in(0,1) for b in (0,1) for u in (0,1) if (not a) or b)
rep(val1(F,ones(1),1) and not val1(F,ones(2),2),'K06','(x)(y)(Eu)(~A(x) v A(y)) valid on 1 thing, not on 2')
# K07 general remark r06-r08: valid on 3 -> valid on 2, by pulling back along 3->2
ok=True
for pre in it.product('AE',repeat=3):
    for _ in range(15):
        F=rF(2,2); m=[0,1,1]
        for r in R2:
            p={(a,b):r[m[a],m[b]] for a in range(3) for b in range(3)}
            ok&= tr(pre,F,r,2)==tr(pre,F,p,3)
rep(ok,'K07','functions on 2 things pulled back to 3 (2nd thing doubled) keep the truth value, all 8 prefixes (samples)')
