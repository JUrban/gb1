"""Referee's checks, own code (formulas in prefix form; implication C, and K, or O, equivalence E, not N)."""
import itertools as it, os
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H)
AX={"I1":"CaCba","I2":"CCaCabCab","I3":"CCaCbcCbCac","I4":"CCbcCCabCac","II1":"CKaba","II2":"CKabb","II3":"CCabCCacCaKbc",
"III1":"CaOab","III2":"CbOab","III3":"CCbaCCcaCObca","IV1":"CEabCab","IV2":"CEabCba","IV3":"CCabCCbaEab",
"V1":"CCabCNbNa","V2":"CCaNaNa","V2b":"CaNNa","V3":"CNNaa"}
GR={k:["I","II","III","IV","V"].index(k.rstrip("b0123456789")) for k in AX}
def parse(s):
    def g(i):
        c=s[i]
        if c.islower(): return c,i+1
        x,i=g(i+1)
        if c=="N": return (c,x),i
        y,i=g(i); return (c,x,y),i
    t,i=g(0); assert i==len(s); return t
PX={k:parse(v) for k,v in AX.items()}
def pol(s,T):  # evaluate Polish string from the right
    def e(v):
        st=[]
        for c in reversed(s):
            if c.islower(): st.append(v[c])
            elif c=="N": st.append(T["N"][st.pop()])
            else: x=st.pop(); y=st.pop(); st.append(T[c][x][y])
        return st[0]
    return e
def bad(k,n,D,T):
    L=sorted({c for c in AX[k] if c.islower()}); e=pol(AX[k],T)
    return [vs for vs in it.product(range(n),repeat=len(L)) if e(dict(zip(L,vs))) not in D]
def mp(n,D,T): return all(y in D for x in D for y in range(n) if T["C"][x][y] in D)
cnt=[0]
def J(ok,s): cnt[0]+=1; print("J%02d %s %s"%(cnt[0],"PASS" if ok else "FAIL",s))
F1=[k for k in AX if k!="V2b"]; F2=[k for k in AX if k!="V2"]
# 1 tables typed from the text of answer.md, with ~ taken from tables.txt only where the text sends us there
std=dict(C=[[0,1],[0,0]],K=[[0,1],[1,1]],O=[[0,0],[0,1]],E=[[0,1],[1,0]],N=[1,0])
one=dict(II1=("K",[[0,1],[0,1]]),II2=("K",[[0,0],[1,1]]),II3=("K",[[1,1],[1,1]]),III1=("O",[[0,1],[0,1]]),III2=("O",[[0,0],[1,1]]),
 III3=("O",[[0,0],[0,0]]),IV1=("E",[[0,0],[1,0]]),IV2=("E",[[0,1],[0,0]]),IV3=("E",[[1,1],[1,1]]),V2=("N",[1,1]),V3=("N",[0,0]))
file={}
for l in open(R+"/proof/checks/tables.txt"):
    c=[x.strip() for x in l.split(" | ")]
    if l[0]=="#" or len(c)<8: continue
    q=lambda s:[[int(z) for z in r] for r in s.split("/")]
    t={o:q(s) for o,s in zip("CKOEN",c[3:8]) if s!="-"}
    if "N" in t: t["N"]=t["N"][0]
    file[c[0]]=(int(c[1]),{int(z) for z in c[2]},t)
def mm(n): return dict(K=[[max(x,y) for y in range(n)] for x in range(n)],O=[[min(x,y) for y in range(n)] for x in range(n)])
rows=lambda s:[[int(z) for z in r] for r in s.split("/")]
MV=dict(I1=("011/000/011","100",{0}),I2=("012/001/000","210",{0}),I3=("011/002/000","100",{0}),I4=("0113/0000/0003/0000","1000",{0}),V1=("002/002/000","021",{0,1}))
TB={k:(2,{0},{**std,o:t}) for k,(o,t) in one.items()}
for k,(c,n,D) in MV.items():
    m=len(n); t=dict(mm(m),C=rows(c),N=[int(z) for z in n],E=file[k][2]["E"])
    if k=="I1": t["K"],t["O"]=file[k][2]["K"],file[k][2]["O"]
    TB[k]=(m,D,t)
V1b=(2,{0},{**std,"N":[0,1]})
def indep(X,F,tab,allothers=False):
    n,D,T=tab; return mp(n,D,T) and bool(bad(X,n,D,T)) and all(not bad(k,n,D,T) for k in F if k!=X and (allothers or GR[k]<=GR[X]))
t1=dict(TB); t2={k:v for k,v in TB.items() if k!="V2"}; t2["V2b"]=TB["V2"]
J(all(indep(X,F1,t1[X]) for X in F1),"demand r18-r19, first V2: 16 tables typed from answer.md")
J(all(indep(X,F2,t2[X]) for X in F2),"demand r18-r19, second V2: 16 tables typed from answer.md")
t2["V1"]=V1b
a=[X for X in F1 if not indep(X,F1,t1[X],1)]; b=[X for X in F2 if not indep(X,F2,t2[X],1)]
J((a,b)==(["I2","I3"],["I1","I3"]),"independence of ALL others: 14 tables each; left over %s / %s"%(a,b))
J(all(v in bad(k,TB[k][0],TB[k][1],TB[k][2]) for k,v in dict(I1=(2,0),I2=(1,2),I3=(1,0,2),I4=(2,1,3),V1=(1,0)).items()),"the five 'fails at' places")
J(all(TB[k][2]==file[k][2] for k in TB),"tables in the text and in tables.txt agree")
n,D,T=file["I13"]; J(mp(n,D,T) and all(bool(bad(k,n,D,T))==(k in("I1","I3")) for k in F2),"I1 and I3 fail together, all else with second V2 holds")
n,D,T=file["I1x"]; J(mp(n,D,T) and bad("I1",n,D,T) and not any(bad(k,n,D,T) for k in AX if k!="I1" and GR[k] not in (1,2)),"I1 fails, I2-4, IV, V in both forms hold (no II, III)")
# 2 all matrices with 2 and 3 values: full enumeration, no pruning by cells
def allC(n):
    for d in range(1,n):
        D=set(range(d))
        for f in it.product(range(n),repeat=n*n):
            T={"C":[f[i*n:i*n+n] for i in range(n)]}
            if mp(n,D,T): yield D,T
def quick(k,n,D,T):
    C=T["C"]; g=range(n)
    if k=="I1": return all(C[a][C[b][a]] in D for a in g for b in g)
    if k=="I2": return all(C[C[a][C[a][b]]][C[a][b]] in D for a in g for b in g)
    if k=="I3": return all(C[C[a][C[b][c]]][C[b][C[a][c]]] in D for a in g for b in g for c in g)
    return all(C[C[b][c]][C[C[a][b]][C[a][c]]] in D for a in g for b in g for c in g)
I=["I1","I2","I3","I4"]; got={2:set(),3:set()}; keep=[]; keep2=[]
for n in (2,3):
    for D,T in allC(n):
        f=[k for k in I if not quick(k,n,D,T)]
        if len(f)==1: got[n].add(f[0])
        if "I4" in f: continue
        for N in it.product(range(n),repeat=n):
            U={"C":T["C"],"N":N}
            if bad("V3",n,D,U): continue
            keep.append((n,D,U,f))
J(got=={2:set(),3:{"I1","I2","I3"}},"all 2- and 3-valued tables: group I independent members %s"%{k:sorted(v) for k,v in got.items()})
w=[1 for n,D,U,f in keep if n==2 and not f and not bad("V2",n,D,U) and bad("V1",n,D,U)]
w2=[1 for n,D,U,f in keep if n==2 and not f and not bad("V2b",n,D,U) and bad("V1",n,D,U)]
J(not w and w2,"V1: two values never do with first V2, they do with the second")
c=[f for n,D,U,f in keep if "I1" not in f and not any(bad(k,n,D,U) for k in("V1","V2"))]
J(c and not any(c),"attempt to break: I1,I4,V1-3 (first V2) valid -> I2,I3 valid, in all %d models with <=3 values"%len(c))
c=[f for n,D,U,f in keep if "I1" not in f and "I2" not in f and not any(bad(k,n,D,U) for k in("V1","V2b"))]
J(c and not any(c),"attempt to break: I1,I2,I4,V1,V2b,V3 valid -> I3 valid, in all %d models"%len(c))
m=0; ok=True
for n,D,U,f in keep:
    if f!=["I1"] and f!=["I1","I2"] or bad("V2b",n,D,U): continue
    m+=1; C=U["C"]; g=range(n)
    o=all(any(C[x][z] in D and all(C[C[x][a]][C[C[y][a]][C[z][a]]] in D for a in g) for z in g) for x in g for y in g)
    k=not bad("V1",n,D,U) and all(any(C[z][x] in D and all(C[C[a][x]][C[C[a][y]][C[a][z]]] in D for a in g) for z in g) for x in g for y in g)
    ok&=not o and not k
J(ok and m,"attempt to break: no v (III1,III3) and no & (II1,II3,V1) fits any of the %d models of I3,I4,V2b,V3 refuting I1"%m)
# 3 derivations: rule-only checker for a derivation of mine, every line written with its substitution
def inst(p,m): return m.get(p,p) if isinstance(p,str) else (p[0],)+tuple(inst(x,m) for x in p[1:])
class Pf:
    def __init__(s,allowed): s.al=allowed; s.n=0; s.used=set()
    def ax(s,k,**m): assert k in s.al; s.used.add(k); s.n+=1; return inst(PX[k],m)
    def mp(s,i,a): assert i[0]=="C" and i[1]==a,(i,a); s.n+=1; return i[2]
    def syl(s,p,q):  # p: X->Y, q: Y->Z
        i=s.ax("I4",a=p[1],b=p[2],c=q[2]); return s.mp(s.mp(i,q),p)
    def exch(s,p): return s.mp(s.ax("I3",a=p[1],b=p[2][1],c=p[2][2]),p)
    def id(s,x): return s.syl(s.ax("V2b",a=x),s.ax("V3",a=x))
def viaor():
    p=Pf(["I3","I4","III1","III3","V2b","V3"]); A,Q="a","b"; C=("C",Q,A)
    s2=p.exch(p.id(C)); s3=p.mp(p.ax("III3",b=A,a=A,c=C),p.id(A))
    s4=p.mp(p.exch(p.ax("I4",a=A,b=("O",A,C),c=A)),p.ax("III1",a=A,b=C))
    return p,p.exch(p.syl(s2,p.syl(s3,s4)))
def viaand():
    p=Pf(["I3","I4","II1","II3","V1","V2b","V3"]); A,Q="a","b"; nA=("N",A); B=("C",Q,nA); C=("N",B)
    s=p.exch(p.id(B)); s=p.syl(s,p.ax("V1",a=B,b=nA))           # Q->(~~A->C)
    e=p.mp(p.exch(p.ax("I4",a=A,b=("N",nA),c=C)),p.ax("V2b",a=A)); s=p.syl(s,e)  # Q->(A->C)
    x=p.mp(p.ax("II3",a=A,b=A,c=C),p.id(A)); y=p.mp(p.ax("I4",a=A,b=("K",A,C),c=A),p.ax("II1",a=A,b=C))
    return p,p.exch(p.syl(s,p.syl(x,y)))
for f,nm in((viaor,"III"),(viaand,"II")):
    p,g=f(); J(g==PX["I1"],"I1 derived by me from %s (through group %s)"%(" ".join(sorted(p.used)),nm))
# 4 the long terms of run_all.py taken as data, checked by an own condensed detachment (fresh letters, idempotent substitutions)
fr=[0]
def ren(t,m):
    if isinstance(t,str):
        if t not in m: fr[0]+=1; m[t]="x%d"%fr[0]
        return m[t]
    return (t[0],)+tuple(ren(x,m) for x in t[1:])
def fv(t): return {t} if isinstance(t,str) else set().union(*map(fv,t[1:]))
def mgu(eqs):
    s={}
    while eqs:
        a,b=eqs.pop()
        a,b=inst(a,s),inst(b,s)
        if a==b: continue
        if not isinstance(a,str): a,b=b,a
        if isinstance(a,str):
            assert a not in fv(b); s={k:inst(v,{a:b}) for k,v in s.items()}; s[a]=b
        else: assert a[0]==b[0]; eqs+=list(zip(a[1:],b[1:]))
    return s
def D_(p,q):
    p,q=ren(p,{}),ren(q,{})
    if isinstance(p,str): raise ValueError
    s=mgu([(p[1],q)]); return inst(p[2],s)
def ev(src,L,al):
    k=src.replace("("," ( ").replace(")"," ) ").split()
    def g():
        f=None
        while k and k[0]!=")":
            x=k.pop(0)
            if x=="(": y=g(); k.pop(0)
            elif x in L: y=L[x]
            else: assert x in al,x; y=PX[x]
            f=y if f is None else D_(f,y)
        return f
    return g()
def one_way(p,f,m):
    if isinstance(p,str): return m.setdefault(p,f)==f
    return not isinstance(f,str) and p[0]==f[0] and all(one_way(x,y,m) for x,y in zip(p[1:],f[1:]))
D3=[("r","I4 cm (I4 (I4 (e d)) (I4 V1 I4))"),("m2","I4 (I4 cm) (I4 I4 e)"),("m3","I4 cm (I4 (I4 (e V1)) (I4 V1 I4))"),("mpp","I4 m3 m2"),("h","I4 I4 mpp"),("ex","I4 (mpp h) h")]
E1=[("d","I4 V2 (I4 V1 I1)"),("cm","I4 V3 (I4 V2 V1)"),("e","I4 (I4 V3) (I4 V1 I1)")]+D3
E2=[("d","V2b"),("cm","I4 (I4 V3 (((I4 I2) (I4 V1)) (((I4 (I4 V3)) ((I4 V1) V1)) ((I4 (I4 V3)) ((I4 I2) (I4 ((I4 V1) I1))))))) V2b"),("e","I4 (I4 V3) (I4 V1 I1)")]+D3
I2=[("t3","I4 (I4 V2) (I4 ex (I4 V1))"),("t4","I4 V1 t3"),("t7","ex I4 d"),("t6","I4 V3"),("g","I4 t7 (I4 t6 t4)")]
for defs,goal,al in((E2,"I3",["I1","I2","I4","V1","V2b","V3"]),(E1,"I3",["I1","I4","V1","V2","V3"]),(E1+I2,"I2",["I1","I4","V1","V2","V3"])):
    L={}
    for k,v in defs: L[k]=ev(v,L,al)
    J(one_way(L[defs[-1][0]],PX[goal],{}),"%s from %s (certificate rechecked)"%(goal," ".join(al)))
# 5 c06's tables, the check K16 that cannot run in this copy
ok=True; r=0
for l in open(R+"/units/c06/checks/tables.txt"):
    X,n,D,om,t=l.rstrip("\n").split("\t"); n=int(n); D={int(x) for x in D}; om=om.split(","); r+=1
    U={o:[[None]*n for _ in range(n)] for o in "CKOE"}; U["N"]=[None]*n
    for e in t.split():
        k,v=e.split(":"); k=k.split(","); o=dict(imp="C",iff="E",**{"and":"K","or":"O","not":"N"})[k[0]]
        if o=="N": U[o][int(k[1])]=int(v)
        else: U[o][int(k[1])][int(k[2])]=int(v)
    ok&=mp(n,D,U) and bool(bad(X,n,D,U)) and not any(bad(k,n,D,U) for k in AX if k!=X and k not in om)
J(ok and r==34,"units/c06/checks/tables.txt is there; its %d tables do what they say"%r)
