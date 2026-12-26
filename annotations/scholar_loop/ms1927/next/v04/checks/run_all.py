import sys,os,itertools
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,os.path.join(D,'..','tools')]
from logic import follows
import ink
n=[0]
def K(ok,t): n[0]+=1; print(f"K{n[0]:02d} {'PASS' if ok else 'FAIL'} {t}")
def rels(k):
    for b in range(1<<(k*k)): yield [[b>>(i*k+j)&1 for j in range(k)] for i in range(k)]
refl=lambda A,N:all(A[x][x] for x in N)
comp=lambda A,N:all(A[x][y] for x in N for y in N for z in N if A[x][z] and A[y][z])
sym=lambda A,N:all(A[y][x] for x in N for y in N if A[x][y])
tran=lambda A,N:all(A[x][z] for x in N for y in N for z in N if A[x][y] and A[y][z])
excl=lambda A,N:all(A[p]==A[q] for p in N for q in N for u in N if A[p][u] and A[q][u])
agree=lambda A,N:all(bool(A[x][y])==(A[x]==A[y]) for x in N for y in N)
share=lambda A,N:all(bool(A[x][y])==any(A[x][u] and A[y][u] for u in N) for x in N for y in N)
own=lambda A,N:all(any(A[x][u] for u in N) for x in N)
c={}; ok=dict.fromkeys('abcde',True); ex=dict.fromkeys('rcs',False); cnt=[0,0]
for k in (1,2,3,4):
    N=range(k)
    for A in rels(k):
        r,m=refl(A,N),comp(A,N); st=sym(A,N) and tran(A,N)
        if (r and m)!=(r and st): ok['a']=False
        if r and m and not(excl(A,N) and agree(A,N) and share(A,N) and own(A,N)): ok['b']=False
        if st and not(excl(A,N) and share(A,N)): ok['c']=False
        if (r and m)!=agree(A,N): ok['d']=False
        if k==3: cnt[0]+=r and m; cnt[1]+=st
        if r and not excl(A,N): ex['r']=True
        if m and not excl(A,N): ex['c']=True
        if st and not agree(A,N): ex['s']=True
K(ok['a'],'pair of p.29 = reflexive+symmetric+transitive, all relations on 1-4 things')
K(ok['b'],'pair of p.29 gives R066 whole: exclusion, agreement, a kind for every thing (1-4 things)')
K(ok['c'],'symmetry+transitivity alone gives exclusion and "share a kind" (1-4 things)')
K(ex['s'],'symmetry+transitivity alone does not give A(x,y) <-> same row (countermodel)')
K(ok['d'],'A(x,y) <-> same row holds exactly for the pair of p.29 (1-4 things)')
K(ex['r'] and ex['c'],'neither property of the pair alone gives exclusion (countermodels)')
K(cnt==[5,15],f'relations on 3 things: {cnt[0]} with the pair, {cnt[1]} symmetric and transitive')
# derivation from instances of (i) A(x,x), (ii) A(x,z)&A(y,z)->A(x,y)
i=lambda x:f'A{x}{x}'
ii=lambda x,y,z:f'(A{x}{z} & A{y}{z}) -> A{x}{y}'
def rows(p,q): return follows(['Apu','Aqu',i('z'),ii(q,p,'u'),ii('z',p,'z'),ii(q,'z',p)],f'A{p}z -> A{q}z')
K(rows('p','q') and rows('q','p'),'derivation: A(p,u), A(q,u) give A(p,z) <-> A(q,z), three instances of (ii), one of (i)')
K(follows([i('y'),'Axy <-> Ayy'],'Axy'),'derivation: equal rows give A(x,y), one instance of (i)')
K(follows([i('b'),ii('b','a','b')],'Aab -> Aba') and follows([i('c'),ii('c','b','c'),ii('a','c','b')],'(Aab & Abc) -> Aac'),'derivation: (i),(ii) give symmetry and transitivity')
K(not all(({z for z in range(9) if p<z}=={z for z in range(9) if q<z}) for p in range(9) for q in range(9) for u in range(9) if p<u and q<u),"the sheet's first example x<y violates exclusion, so the two properties are really needed")
# show-through, both ways
t,m=ink.patch(30,(865,72,1330,165),[(1280,1312)])
r={p:ink.best(t,m,p,scales=(.80,.82,.84),turns=(2,3,4,5)) for p in (26,27,28,29,31,32,33)}
o=max(v[0] for p,v in r.items() if p!=29)
K(r[29][0]>o+.08 and abs(r[29][1]-80)<30 and abs(r[29][2]-60)<30,f'show-through on p.30, mirrored = head of p.29: {r[29][0]} at {r[29][1:3]}, best other page {o}')
t,m=ink.patch(29,(35,165,148,330),[])
r={p:ink.best(t,m,p,scales=(1.17,1.22,1.27),turns=(0,2,4)) for p in (26,27,28,30,31,32,33)}
o=max(v[0] for p,v in r.items() if p!=30)
K(r[30][0]>o+.08 and abs(r[30][1]-1235)<30 and abs(r[30][2]-190)<30,f'show-through on p.29, mirrored = right end of r03/r05 of p.30: {r[30][0]} at {r[30][1:3]}, best other page {o}')
