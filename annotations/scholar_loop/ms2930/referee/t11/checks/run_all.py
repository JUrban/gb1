"""Referee's own checks; no code of the first reader is used. Formulas: letters, ('>',a,b), ('-',a)."""
import itertools, numpy as np
cnt=[0,0]
def J(ok,s): cnt[0]+=1; cnt[1]+=bool(ok); print(f"J{cnt[0]:02d} {'PASS' if ok else 'FAIL'} {s}")
i=lambda a,b:('>',a,b); m=lambda a:('-',a); mm=lambda a:m(m(a))
AX={'I1':lambda A,B,C:i(A,i(B,A)),'I2':lambda A,B,C:i(i(A,i(A,B)),i(A,B)),
    'I4':lambda A,B,C:i(i(B,C),i(i(A,B),i(A,C))),'N':lambda A,B,C:i(i(m(A),m(B)),i(B,A))}
L=[]                                     # written lines: (formula, axiom, A, B, C) or (formula,'mp',major,minor)
def put(x): L.append(x); return len(L)-1
def ax(k,A,B,C=None): return put((AX[k](A,B,C),k,A,B,C))
def F(n): return L[n][0]
def mp(maj,mnr):
    assert F(maj)[0]=='>' and F(maj)[1]==F(mnr),(F(maj),F(mnr)); return put((F(maj)[2],'mp',maj,mnr))
def pre(Z,n): _,X,Y=F(n); return mp(ax('I4',Z,X,Y),n)            # X>Y gives (Z>X)>(Z>Y)
def ch(a,b): return mp(pre(F(a)[1],b),a)                          # X>Y, Y>Z gives X>Z
def s1(B,A): return ch(ax('I1',m(B),m(A)),ax('N',A,B))            # -B>(B>A)
def s2(A): return mp(ax('I2',mm(A),A),ch(s1(m(A),mm(A) and m(mm(A))),ax('N',A,mm(A))))
def s3(A): return mp(ax('N',mm(A),A),s2(m(A)))
def s4(n): _,X,Y=F(n); return mp(ax('N',m(X),m(Y)),ch(ch(s2(X),n),s3(Y)))   # X>Y gives -Y>-X
def s10(A,B):                                                     # A>((A>B)>B), steps 5-10 as written
    c=i(A,B); d=i(c,B); e=i(A,d)
    n5=pre(A,ax('I1',B,c)); assert F(n5)==i(c,e)
    n6=s4(n5); assert F(n6)==i(m(e),m(c))
    n7=s1(c,B); assert F(n7)==i(m(c),d)
    n8=ax('I1',d,A); assert F(n8)==i(d,e)
    n9=ch(ch(n6,n7),n8); assert F(n9)==i(m(e),e)
    t=ax('I1','A','B'); T=F(t)
    x=ch(ch(n9,s3(e)),s1(m(e),m(T))); y=mp(ax('I2',m(e),m(T)),x); assert F(y)==i(m(e),m(T))
    r=mp(mp(ax('N',e,T),y),t); assert F(r)==e; return r
def ok(goal):
    for n,l in enumerate(L):
        if l[1]=='mp':
            if not(l[2]<n and l[3]<n and L[l[2]][0]==i(L[l[3]][0],l[0])): return False
        elif l[1] not in AX or l[0]!=AX[l[1]](*l[2:]): return False
    return L[-1][0]==goal
def prove(f,goal,what):
    L.clear(); f(); J(ok(goal),f"{what}: {len(L)} explicit lines (repetitions kept), only I 1, I 2, I 4, N, detachment")
A,B,C='A','B','C'
R30=i(i(A,B),i(mm(A),mm(B))); E=i(A,i(i(A,B),B)); I3=i(i(A,i(B,C)),i(B,i(A,C)))
def s14():
    T=i(mm(A),A); X=i(mm(A),B)
    n11=mp(s10(T,X),s2(A)); assert F(n11)==i(i(T,X),X)
    n12=ch(ax('I4',mm(A),A,B),n11); assert F(n12)==i(i(A,B),X)
    return ch(n12,pre(mm(A),s3(B)))
def swap():    # my own way: x>(p>q) a theorem gives p>(x>q); not the combinator term of answer.md
    p=i(A,i(B,C)); q=i(A,C); D=i(B,C)
    M=ch(s10(B,C),ax('I4',A,D,C)); assert F(M)==i(B,i(p,q))
    U=ch(s10(p,q),ax('I4',B,i(p,q),q)); assert F(U)==i(p,i(F(M),i(B,q)))
    return ch(U,mp(s10(F(M),i(B,q)),M))
prove(lambda:s1(B,A),i(m(B),i(B,A)),"step 1, r17")
prove(lambda:s2(A),i(mm(A),A),"step 2, r25")
prove(lambda:s3(A),i(A,mm(A)),"step 3, r29")
prove(lambda:s10(A,B),E,"steps 5-10, A>((A>B)>B)")
prove(s14,R30,"steps 11-14, r30")
prove(lambda:ch(s14(),ax('N',m(A),m(B))),i(i(A,B),i(m(B),m(A))),"r33 = V 1")
prove(swap,I3,"I 3, by a derivation of my own")
L.clear(); s14(); keep=L[7]; L[7]=(i(A,B),)+keep[1:]; J(not ok(R30),"my checker rejects a spoiled line")
# all tables with 2 and 3 values, numerically
def ev(f,T,g,v,J0):
    if isinstance(f,str): return np.full(len(J0),v[f])
    if f[0]=='-': return g[J0,ev(f[1],T,g,v,J0)]
    return T[J0,ev(f[1],T,g,v,J0),ev(f[2],T,g,v,J0)]
def holds(f,T,g,des,n):
    J0=np.arange(len(T)); r=np.ones(len(T),bool)
    for v in itertools.product(range(n),repeat=3): r&=des[ev(f,T,g,dict(zip('ABC',v)),J0)]
    return r
X4=[AX[k](A,B,C) for k in ('I1','I2','I4','N')]
def sweep(n,axs):
    "all n-valued tables (up to renaming) sound for detachment in which axs hold: yields T,g,des"
    out=[]
    TT=np.array(list(itertools.product(range(n),repeat=n*n)),dtype=np.int8).reshape(-1,n,n)
    G=np.array(list(itertools.product(range(n),repeat=n)),dtype=np.int8)
    for k in range(1,n):
        des=np.arange(n)<k
        T=TT[[True]*len(TT)] if False else TT
        for a in range(k):
            for b in range(k,n): T=T[~des[T[:,a,b]]]
        T=np.repeat(T,len(G),0); g=np.tile(G,(len(TT) and len(T)//len(G),1))
        for f in axs:
            h=holds(f,T,g,des,n); T,g=T[h],g[h]
        out.append((T,g,des))
    return out
R25=i(mm(A),A); R29=i(A,mm(A)); tot=0; good=True
for n in (2,3):
    for T,g,des in sweep(n,X4):
        tot+=len(T)
        for f in (E,R30,I3,R25,R29): good&=bool(holds(f,T,g,des,n).all())
J(good and tot>0,f"all sound 2- and 3-valued tables of I 1, I 2, I 4, N ({tot}) also satisfy step 10, r30, I 3, r25, r29")
bad=0;tot=0
for n in (2,3):
    for T,g,des in sweep(n,X4[1:]+[R25,R29]):
        tot+=len(T); bad+=int((~holds(R30,T,g,des,n)).sum())
J(bad==0 and tot>0,f"without I 1 but with r25, r29: no 2- or 3-valued table refutes r30 ({tot} tables), as 'Left open' says")
tabs=[("N",[3,3,2,0],[[0,1,2,3],[0,1,3,3],[1,0,0,0],[1,1,2,0]],2,(0,1,2)),
      ("I 4",[1,0,3,3],[[0,2,1,2],[0,0,0,0],[0,0,0,0],[0,1,0,0]],1,(0,1,3)),
      ("I 2",[2,2,1,3],[[1,0,3,3],[0,1,2,3],[0,1,0,0],[1,1,3,1]],2,(0,2,3))]
for nm,g,T,k,have in tabs:
    T=np.array([T]); g=np.array([g]); des=np.arange(4)<k
    snd=not any(des[T[0,a,b]] for a in range(k) for b in range(k,4))
    h=lambda f:bool(holds(f,T,g,des,4)[0]); miss=({0,1,2,3}-set(have)).pop()
    J(snd and all(h(X4[j]) for j in have) and h(R25) and h(R29) and not h(R30) and not h(X4[miss]) and not h(I3),
      f"table for missing {nm}: the other three, r25, r29 hold, detachment sound; r30, I 3 and {nm} fail")
print(f"{cnt[1]} of {cnt[0]} pass")
