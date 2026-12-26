import os,sys,itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ink
n=0;bad=0
def K(ok,t):
    global n,bad; n+=1; bad+=not ok; print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {t}")
I=lambda a,b:(not a) or b
def least(N,S,o):
    Z={o}
    while True:
        T=Z|{y for x,y in S if x in Z}
        if T==Z:return Z
        Z=T
def holds(kind,right,N,S,o,A):
    """kind: where the bracket opened before A(x) is closed (None: no bracket). right: P->(Q->R), else (P->Q)->R.
    x,y outside the bracket are free: the formula must hold for all their values, and for all a."""
    Z=least(N,S,o); D=range(N); a0=o in A
    R=[I(a in Z,a in A) for a in D]
    allx=lambda f:all(f(x,y) for x in D for y in D)
    ax=lambda x,y:x in A; z=lambda x,y:x in Z; s=lambda x,y:(x,y) in S
    parts={None:([ax],[z,s]),'A(x)':([ax],[z,s]),'Z(x)':([ax,z],[s]),'y=(x)':([ax,z,s],[])}
    if kind=='A(y)':
        P=a0 and allx(lambda x,y:I(ax(x,y) and z(x,y) and s(x,y),y in A)); return all(I(P,r) for r in R)
    ins,out=parts[kind]; q=allx(lambda x,y:all(f(x,y) for f in ins))
    for x in D:
        for y in D:
            P=a0 and q and all(f(x,y) for f in out); Q=y in A
            for r in R:
                if not (I(P,I(Q,r)) if right else I(I(P,Q),r)): return False
    return True
def models(m):
    for N in range(1,m+1):
        pr=list(itertools.product(range(N),repeat=2))
        for b in range(1<<len(pr)):
            S={p for i,p in enumerate(pr) if b>>i&1}
            for A in range(1<<N): yield N,S,0,{i for i in range(N) if A>>i&1}
M=list(models(3))
K(all(holds('A(y)',False,*m) for m in M),f"pair of brackets round A(x) ... A(y): induction holds in all {len(M)} structures up to 3 elements")
chain=(4,{(0,1),(1,2),(2,3)},0,{0})
K(not holds(None,False,*chain),"no bracket, last arrow main: false on 0,(0),((0)),... with A(u) := u = 0")
K(all(holds(None,True,*m) for m in M),"no bracket, arrows grouped to the right: true, but")
def triv(kind):
    # true also when Z is replaced by the whole domain in the conclusion, i.e. it says nothing about numbers
    for N,S,o,A in M:
        Z=least(N,S,o); D=range(N)
        q=all((x in A) and (kind in(None,'A(x)') or x in Z) and (kind!='y=(x)' or (x,y) in S) for x in D for y in D)
        if q and len(A)<N: return False
    return True
K(triv(None),"... trivial: its premise already contains A for every x, so Z(a) is idle")
for k in ('A(x)','Z(x)','y=(x)'):
    K(not holds(k,False,*chain) and all(holds(k,True,*m) for m in M) and triv(k),f"bracket closed already after {k}: false with the last arrow main, trivial the other way")
T=ink.table(); g=lambda s:next(v for k,v in T.items() if k.startswith(s))
st=g('104 r18 stroke before A');im=g('102 r09');br=[v for k,v in T.items() if 'bracket' in k]
K(abs(st[0]-im[0])<=6,f"slant of the stroke {st[0]} deg, of the insertion mark 102 r09 {im[0]} deg")
K(min(v[0] for v in br)-max(st[0],im[0])>=10,f"slant of five opening brackets before a member: {sorted(v[0] for v in br)} deg, all steeper by 10 or more")
print(f"{n-bad} of {n} pass"); sys.exit(bad>0)
