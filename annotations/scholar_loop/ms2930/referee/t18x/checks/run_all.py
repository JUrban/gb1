"""Referee's checks for R249. J01-J09 use no code of the first reader; J10-J12 audit his checker."""
import sys, os, random, itertools as I
from fractions import Fraction as Q
n=[0]
def out(ok,t): n[0]+=1; print(f"J{n[0]:02d} {'PASS' if ok else 'FAIL'} {t}")
# numbers as sets, own construction
W=[frozenset()]
for _ in range(9): W.append(frozenset([W[-1]]))
def Z(x):                    # least set containing x and closed under elements
    s={x}
    while True:
        t=s|{e for y in s for e in y}
        if t==s: return s
        s=t
def F(a,A,k):                # all functions f on Z(k), f(0)=a, f((y)) = the z with A(y,f(y),z)
    fs=[{W[0]:a}]
    for i in range(k): fs=[{**f,W[i+1]:z} for f in fs for z in W if A(W[i],f[W[i]],z)]
    return fs
ok=True; plus={}
for a in range(5):
    for k in range(5):
        f=F(W[a],lambda x,y,z:z==frozenset([y]),k); ok&=len(f)==1; plus[W[a],W[k]]=f[0][W[k]]; ok&=f[0][W[k]]==W[a+k]
for b in range(4):
    for k in range(4):
        if b*k<=4+b and b*k<10:
            f=F(W[0],lambda x,y,z:plus.get((y,W[b]))==z,k)
            if b*max(k-1,0)<=4: ok&=len(f)==1 and f[0][W[k]]==W[b*k]
out(ok,"sum and product by the page's recursion on the sets 0,(0),((0)),...: one function each, the usual values")
le=lambda a,b:a in Z(b)
out(all(le(W[a],W[b])==(a<=b) for a in range(10) for b in range(10)) and all(Z(W[i+1])==Z(W[i])|{W[i+1]} for i in range(9)),"a<=b as membership in Z(b), and Z(Sb)=Z(b)+{Sb}, b<9")
# fractions, all members 1..R, own formulas
L=lambda x,y:y[1]*x[0]<y[0]*x[1]
E=lambda x,y:y[1]*x[0]==y[0]*x[1]
X=[(m,k) for m in range(1,8) for k in range(1,8)]
ok=all(L(x,y)+E(x,y)+L(y,x)==1 and L(x,y)==(Q(*x)<Q(*y)) and E(x,y)==(Q(*x)==Q(*y)) for x in X for y in X); out(ok,"F1, F2, F7: exactly one of <, ~, > ; agrees with the rationals (members 1..7)")
ok=True
for x,y,z in I.product(X,X,X):
    a,b,c,d=E(x,y),L(x,y),E(y,z),L(y,z)
    if a and c: ok&=E(x,z)
    if (a or b) and (c or d) and (b or d): ok&=L(x,z)
out(ok,"F3-F6 for all 117649 triples")
sm=lambda x,y:(y[1]*x[0]+y[0]*x[1],x[1]*y[1]); pr=lambda x,y:(x[0]*y[0],x[1]*y[1])
Y=[(m,k) for m in range(1,6) for k in range(1,6)]
ok=True
for x,z,y in I.product(Y,Y,Y):
    for op in (sm,pr):
        for R in (E,L):
            if R(x,z): ok&=R(op(x,y),op(z,y)) and R(op(y,x),op(y,z))
ok&=all(L(x,(x[0]+y[0],x[1]+y[1])) and L((x[0]+y[0],x[1]+y[1]),y) for x in X for y in X if L(x,y))
ok&=all(L((m,k),(m+m,k)) and L((m,k+k),(m,k)) and L((m,k),(m+1,1)) for m,k in X)
out(ok,"F8-F11, F13-F16, sum and product in either place")
N=[(m,k) for m in range(3) for k in range(3)]
bad=[t for t in I.product(N,N,N) if E(t[0],t[1]) and E(t[1],t[2]) and not E(t[0],t[2])]
out(bad and all(t[1]==(0,0) for t in bad),"F17: with 0 admitted transitivity fails, and only through (0,0)")
# cuts: all 2^9 sets made of cells cut out by 1, sqrt2, 2, 3; the value 1 split in (1,1) and (k,k), k>1 (so ~ is NOT built in)
# cells: 0:(0,1) 1:{(1,1)} 2:{(k,k)} 3:(1,r2) 4:(r2,2) 5:{2} 6:(2,3) 7:{3} 8:(3,oo)
rank=[0,1,1,2,3,4,5,6,7]; openc={0,3,4,6,8}
def cell(x):
    m,k=x; v=Q(m,k)
    if v<1: return 0
    if v==1: return 1 if m==1 else 2
    if v<2: return 3 if m*m<2*k*k else 4
    return 5 if v==2 else 6 if v<3 else 7 if v==3 else 8
C9=range(9)
def props(s):
    p3=all(c in s for d in s for c in C9 if rank[c]<rank[d])
    p4=all(d in openc or any(rank[c]>rank[d] for c in s) for d in s)
    return bool(s),len(s)<9,p3,p4
def landau(s): return all(rank[c]<rank[d] for c in s for d in C9 if d not in s)   # every member < every non-member
S9=[frozenset(c) for k in range(10) for c in I.combinations(C9,k)]
PR={s:props(s) for s in S9}; cuts=[s for s in S9 if all(PR[s])]
seen={PR[s] for s in S9}
BIG=[(m,k) for m in range(1,26) for k in range(1,26)]
occ={cell(x) for x in BIG}
ok=occ==set(C9)            # the cell table against actual fractions: rank order = order of fractions
sample=random.Random(1).sample(BIG,250)
ok&=all((rank[cell(x)]<rank[cell(y)])<=L(x,y) for x in sample for y in sample)
ok&=all((1 in s)==(2 in s) for s in cuts); out(ok and len(cuts)==4,f"C1: of {len(S9)} sets, ~ not built in, {len(cuts)} are cuts, each closed under ~")
ok=all(a<=b or b<=a for a in cuts for b in cuts)
for k in range(1,5):
    for fam in I.combinations(cuts,k):
        u=frozenset().union(*fam); ok&=u in cuts and all(u<=e for e in S9 if all(f<=e for f in fam))
one_missing=[tuple(j!=i for j in range(4)) for i in range(4)]
out(ok and all(v in seen for v in one_missing),"C2, C5, C6: comparable, unions are cuts and least; each property fails alone somewhere")
eqv=all((all(PR[s]))==(PR[s][0] and PR[s][1] and PR[s][3] and landau(s)) for s in S9)
weak=any(PR[s][2] and not landau(s) for s in S9)
ind=all(any((PR[s][0],PR[s][1],landau(s),PR[s][3])==v for s in S9) for v in one_missing)
out(eqv and weak and ind,"list with 'every member < every non-member' for (3): same cuts, also independent; without (4) it is stronger than (3)")
# ---- audit of the first reader's checker
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','proof','checks'))
import kernel as K, fractions_cuts as FC
R=random.Random(7)
def term(d):
    r=R.random()
    if d==0 or r<.35: return R.choice(['x','y','z',K.Z])
    if r<.55: return K.S(term(d-1))
    return (K.add if r<.8 else K.mul)(term(d-1),term(d-1))
def tm(t,e):
    if isinstance(t,str): return e[t]
    if t[0]=='0': return 0
    if t[0]=='S': return tm(t[1],e)+1
    a,b=tm(t[1],e),tm(t[2],e); return a+b if t[0]=='+' else a*b
def ev(A,e):
    h=A[0]
    if h=='F': return False
    if h in('->','&','|'):
        a,b=ev(A[1],e),ev(A[2],e); return (not a or b) if h=='->' else (a and b) if h=='&' else (a or b)
    a,b=tm(A[1],e),tm(A[2],e); return a==b if h=='=' else a<b if h=='<' else a<=b
G=[dict(zip('xyz',v)) for v in I.product(range(4),repeat=3)]
by={}; ok=True; T=K.norm(K.eq(K.Z,K.Z)); same=0
for _ in range(20000):
    A=(R.choice(['=','<','le']),term(2),term(2)); v=tuple(ev(A,e) for e in G); f=K.norm(A)
    if f==T: ok&=all(v)
    if f==K.F: ok&=not any(v)
    if f in by: ok&=by[f]==v; same+=1
    by.setdefault(f,v)
out(ok and K.STAGE==2 and same>5000,f"his normal form (stage 2) merges only equations/inequalities with the same truth values: 20000 random atoms, {same} merged")
def fm(d):
    if d==0: return (R.choice(['=','<']),term(1),term(1))
    return (R.choice(['->','&','|']),fm(d-1),fm(d-1))
acc=0; ok=True
for _ in range(12000):
    h,g=fm(1),fm(1)
    try: K.taut(g,K.hyp(h))
    except K.Bad: continue
    acc+=1; ok&=all(ev(g,e) for e in G if ev(h,e))
out(ok and acc>300,f"his truth-table rule accepted {acc} of 12000 random steps, none false")
# the statements he does not write out again: my own wording, as de Bruijn-free text, against his theorems
TH={k.split()[0]:t for k,t in FC.TH.items()}
def Lt(m,k,p,q): return K.lt(K.mul(q,m),K.mul(p,k))
def Eq(m,k,p,q): return K.eq(K.mul(q,m),K.mul(p,k))
def Nz(*v): return K.And(*[K.Not(K.eq(x,K.Z)) for x in v])
def Sm(m,k,p,q): return K.add(K.mul(q,m),K.mul(p,k)),K.mul(k,q)
def Pr(m,k,p,q): return K.mul(m,p),K.mul(k,q)
def cl(v,*a): return K.All(v,K.Imp(*a))
one=K.S(K.Z); six=Nz(*'mnpqrs')
w={'F8':cl('m n p q',Lt(*'mnpq'),K.And(Lt('m','n',K.add('m','p'),K.add('n','q')),Lt(K.add('m','p'),K.add('n','q'),'p','q'))),
 'F9':cl('m n',Nz('m','n'),K.And(Nz(K.add('m','m'),'n'),Lt('m','n',K.add('m','m'),'n'))),
 'F10':cl('m n',Nz('m','n'),K.And(Nz('m',K.add('n','n')),Lt('m',K.add('n','n'),'m','n'))),
 'F11':cl('m n',Nz('m','n'),Lt('m','n',K.S('m'),one)),
 'F12':K.All('m p',K.And(K.Iff(Lt('m',one,'p',one),K.lt('m','p')),K.Iff(Eq('m',one,'p',one),K.eq('m','p'))))}
for k,op,r in(('F13',Sm,Eq),('F14',Sm,Lt),('F15',Pr,Eq),('F16',Pr,Lt)): w[k]=cl('m n p q r s',six,r(*'mnrs'),r(*op(*'mnpq'),*op(*'rspq')))
below=lambda u,v:(lambda m,k:K.And(Nz(m,k),Lt(m,k,u,v)))
w['C4']=cl('u v r s',Nz(*'uvrs'),K.Iff(K.Or(Lt(*'uvrs'),Eq(*'uvrs')),cl('m n',below('u','v')('m','n'),below('r','s')('m','n'))))
miss=[k for k in w if TH[k].c!=w[k] or TH[k].H]
out(not miss,f"{len(w)} statements his run_all does not compare (F8-F16, C4) are what answer.md says; differing: {miss}")
