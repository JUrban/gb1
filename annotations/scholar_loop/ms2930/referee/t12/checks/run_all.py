"""Referee's own checks; no code of the first reader and no tools/ used. Formulas: letters or tuples (op, ...)."""
from itertools import product, count
import sys
I=lambda a,b:('>',a,b); N=lambda a:('~',a); C=lambda a,b:('&',a,b); O=lambda a,b:('v',a,b); E=lambda a,b:('=',a,b)
A,B,D='ABC'
AX=dict(I1=I(A,I(B,A)),I2=I(I(A,I(A,B)),I(A,B)),I3=I(I(A,I(B,D)),I(B,I(A,D))),I4=I(I(B,D),I(I(A,B),I(A,D))),
 II1=I(C(A,B),A),II2=I(C(A,B),B),II3=I(I(A,B),I(I(A,D),I(A,C(B,D)))),
 III1=I(A,O(A,B)),III2=I(B,O(A,B)),III3=I(I(B,A),I(I(D,A),I(O(B,D),A))),
 IV1=I(E(A,B),I(A,B)),IV2=I(E(A,B),I(B,A)),IV3=I(I(A,B),I(I(B,A),E(A,B))),
 V1=I(I(A,B),I(N(B),N(A))),V2=I(I(A,N(A)),N(A)),V3=I(N(N(A)),A),W2=I(A,N(N(A))),
 P=I(A,I(B,C(A,B))),Pv=I(A,I(B,O(A,B))),Id=I(A,A))
n=bad=0
def J(ok,m):
    global n,bad; n+=1; bad+=not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {m}")
def ev(f,v,T): return v[f] if isinstance(f,str) else T[f[0]][tuple(ev(x,v,T) for x in f[1:])]
def fails(f,T,vals,des): return [v for v in product(vals,repeat=3) if ev(f,dict(zip('ABC',v)),T) not in des]
# --- half 1: table typed from the prose of answer.md section 1
S=(0,1,2); T={'>':{},'&':{},'v':{},'=':{},'~':{(0,):2,(1,):2,(2,):0}}
for a,b in product(S,S):
    T['>'][a,b]=0 if a in(1,2) and b in(0,1) else 2
    T['&'][a,b]=2 if (a,b)==(2,2) else 0
    T['v'][a,b]=0 if (a,b)==(0,0) else 2
    T['='][a,b]=2 if (a,b) in((0,0),(2,2)) else 0
old='I2 I3 I4 II1 II2 II3 III1 III2 III3 IV1 IV2 IV3 V1 V2 V3'.split()
J(all(not fails(AX[k],T,S,{2}) for k in old) and all(T['>'][2,b]!=2 for b in(0,1)),'prose table: all 15 other formulas always 2, detachment sound')
J({v[:2] for v in fails(AX['I1'],T,S,{2})}=={(1,1),(1,2)},'prose table: I 1 fails, at A=1 with B=1 or 2 only')
J(all(fails(AX[k],T,S,{2}) for k in('P','Id','W2')) and not fails(AX['Pv'],T,S,{2}),'prose table: P&, A->A, A->~~A fail; the or-form holds')
# --- own condensed detachment and own independent line checker
def cd(steps):
    """steps: (name) axiom or (i,j): major i, minor j.  Most general result of each line."""
    c=count(); out=[]
    def inst(f,m): return m.setdefault(f,next(c)) if isinstance(f,(str,int)) else (f[0],)+tuple(inst(x,m) for x in f[1:])
    for st in steps:
        if isinstance(st,str): out.append(inst(AX[st],{})); continue
        F,G=inst(out[st[0]],{}),inst(out[st[1]],{}); s={}
        def w(x):
            while isinstance(x,int) and x in s: x=s[x]
            return x
        def full(x): x=w(x); return x if isinstance(x,int) else (x[0],)+tuple(map(full,x[1:]))
        def occ(i,x): x=w(x); return x==i if isinstance(x,int) else any(occ(i,y) for y in x[1:])
        assert F[0]=='>'
        st2=[(F[1],G)]
        while st2:
            x,y=map(w,st2.pop())
            if x==y: continue
            if isinstance(y,int): x,y=y,x
            if isinstance(x,int): assert not occ(x,y); s[x]=y
            else: assert x[0]==y[0]; st2+=zip(x[1:],y[1:])
        out.append(full(F[2]))
    return out
def inst_of(g,f,m):
    if isinstance(f,(str,int)): return m.setdefault(f,g)==g
    return not isinstance(g,(str,int)) and g[0]==f[0] and all(inst_of(x,y,m) for x,y in zip(g[1:],f[1:]))
class Pf:
    def __init__(s): s.l=[]
    def a(s,k): s.l.append(k); return len(s.l)-1
    def mp(s,f,*xs):
        f=s.a(f) if isinstance(f,str) else f
        for x in xs:
            x=s.a(x) if isinstance(x,str) else x
            s.l.append((f,x)); f=len(s.l)-1
        return f
    def ch(s,f,g): return s.mp('I4',g,f)      # X->Y (f), Y->Z (g): X->Z
    def proves(s,goal,allowed): return {x for x in s.l if isinstance(x,str)}<=set(allowed.split()) and inst_of(goal,cd(s.l)[-1],{})
# every line written out by hand as actual formulas, checked by matching only
L=[I(C(A,B),A),I(I(C(A,B),A),I(I(B,C(A,B)),I(B,A))),I(I(B,C(A,B)),I(B,A)),
 I(I(I(B,C(A,B)),I(B,A)),I(I(A,I(B,C(A,B))),I(A,I(B,A)))),I(I(A,I(B,C(A,B))),I(A,I(B,A))),I(A,I(B,C(A,B))),I(A,I(B,A))]
why=['II1','I4',(1,0),'I4',(3,2),'P',(4,5)]
J(all(inst_of(f,AX[w],{}) if isinstance(w,str) else L[w[0]]==I(L[w[1]],f) for f,w in zip(L,why)) and L[-1]==AX['I1'],'half 2 written as 7 literal lines with A, B: each an instance of II 1, I 4, P& or a detachment')
p=Pf()
# II 3 = f -> B W (C (B B (B P f)))
bp=p.mp('I4','P'); bbx=p.mp('I4','I4'); g=p.ch(bp,bbx); h=p.ch(g,p.a('I3')); k=p.ch(h,p.mp('I4','I2'))
J(p.proves(AX['II3'],'I2 I3 I4 P'),'II 3 from I 2, I 3, I 4 and P& alone (no I 1, no II 1)')
# --- section 3, rebuilt step by step from the outline
def lem(p,idk):
    def Id(): return p.a('Id') if idk=='Id' else p.ch(p.a('W2'),p.a('V3'))
    def dn(xy):  # from X->Y : (Y->Y)->(X->X): (Y->Y)->(X->Y) , (X->Y)->(X->X&Y) , (X->X&Y)->(X->X)
        return p.ch(p.ch(p.mp('I3','I4',xy),p.mp('II3',Id())),p.mp('I4','II1'))
    def upp(xy): # from X->Y : (X->X)->(Y->Y): (X->X)->(X->Y), (X->Y)->(XvY->Y), then before it Y->XvY
        return p.ch(p.ch(p.mp('I4',xy),p.mp('I3','III3',Id())),p.mp('I3','I4','III2'))
    t=p.ch(upp(p.a('III1')),dn(p.a('III2')))         # (A->A)->(C->C)
    m1=len(p.l)-1
    c1=p.mp('I3',Id())                                # C->((C->C)->C)
    c2=p.ch(c1,p.mp('I3','I4',t))                     # C->(T->C)
    k1=p.ch(p.a('II3'),p.mp('I4',p.mp('I4','II1')))   # (T->B)->((T->C)->(T->B))
    ex=p.mp('I3',p.ch(k1,p.mp('I3','I4',c2)))         # C->((T->B)->(T->B))
    r=p.ch(c2,p.mp('I3',ex))                          # B->(C->(T->B))
    return m1,p.ch(r,p.mp('I4',p.mp('I3',Id(),Id())))
p=Pf(); m1,_=lem(p,'Id'); q=cd(p.l)
J(inst_of(I(I(A,A),I(B,B)),q[m1],{}),'lemma of section 3: (A->A)->(C->C) from II, III, I 3, I 4, A->A')
J(p.proves(AX['I1'],'I3 I4 II1 II3 III1 III2 III3 Id'),f'I 1 from the old formulas and A->A, rebuilt from the outline ({len(p.l)} lines)')
p=Pf(); lem(p,'W')
J(p.proves(AX['I1'],'I3 I4 II1 II3 III1 III2 III3 W2 V3'),f'I 1 from the old formulas with A->~~A for V 2 ({len(p.l)} lines)')
# --- complete search of tables: all -> tables on 2 and 3 values, every set of distinguished values
def imps(vals):
    pr=list(product(vals,vals)); 
    for r in product(vals,repeat=len(pr)): yield dict(zip(pr,r))
def ops(t,V,des,lo,hi):  # choices of c for each pair by the pairwise formulas
    return {(a,b):[c for c in V if lo(a,b,c) and hi(a,b,c)] for a,b in product(V,V)}
two=0; tot=n1=n2=nid=nold=nw=ni=0
for V in((0,1),(0,1,2)):
  for des in ([{0},{1},{0,1}] if len(V)==2 else [{2},{1,2}]):
    for t in imps(V):
        if any(t[a,b] in des and b not in des for a in des for b in V): continue
        ok=lambda f:all(f(a,b,c) in des for a in V for b in V for c in V)
        if not ok(lambda a,b,c:t[t[b,c],t[t[a,b],t[a,c]]]): continue
        tot+=1
        if ok(lambda a,b,c:t[a,t[b,a]]): continue
        n1+=1     # I 4 holds, I 1 fails
        o=ops(t,V,des,lambda a,b,c:t[c,a] in des,lambda a,b,c:t[a,t[b,c]] in des)
        if all(o.values()): n2+=1
        if not(ok(lambda a,b,c:t[t[a,t[a,b]],t[a,b]]) and ok(lambda a,b,c:t[t[a,t[b,c]],t[b,t[a,c]]])): continue
        if len(V)==2: two+=1
        nold+=1
        ident=all(t[a,a] in des for a in V)
        ng=any(all(t[a,g[g[a]]] in des and t[g[g[a]],a] in des for a in V) for g in product(V,repeat=len(V)))
        if ng and not ident: nw+=1
        if ident:
            ni+=1
            # and: II 1, II 2 pairwise, II 3 by trial; or: III 1, III 2 pairwise, III 3 by trial
            def fit(lo,law):
                q=ops(t,V,des,lo,lambda *_:True); ks=list(q)
                return all(any(all(law(a,b,c,d) in des for a in V) for d in q[b,c]) for b,c in ks)
            if fit(lambda a,b,c:t[c,a] in des,lambda a,b,c,d:t[t[a,b],t[t[a,c],t[a,d]]]) and \
               fit(lambda a,b,c:t[a,c] in des and t[b,c] in des,lambda a,b,c,d:t[t[b,a],t[t[c,a],t[d,a]]]): nid+=1
J(n1>0 and n2==0,f'complete: of {tot} tables (2, 3 values) with I 4 and detachment {n1} refute I 1; none of these has an & with II 1 and P&')
J(nold>0 and two==0,f'complete: {nold} tables with I 2-4 refute I 1, all three-valued, none two-valued')
J(nw==0 and nid==0,f'complete: of these, {ni} satisfy A->A; none of them admits & and v with II 1, II 3, III; none with A->~~A, ~~A->A lacks A->A')
print(f'{n-bad} of {n} pass'); sys.exit(bad>0)
