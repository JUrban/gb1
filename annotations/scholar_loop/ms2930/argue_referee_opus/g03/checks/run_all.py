"""Referee's own checks for the account of Loewenheim's theorem (pp. 98-100). None of the first reader's code is used."""
import itertools as it, random
random.seed(20261226)
P=it.product
def out(k,ok,t): print(k,'PASS' if ok else 'FAIL',t)

# J01 closing lemma, COMPLETE for prefix (x)(Eu), one 2-place letter, 3 things: the matrix may be any set of types;
# the smallest matrix a correlation f makes true is {type(x,f(x))}, and larger matrices are then true a fortiori.
def ty(R,x,u): return (R[x][x],R[x][u],R[u][x],R[u][u],x==u)
ok=True;n=0
for b in P((0,1),repeat=9):
    R=[b[0:3],b[3:6],b[6:9]]
    for f in P(range(3),repeat=3):
        for r in (1,2,3):
            for E in it.combinations(range(3),r):
                if any(f[x] not in E for x in E): continue
                n+=1
                S=[[R[a][c] for c in E] for a in E]          # the part as a structure of its own
                mat={ty(R,x,f[x]) for x in range(3)}
                ok&=all(any(ty(S,i,j) in mat for j in range(r)) for i in range(r))
out('J01',ok,f'closing lemma, prefix (x)(Eu), one 2-place letter, 3 things: complete, {n} closed parts')

# J02 closing lemma for the prefix of the page itself, letters with 3,2,1 arguments; samples
def full(D,Ph,Ps,X,xs):
    return tuple(Ph[p] for p in P(xs,repeat=3))+tuple(Ps[p] for p in P(xs,repeat=2))+tuple(X[a] for a in xs)
ok=True;n=one=0
for _ in range(1500):
    D=range(4)
    Ph={p:random.random()<.5 for p in P(D,repeat=3)};Ps={p:random.random()<.5 for p in P(D,repeat=2)};X=[random.random()<.5 for _ in D]
    E=sorted(random.sample(D,random.choice((1,1,2,3))))
    f={t:((random.choice(E),random.choice(E)) if set(t)<=set(E) else (random.choice(D),random.choice(D))) for t in P(D,repeat=3)}
    mat={full(D,Ph,Ps,X,t+f[t]) for t in f}                  # smallest matrix true under f in the whole domain
    ren=dict(enumerate(E));e=range(len(E))
    Q={p:Ph[tuple(ren[a] for a in p)] for p in P(e,repeat=3)};q={p:Ps[tuple(ren[a] for a in p)] for p in P(e,repeat=2)};Y=[X[ren[a]] for a in e]
    ok&=all(any(full(e,Q,q,Y,t+w) in mat for w in P(e,repeat=2)) for t in P(e,repeat=3));n+=1;one+=len(E)==1
out('J02',ok,f'closing lemma, prefix (x)(y)(z)(Eu)(Ev), letters of 3,2,1 arguments, part of 4 things: {n} samples, {one} with one thing')

# J03 naming by the smallest unused number: the four ways 1 1 1 can go, and the stages from each
def name(pair,start,stages):
    num={start:1};th=[None,start];f={};done=0;ks=[1]
    for _ in range(stages):
        k=len(th)-1
        for t in sorted(P(range(1,k+1),repeat=3),key=lambda t:(max(t),t)):
            if t in f: continue
            w=pair(tuple(th[i] for i in t))
            for d in w:
                if d not in num: num[d]=len(th);th.append(d)
            f[t]=tuple(num[d] for d in w)
        ks.append(len(th)-1)
        if ks[-1]==ks[-2]: break
    return th,f,ks
ok=True;seen=set();worst=9
for first in ((0,7),(7,0),(7,7),(7,8)):
    for s in range(12):
        rnd=random.Random(s);memo={(0,0,0):first}
        def pair(t):
            if t not in memo:
                hi=max(t)+1; a=[rnd.choice(t+(hi,)),rnd.choice(t+(hi,))]
                if sorted(set(t))==list(t) or len(set(t))==1: a[rnd.randrange(2)]=hi if rnd.random()<.6 else a[0]
                if len(set(t))==1: a[0]=hi                       # x,x,x always goes to something greater: no finite part is closed
                memo[t]=tuple(a)
            return memo[t]
        th,f,ks=name(pair,0,3);seen.add(f[1,1,1])
        ok&=all(a<b for a,b in zip(ks,ks[1:])) and len(set(th[1:]))==len(th)-1
        for m in range(1,ks[-2]+1): ok&=all(t in f for t in P(range(1,m+1),repeat=3))
        worst=min(worst,ks[1])
out('J03',ok and seen=={(1,2),(2,1),(2,2),(2,3)} and worst==2,'naming from all four cases of the pair of 1 1 1 (page takes only 2,3): numbers grow, names distinct, all triples treated')

# J04 the case left out: if the correlation does close, naming stops in a finite closed part; otherwise it never stops
ok=True;st=0
for s in range(200):
    rnd=random.Random(s);lim=rnd.randint(1,6);memo={}
    pair=lambda t:memo.setdefault(t,(rnd.randint(0,lim),rnd.randint(0,lim)))
    th,f,ks=name(pair,0,30);E=set(th[1:])
    ok&=ks[-1]==ks[-2] and all(set(pair(t))<=E for t in P(E,repeat=3));st+=1
out('J04',ok,f'{st} correlations with finite range: naming stops and the things named are a closed finite part (the dichotomy that gives sense (b) in all cases)')

# J05 (a) without choice: with always fresh names the N-th m-tuple consists of numbers already in use
ok=True
for m in (1,2,3,4):
    for e in (1,2,3):
        ts=sorted(P(range(1,(9 if m<4 else 7)),repeat=m),key=lambda t:(max(t),t))
        ok&=all(max(t)<=1+e*i for i,t in enumerate(ts))
out('J05',ok,'fresh names: the N-th m-tuple uses only numbers <= 1+e(N-1), for m=1..4, e=1..3')

# J06 (a): tree of truth distributions for (x)(Eu)(R(x,u)&-R(x,x)&(R(x,x)vR(u,u)vA(u))&A(x)...): dead branches exist, so 'extensions of every length' is needed
def ok1(R,A,x,u): return R[x,u] and not R[x,x] and A[x]
def level(N):
    k=N+1;prs=list(P(range(k),repeat=2));r=[]
    for bits in P((0,1),repeat=len(prs)+k):
        R=dict(zip(prs,bits));A=bits[len(prs):]
        if all(ok1(R,A,i,i+1) for i in range(N)): r.append((R,A))
    return r
L=[level(N) for N in (1,2,3)]
cut=lambda RA,k:(tuple(sorted((p,v) for p,v in RA[0].items() if max(p)<k)),tuple(RA[1][:k]))
A1={cut(z,2) for z in L[0]};A2={cut(z,2) for z in L[1]};B2={cut(z,3) for z in L[1]};B3={cut(z,3) for z in L[2]}
out('J06',A2<A1 and B3<B2,f'tree without choice: every distribution restricts to the level below; {len(A1)-len(A2)} of {len(A1)} at level 1 and {len(B2)-len(B3)} of {len(B2)} at level 2 are dead ends')

# J07 dependent choice is needed for (b) also for a formula WITHOUT finite models (the reader's (x)(Ey)R has finite ones)
def hold(S,n): return all(not S[x][x] and any(S[x]) for x in range(n)) and all(not(S[x][y] and S[y][z]) or S[x][z] for x,y,z in P(range(n),repeat=3))
nofin=True
for n in (1,2,3,4):
    for b in P((0,1),repeat=n*n):
        if hold([b[i*n:i*n+n] for i in range(n)],n): nofin=False
serial=any(all(any(R[x]) for x in range(1)) for R in ([[1]],))
# proper extension of finite R-sequences: transitive, irreflexive, serial if R is
R={0:(1,2),1:(2,),2:(0,2)}
seq=[(a,) for a in R];lay=seq
for _ in range(4): lay=[s+(b,) for s in lay for b in R[s[-1]]];seq=seq+lay
ext=lambda s,t:len(s)<len(t) and t[:len(s)]==s
tr=all(ext(a,c) for a in seq for b in seq if ext(a,b) for c in seq if ext(b,c)) and all(any(ext(s,t) for t in seq) for s in seq if len(s)<5)
out('J07',nofin and serial and tr,'S(x,u)&-S(x,x)&(S(x,y)&S(y,z)->S(x,z)): no model with 1..4 things (complete); (x)(Ey)R has one with 1; S = proper extension of R-sequences satisfies it')

# J08 dual Skolem step inside a longer prefix, brought to the form all..all ex..ex, same domain (2 things)
D=(0,1);ok=True;yes=0;T=list(P(D,repeat=4));Q=list(P(D,repeat=2))
for _ in range(2500):
    p=random.choice((.3,.5,.7));B={t:random.random()<p for t in T}
    l=all(any(all(any(B[x,y,z,w] for w in D) for z in D) for y in D) for x in D);r=False
    for a in P(D,repeat=4):
        A=dict(zip(Q,a))
        if all(any(A[x,y] and (not A[x,q] or B[x,q,z,w]) for y in D for w in D) for x in D for q in D for z in D): r=True;break
    ok&=l==r;yes+=l
out('J08',ok and 0<yes<2500,f'(x)(Ey)(z)(Ew)B satisfied iff some A satisfies (x)(q)(z)(Ey)(Ew)[A(x,y)&(A(x,q)->B(x,q,z,w))]: 2500 B on 2 things, {yes} true')

# J09 the word of 99 r21: a correlation closed in 1..k with a formula that is satisfiable, not valid, for k things, prefix of the page
ok=True
for k in (1,2,3):
    F=lambda Y:all(any(Y[u] and Y[v] and Y[x] for u in range(k) for v in range(k)) for x,y,z in P(range(k),repeat=3))
    ok&=F([1]*k) and not F([0]*k)
out('J09',ok,'99 r21 with identisch is false for the prefix of the page, k=1..3; with erfuellbar it is the closing lemma')
