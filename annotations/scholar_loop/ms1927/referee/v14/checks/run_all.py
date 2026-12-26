"""Referee's own checks. Own code: formulas with letters, substitution that renames when a letter would be caught,
comparison by a canonical lettering counted from outside. Nothing of proof/ is imported."""
import itertools, time
Q=('all','ex','eps'); Z=('0',)
def V(x): return ('v',x)
def S(t): return ('s',t)
def F(t): return ('F',t)
A=('A',); B=('B',); H=('h',)
def imp(p,q): return ('>',p,q)
def eq(p,q): return ('=',p,q)
def fv(X,o=None):
    "free letters; formula variables count, as capitals"
    k=X[0]
    if k=='v': return {X[1]}
    if k in Q: return fv(X[2])-{X[1]}
    r=set() if k not in 'FAB' else {k}
    for y in X[1:]: r|=fv(y)
    return r
n=[0]
def fresh(): n[0]+=1; return f'_{n[0]}'
def can(X,e=None,d=0):
    e=e or {}; k=X[0]
    if k=='v': return ('v',e.get(X[1],X[1]))
    if k in Q: return (k,f'#{d}',can(X[2],{**e,X[1]:f'#{d}'},d+1))
    return (k,)+tuple(can(y,e,d) for y in X[1:])
def same(X,Y): return can(X)==can(Y)
def plug(p,t):
    k=p[0]
    if k=='h': return t
    if k=='v': return p
    if k in Q:
        x,b=p[1],p[2]
        if x in fv(t): y=fresh(); b=sb(b,{x:V(y)}); x=y
        return (k,x,plug(b,t))
    return (k,)+tuple(plug(y,t) for y in p[1:])
def sb(X,s,z=False):
    "simultaneous substitution; z: letters not named get 0, A B get 0=0, F gets 0=0"
    k=X[0]
    if k=='v': return s.get(X[1],Z if z and X[1][0]!='_' else X)
    if k in Q:
        y=fresh(); return (k,y,sb(X[2],{**s,X[1]:V(y)},z))
    if k=='F':
        t=sb(X[1],s,z)
        return plug(s['F'],t) if 'F' in s else eq(Z,Z) if z else F(t)
    if k in 'AB': return s.get(k,eq(Z,Z) if z else X)
    return (k,)+tuple(sb(y,s,z) for y in X[1:])
def lit(X,s,bd=()):
    "letter by letter, no renaming; None if something is caught"
    k=X[0]
    if k=='v':
        if X[1] in bd: return X
        t=s.get(X[1],X); return None if t!=X and fv(t)&set(bd) else t
    if k=='F' and 'F' in s:
        t=lit(X[1],s,bd); 
        return None if t is None or fv(s['F'])&set(bd) else litplug(s['F'],t)
    if k in ('A','B'):
        t=s.get(k,X); return None if fv(t)&set(bd) else t
    if k in Q:
        b=lit(X[2],s,bd+(X[1],)); return None if b is None else (k,X[1],b)
    r=[lit(y,s,bd) for y in X[1:]]
    return None if None in r else (k,)+tuple(r)
def litplug(p,t,bd=()):
    k=p[0]
    if k=='h': return None if fv(t)&set(bd) else t
    if k=='v': return p
    if k in Q:
        b=litplug(p[2],t,bd+(p[1],)); return None if b is None else (k,p[1],b)
    r=[litplug(y,t,bd) for y in p[1:]]
    return None if None in r else (k,)+tuple(r)
def own(X):
    "the same with fresh bound letters"
    return sb(X,{})
def then(r,s,z=False):
    "first r then s"
    o={x:sb(t,s,z) for x,t in r.items()}
    for x,t in s.items(): o.setdefault(x,t)
    return o
a,b,c=V('a'),V('b'),V('c')
ea=('eps','a',eq(a,Z)); eF=('eps','a',F(a)); eb=('eps','c',eq(c,b))
AX=[imp(('all','a',F(a)),F(b)),imp(F(b),('ex','a',F(a))),imp(F(b),F(eF)),imp(('~',eq(eF,Z)),F(eF)),
    imp(A,imp(B,A)),imp(A,A),imp(F(a),F(a)),eq(a,a),imp(eq(a,b),imp(F(a),F(b)))]
# ---- proofs: (rule, formula, premises, data)
def ax(X): return ('ax',X,(),None)
def sub(p,r): return ('sub',sb(p[1],r),(p,),r)
def mp(p,q): return ('mp',q[1][2],(p,q),None)
def gen(p,x):
    _,X,Y=p[1]; return None if x in fv(X) else ('gen',imp(X,('all',x,Y)),(p,),x)
def exg(p,x):
    _,X,Y=p[1]; return None if x in fv(Y) else ('exg',imp(('ex',x,X),Y),(p,),x)
def ind(p0,p1,x,t):
    K=p1[1][1]
    if x in fv(sb(K,{x:Z})): return None
    if not(same(p0[1],sb(K,{x:Z})) and same(p1[1][2],sb(K,{x:S(V(x))}))): return None
    return ('ind',sb(K,{x:t}),(p0,p1),(x,t))
def close(p,s):
    "the procedure of the answer; s closed, all else 0 / 0=0"
    R,X,U,D=p; G=sb(X,s,True)
    if R=='ax': return ('leaf',G,(),(X,s))
    if R=='sub': return close(U[0],then(D,s,True))
    if R=='mp': return ('mp',G,tuple(close(u,s) for u in U),None)
    x=D if R!='ind' else D[0]; sx={**s,x:V(x)}
    if R=='ind': return ('ind',G,(close(U[0],s),),(x,sb(D[1],s,True),sb(U[1][1],sx,True),U[1],s))
    return (R,G,(),(x,sb(U[0][1],sx,True),U[0],s))
stat={}
def judge(E,deep=1):
    "the five points of the theorem, on the finished end piece; then above each obstacle with 0 and 1"
    R,G,U,D=E
    stat[R]=stat.get(R,0)+1
    if fv(G): return 'free variable'
    if R=='leaf':
        X,s=D; full={**{v:Z for v in 'abc'},'A':eq(Z,Z),'B':eq(Z,Z),'F':eq(Z,Z),**s}
        if any(fv(t) for t in full.values()): return 'open value'
        L=lit(X,{x:own(t) for x,t in full.items()})   # the value's own letters are chosen new
        if L is None: return 'closed value caught'
        if not same(L,G): return 'no axiom'
        return None
    if R=='mp' and not same(U[1][1],imp(U[0][1],G)): return 'detachment'
    if R in('gen','exg'):
        x,P,up,s=D; _,X,Y=P
        if not fv(P)<={x}: return 'premise'
        if R=='gen' and (x in fv(X) or not same(G,imp(X,('all',x,Y)))): return 'rule all'
        if R=='exg' and (x in fv(Y) or not same(G,imp(('ex',x,X),Y))): return 'rule ex'
    if R=='ind':
        x,t,P,up,s=D; K=P[1]
        if not fv(P)<={x} or fv(t): return 'premise'
        if not(same(P[2],sb(K,{x:S(V(x))})) and same(U[0][1],sb(K,{x:Z})) and same(G,sb(K,{x:t}))): return 'induction'
    for u in U:
        w=judge(u,deep)
        if w: return w
    if R in('gen','exg','ind') and deep:
        for z in (Z,S(Z)):
            E2=close(up,{**s,x:z})
            if not same(E2[1],sb(P,{x:z})): return 'numeral above'
            w=judge(E2,deep-1)
            if w: return w
TV=[Z,S(a),b,eb]                                     # values for individual variables
FV=[('ex','a',eq(a,H)),imp(F(H),eq(H,b)),eq(('eps','c',eq(c,H)),b),('all','b',F(b))]
AVs=[F(a),('all','a',F(a))]
SUBS=[{'a':t} for t in TV]+[{'b':t} for t in (Z,S(a),eb,V('c'))]+[{'F':f} for f in FV]+[{'A':t} for t in AVs]+[{'B':F(b)},{'a':b,'b':a},{'F':FV[1],'b':a}]
CLS=[{},{'a':S(Z),'b':ea,'c':S(S(Z)),'F':('ex','a',eq(a,H)),'A':('all','a',eq(a,a)),'B':eq(ea,Z)},
     {'a':ea,'F':imp(eq(H,Z),('all','b',('ex','c',eq(('eps','a',eq(a,H)),b))))}]
def pool():
    "every proof reached in three rounds from the axioms, one for each end formula (up to bound letters), size bounded, rounds 2 and 3 start from the first 900 only"
    P={}
    def add(p,l):
        if p and len(str(p[1]))<l: P.setdefault(can(p[1]),p)
    for X in AX: add(ax(X),999)
    for rd,(l,mx) in enumerate(((420,10**6),(420,900),(420,900))):
        L=list(P.values())[:mx]
        for p in L:
            for r in SUBS:
                if set(r)&fv(p[1]): add(sub(p,r),l)
            if p[1][0]=='>':
                for x in 'abc':
                    add(gen(p,x),l); add(exg(p,x),l)
                q=P.get(can(p[1][1]))
                if q: add(mp(q,p),l)
            if l<999:
                add(mp(p,sub(ax(AX[4]),{'A':p[1],'B':eq(c,c)})),l)
        for p in L:                                    # inductions on all fitting pairs
            if p[1][0]=='>' and 'a' in fv(p[1]):
                try: q=P.get(can(sb(p[1][1],{'a':Z})))
                except Exception: q=None
                if q:
                    for t in (S(b),eb,a): add(ind(q,p,'a',t),l)
    return list(P.values())
def J01():
    base=[F(a),F(eF),F(eb),eq(a,b),eq(ea,b),A,imp(F(a),A),('~',F(S(b)))]
    H1=base+[(q,x,X) for q in('all','ex') for x in 'ab' for X in base]
    HS=H1+[(q,x,X) for q in('all','ex') for x in 'ab' for X in H1[8:]]+[F(('eps',x,X)) for x in 'ab' for X in H1]
    T=[None,a,b,S(a),eF,eb]; FF=[None]+FV+[F(('eps','a',F(H))),A]; AA=[None,F(a),('ex','b',imp(F(b),eq(b,a)))]
    SS=[{k:v for k,v in zip('abFA',q) if v} for q in itertools.product(T[:4],T[::2],FF,AA)]
    m=0
    for X in HS[::3]:
        for i,r in enumerate(SS[::5]):
            Y=sb(X,r)
            for s in SS[(i%7)::23]: assert same(sb(Y,s),sb(X,then(r,s))); m+=1
    return f'composition lemma, own substitution: {m} triples of a fixed grid'
PL=[]
def J02():
    global PL; PL=pool(); stat.clear(); k={}
    for p in PL:
        k[p[0]]=k.get(p[0],0)+1
        for s in CLS:
            E=close(p,s); w=judge(E); assert w is None,(w,p[1])
            assert same(E[1],sb(p[1],s,True))
            if not fv(p[1]): assert same(E[1],p[1])
    assert len(PL)>3000 and k['mp']>300 and k.get('gen') and k.get('exg')
    return f'theorem on {len(PL)} proofs with different end formulas, last steps {k}, 3 closed replacements each; nodes seen {dict(stat)}'
def J03():
    r=sub(ax(AX[7]),{'a':Z}); K=ax(AX[4]); m=0
    st=mp(ax(eq(S(a),S(a))),sub(K,{'A':eq(S(a),S(a)),'B':eq(a,a)}))
    G=('ex','b',eq(b,H)); 
    p2=ax(imp(F(Z),F(Z))); s2=ax(imp(imp(F(a),F(a)),imp(F(S(a)),F(S(a)))))
    for t in (Z,S(a),b,eb,eF):
        for q in (ind(r,st,'a',t),ind(p2,s2,'a',t)):
            assert q
            for w in (q,sub(q,{'F':G}),sub(sub(q,{'b':S(a)}),{'F':FV[1]})):
                g=mp(w,sub(K,{'A':w[1],'B':eq(Z,Z)})); g=gen(g,'b')
                for x in (w,g):
                    for s in CLS: assert judge(close(x,s),2) is None; m+=1
    return f'inductions with terms and eps for the variable, below them substitutions and a quantifier rule: {m} runs'
def J04():
    u=sb(AX[0],{'F':('ex','c',eq(c,H)),'b':ea}); X,Y=u[1],u[2]
    def deep(T):
        m=max([deep(y) for y in T[1:] if isinstance(y,tuple)] or [0]); return m+(T[0] in Q)
    def wr(T,e):
        if T[0]=='v': return ('v',e.get(T[1],T[1]))
        if T[0] in Q: y=f'x{deep(T[2])}'; return (T[0],y,wr(T[2],{**e,T[1]:y}))
        return (T[0],)+tuple(wr(y,e) for y in T[1:])
    W=wr(u,{}); K=wr(('ex','c',eq(c,H)),{}); L=lit(AX[0],{'F':K,'b':wr(ea,{})})
    assert L is not None and same(L,W)
    inner=W[1][2][1]; other=W[2][1]; assert inner!=other   # K has another inner letter on the two sides
    assert lit(AX[0],{'F':K,'b':wr(ea,{})})!=W
    return 'lettering by depth: the axiom then needs a renaming after its closed substitution when b holds a binder (so point 3 is true only up to bound letters, as the answer lays down)'
def J05():
    m=0
    for X in AX:
        for s in CLS[1:]:
            for x in 'abc':
                Y=('all',x,X); full={**{v:Z for v in 'abc'},'A':eq(Z,Z),'B':eq(Z,Z),'F':eq(H,H),**s}
                L=lit(Y,{v:own(t) for v,t in full.items()}); assert L is not None and same(L,sb(Y,full)); m+=1
    P=('all','a',imp(F(a),F(a))); assert lit(P,{'F':FV[0]}) is None and lit(imp(F(b),F(b)),{'F':FV[0]}) is not None
    return f'closed values put in from below are never caught by the letters of the formula ({m}); their own letters can catch its variables, as the answer says'
def J06():
    g=gen(ax(imp(A,F(a))),'a'); s={'A':eq(a,Z)}; assert g
    P=sb(g[2][0][1],s); assert 'a' in fv(P[1])
    E=close(g,{'A':eq(Z,Z)}); assert judge(E,0) is None
    bad=('gen',E[1],(),('a',P,None,{})); assert judge(bad,0) is not None
    bad=('leaf',eq(Z,S(Z)),(),(AX[7],{})); assert judge(bad)=='no axiom'
    bad=('mp',eq(Z,Z),(close(ax(AX[7]),{}),close(ax(AX[5]),{'A':eq(S(Z),Z)})),None); assert judge(bad)=='detachment'
    return 'my judge refuses an open value above a rule, a false leaf, a false detachment'
def J07():
    # numeral put for a in the rule: truth in domain {0,1}: B(0) true, B(1) false, A true
    Bv=[True,False]; assert (not True or Bv[0]) and not(not True or all(Bv))
    assert (not Bv[1] or False) and not(not any(Bv) or False)
    return 'with a numeral for the own variable both quantifier rules fail in a domain of two'
if __name__=='__main__':
    for f in (J01,J02,J03,J04,J05,J06,J07):
        t=time.time()
        try: print(f.__name__,'PASS',f(),flush=True)
        except Exception as x: print(f.__name__,'FAIL',type(x).__name__,str(x)[:300],flush=True)
