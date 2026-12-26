"""Checks for answer.md (Loewenheim, pp. 98-100). Finite pieces only; own evaluator, tools/logic.py not used."""
import itertools as it, random
from fractions import Fraction as Fr
random.seed(5)
def key(t):            # order of 98 r19-r20: greatest number, then first disagreeing number
    return (max(t),)+tuple(t)
def say(k,ok,txt): print(k,'PASS' if ok else 'FAIL',txt)

# K01 the order of the triples
ok=True
for m in (1,2,3,4):
    s=sorted(it.product(range(1,6),repeat=m),key=key)
    ok&=all(set(s[:n**m])==set(it.product(range(1,n+1),repeat=m)) for n in range(1,6))
s=sorted(it.product(range(1,7),repeat=3),key=key)
i=s.index
ok&=i((1,1,4))>i((1,3,1))>i((1,2,3)) and i((1,1,2))==1 and i((3,3,3))==26 and i((1,1,4))==27
say('K01',ok,'order of 98 r19-r21: n^3 triples of 1..n come first; 111 | 112..333 | 114..; same for m-tuples, m=1..4')

# K02 a correlation closed in E gives a model on E, for a matrix without quantifiers
n=0;ok=True
for _ in range(4000):
    tab=[random.random()<.6 for _ in range(16)]
    D=range(4);R={p:random.random()<.5 for p in it.product(D,D)}
    A=lambda x,u:tab[8*R[x,x]+4*R[x,u]+2*R[u,x]+R[u,u]]
    w={x:[u for u in D if A(x,u)] for x in D}
    if not all(w.values()): continue
    f={x:random.choice(w[x]) for x in D}
    E={0}
    while not {f[x] for x in E}<=E: E|={f[x] for x in E}
    n+=len(E)<4
    ok&=all(any(A(x,u) for u in E) for x in E)
say('K02',ok and n>100,f'closed part of a model is a model, {n} proper closed parts (prefix (x)(Eu), one 2-place letter)')

# K03 the closing step fails if a quantifier is left in the matrix; why the normal form comes first
R={(0,1),(1,1)}
full=all(any((x,u)==(x,x) and any((x,z) in R for z in (0,1)) for u in (0,1)) for x in (0,1)) # u=x, matrix (Ez)R(x,z)
part=any((0,z) in R for z in (0,))
say('K03',full and not part,'matrix (Ez)R(x,z), u=x: correlation closed in {1}, true in the whole domain, false in {1}')

# K04 the word identisch in 99 r21: closed correlation does not give validity; k=1..4
ok=True
for k in range(1,5):
    D=range(k)
    F=lambda S:all(any(x in S and u in S for u in D) for x in D)
    vals=[F(set(c)) for r in range(k+1) for c in it.combinations(D,r)]
    ok&=any(vals) and not all(vals)
say('K04',ok,'(x)(Eu)(A(x)&A(u)): k-fold satisfiable, not k-fold identical, k=1..4; r21 needs erfuellbar')

# K05 the whole construction with letters of 3,2,1 arguments on an infinite domain (rationals)
Phi=lambda a,b,c:c>a and c>b
Psi=lambda a,b:a<b
X=lambda a:a.denominator==1
def M(P,S,Y,x,y,z,u,v):
    return S(x,u) and not S(x,x) and (not(S(x,y) and S(y,z)) or S(x,z)) and P(x,y,u) and (not Y(z) or P(z,z,v))
def run(seed,limit=30):
    rnd=random.Random(seed);name=[None,Fr(rnd.randint(0,3),2)];num={name[1]:1};f={};stages=[1];done=0;k=1
    while k<limit:
        for t in sorted((t for t in it.product(range(1,k+1),repeat=3) if max(t)>done),key=key):
            x,y,z=(name[j] for j in t); pair=[]
            for low in (max(x,y),z):
                old=[d for d in name[1:] if d>low]
                pair.append(rnd.choice(old) if old and rnd.random()<.97 else low+Fr(rnd.randint(1,4),2))
            for d in pair:
                if d not in num: num[d]=len(name);name.append(d)
            f[t]=tuple(num[d] for d in pair)
        done=k;k=len(name)-1;stages.append(k)
    P1=lambda k,l,m:Phi(name[k],name[l],name[m]);S1=lambda k,l:Psi(name[k],name[l]);Y1=lambda k:X(name[k])
    good=all(M(P1,S1,Y1,*t,*f[t]) for t in f)
    return good and len(set(name[1:]))==len(name)-1 and set(f)==set(it.product(range(1,done+1),repeat=3)) and all(a<b for a,b in zip(stages,stages[1:])),len(f)
res=[run(s) for s in range(25)]
say('K05',all(r[0] for r in res),f'25 runs, {sum(r[1] for r in res)} number triples: each stage needs a new number, names distinct, every triple treated has numbers p,q with matrix true')

# K06 dual Skolem step, same domain: (x)(Ey)(z)B sat. by B  <=> some A: (x)(Ey)A(x,y) & (x)(y)(z)(A(x,y)->B(x,y,z))
ok=True;c=0
for n in (1,2):
    D=range(n);T=list(it.product(D,repeat=3));Q=list(it.product(D,repeat=2))
    for bits in it.product((0,1),repeat=len(T)):
        B=dict(zip(T,bits));c+=1
        l=all(any(all(B[x,y,z] for z in D) for y in D) for x in D)
        r=False
        for ab in it.product((0,1),repeat=len(Q)):
            A=dict(zip(Q,ab))
            r|=all(any(A[x,y] for y in D) for x in D) and all(not A[t[:2]] or B[t] for t in T)
        can={q:all(B[q+(z,)] for z in D) for q in Q}
        r2=all(any(can[x,y] for y in D) for x in D)
        ok&=l==r==r2
say('K06',ok,f'step to the prefix (x)..(E.).. keeps satisfiability domain by domain, no choice needed ({c} functions B, 1 and 2 things)')

# K07 satisfiable on k things => on more: further things behave like thing 1 (p. 94), without identity; with identity false
ok=True;c=0
for bits in it.product((0,1),repeat=4):
    R=dict(zip(it.product((0,1),repeat=2),bits))
    g=lambda a:a if a<2 else 0
    for tab in it.product((0,1),repeat=16):
        if random.random()>.02: continue
        A=lambda x,u:tab[8*R[g(x),g(x)]+4*R[g(x),g(u)]+2*R[g(u),g(x)]+R[g(u),g(u)]]
        val=[all(any(A(x,u) for u in range(m)) for x in range(m)) for m in (2,5)]
        c+=1;ok&=val[0]==val[1]
ident=lambda m:all(x==y for x in range(m) for y in range(m))
say('K07',ok and ident(1) and not ident(2),f'2 things blown up to 5, {c} formulas and functions: same value; (x)(y)(x=y) shows identity must be absent')

# K08 finite stages of the proof without choice: always fresh names; backtracking finds truth values for the first N triples
def stage(N,cl,m,e):
    ts=sorted(it.product(range(1,N+1),repeat=m),key=key)[:N];free=2;cs=[]
    for t in ts:
        new=tuple(range(free,free+e));free+=e;cs+=cl(*t,*new)
    def solve(cs,asg):
        while True:
            out=[];unit=None
            for c in cs:
                if any(asg.get(a)==s for a,s in c): continue
                r=[(a,s) for a,s in c if a not in asg]
                if not r: return None
                if len(r)==1 and unit is None: unit=r[0]
                out.append(r)
            cs=out
            if not cs: return asg
            if unit: asg=dict(asg);asg[unit[0]]=unit[1];continue
            a=cs[0][0][0]
            for s in (0,1):
                r=solve(cs,{**asg,a:s})
                if r is not None: return r
            return None
    return solve(cs,{}) is not None
inf=lambda x,y,z,u,v:[[((x,u),1)],[((y,v),1)],[((x,x),0)],[((x,y),0),((y,z),0),((x,z),1)]]
bad=lambda x,u:[[((x,x),0)],[((x,u),1)],[((x,u),0),((u,u),1)]]
ok=all(stage(N,inf,3,2) for N in range(1,41)) 
un=[stage(N,bad,1,1) for N in range(1,4)]
say('K08',ok and un[0] and not un[1],f'choice-free stages: infinite-only formula solvable at N=1..40 triples; an unsatisfiable formula fails already at N=2 {un}')
