"""The derivation.  derive(mode) returns the named theorems.  mode 'least': induction is derived from 098 r03, r04;
mode 'induction': the schema 098 r20 is taken as given and r04 is not used."""
import kernel as K
from kernel import *
A0=('a',)
def eq(s,t): return ('=',s,t)
def no(A): return ('~',A)
def an(*x):
    r=x[0]
    for y in x[1:]: r=('&',r,y)
    return r
def orr(a,b): return ('|',a,b)
def im(a,b): return ('>',a,b)
def iff(a,b): return ('<>',a,b)
_c=[0]
def fresh():
    _c[0]+=1; return '_%d'%_c[0]
def B(fn,kind='n'):
    n=fresh(); return close(fn(('v',n) if kind=='n' else ('fv',n)),kind,n)
def ALL(fn): return ('alln',B(fn))
def EX(fn): return ('exn',B(fn))
def EXF(fn): return ('exf',B(fn,'f'))
def ap(f,t): return ('ap',f,t)
def LT(s,t): return LE(S(s),t)
def V(n): return ('v',n)
def F(n): return ('fv',n)
def var(f): return ap(f,('b',0))
def spec(th,**kw):
    "put terms for free variables (generalise, then instance), all at once"
    ks=list(kw.items()); tmp=[]
    for k,v in ks: th=allI('n',k,th)
    for k,v in reversed(ks): th=allE(th,v)
    return th
def specf(th,name,lam): return allE(allI('f',name,th),lam)
def rw(e,fn,th): return leib(e,B(fn),th)
def sym(e): s=e.c[1]; return rw(e,lambda x:eq(x,s),refl(s))
def trans(e,f): s=e.c[1]; return rw(f,lambda x:eq(s,x),e)
def cong(e,fn): s=e.c[1]; return rw(e,lambda x:eq(fn(s),fn(x)),refl(fn(s)))
def bi(P,Q): return an(P,Q)

def derive(mode):
    K.ALLOW_INDUCTION = (mode=='induction'); T={}
    a,b,n,m,x,y=[V(k) for k in 'abnmxy']; f,h=F('f'),F('h')
    def comp(P):
        "a set as a function: H(x)=eps_y((P(x)&y=0)v(~P(x)&y=1)); returns H and P(x)<->H(x)=0"
        M=lambda u:B(lambda w:orr(an(P(u),eq(w,Z)),an(no(P(u)),eq(w,S(Z)))))
        u=V(fresh()); Mu=M(u); e=('eps',Mu); I=lambda t:inst(Mu,'n',t)
        th=mp(ax_eps(Mu,Z),taut(I(Z),hyp(P(u)),refl(Z))); t1=impI(P(u),taut(eq(e,Z),th,hyp(P(u))))
        N=no(P(u)); th=mp(ax_eps(Mu,S(Z)),taut(I(S(Z)),hyp(N),refl(S(Z)))); e1=taut(eq(e,S(Z)),th,hyp(N))
        z=trans(sym(e1),hyp(eq(e,Z)))
        t2=impI(N,impI(eq(e,Z),taut(no(eq(Z,Z)),z,ax_succ0(Z))))
        r=taut(iff(P(u),eq(e,Z)),t1,t2,refl(Z))
        return close(e,'n',u[1]), allI('n',u[1],r)
    def along(le,P,th0,step):
        "from s<=t, P(s), (x)(P(x)->P(x')): P(t)"
        H,eqv=comp(P); g=allE(le,H); prem=g.c[1]; w=V(fresh())
        s=prem[1][1]  # H(s)
        c=allI('n',w[1],taut(im(eq(inst(H,'n',w),Z),eq(inst(H,'n',S(w)),Z)),allE(step,w),allE(eqv,w),allE(eqv,S(w))))
        t=le_args(le.c); p0=taut(prem[1],th0,allE(eqv,t[0]))
        return taut(P(t[1]),mp(g,taut(prem,p0,c)),allE(eqv,t[1]))
    def le_args(c):
        "read s,t back out of s<=t (they lie under one binder and do not use it)"
        d=lambda t:lift(t,-1,1); r=(d(c[1][1][1][1][2]),d(c[1][2][1][2])); need(LE(*r)==c,'not <='); return r
    # --- order facts without induction
    q=an(eq(ap(f,a),Z),ALL(lambda u:im(eq(ap(f,u),Z),eq(ap(f,S(u)),Z))))
    T['refl a<=a']=allI('f','f',impI(q,taut(eq(ap(f,a),Z),hyp(q))))
    refl_=lambda t:spec(T['refl a<=a'],a=t)
    hl=hyp(LE(a,b)); fb=mp(allE(hl,var(f)),hyp(q)); cl=taut(q[2],hyp(q))
    T["a<=b -> a<=b'"]=impI(LE(a,b),allI('f','f',impI(q,mp(allE(cl,b),fb))))
    P=lambda t:orr(eq(t,a),EX(lambda y:an(eq(t,S(y)),LE(a,y))))
    ex=lambda t:EX(lambda y:an(eq(t,S(y)),LE(a,y)))
    c1=rw(sym(hyp(eq(x,a))),lambda u:LE(a,u),refl_(a))
    c1=taut(P(S(x)),exI(ex(S(x)),x,taut(an(eq(S(x),S(x)),LE(a,x)),refl(S(x)),c1)))
    k=an(eq(x,S(y)),LE(a,y)); l=mp(spec(T["a<=b -> a<=b'"],b=y),taut(LE(a,y),hyp(k)))
    l=rw(sym(taut(eq(x,S(y)),hyp(k))),lambda u:LE(a,u),l)
    l=taut(P(S(x)),exI(ex(S(x)),x,taut(an(eq(S(x),S(x)),LE(a,x)),refl(S(x)),l)))
    c2=exE(hyp(ex(x)),'y',l)
    st=allI('n','x',impI(P(x),taut(P(S(x)),hyp(P(x)),impI(eq(x,a),c1),impI(ex(x),c2))))
    T["a<=b -> b=a v (Ey)(b=y' & a<=y)"]=impI(LE(a,b),along(hl,P,taut(P(a),refl(a)),st))
    pred=T["a<=b -> b=a v (Ey)(b=y' & a<=y)"]
    k=an(eq(Z,S(y)),LE(a,y)); w=taut(eq(Z,a),sym(taut(eq(Z,S(y)),hyp(k))),ax_succ0(y))
    w=exE(hyp(ex(Z)),'y',w); p0=spec(pred,b=Z)
    w=taut(eq(Z,a),mp(p0,hyp(LE(a,Z))),impI(ex(Z),w)); T['a<=0 -> a=0']=impI(LE(a,Z),sym(w))
    # a<n' -> a<n v a=n
    pp=spec(pred,a=S(a),b=S(n)); H=hyp(LT(a,S(n))); d=mp(pp,H); e2=d.c[2]; goal=orr(LT(a,n),eq(a,n))
    g1=impI(eq(S(n),S(a)),taut(goal,sym(mp(ax_inj(n,a),hyp(eq(S(n),S(a)))))))
    k=an(eq(S(n),S(y)),LE(S(a),y)); ny=mp(ax_inj(n,y),taut(k[1],hyp(k)))
    g2=impI(e2,exE(hyp(e2),'y',taut(goal,rw(sym(ny),lambda u:LE(S(a),u),taut(k[2],hyp(k))))))
    T['102 r09']=impI(LT(a,S(n)),taut(goal,d,g1,g2))
    T["a<a'"]=refl_(S(a))
    T['not a<0']=taut(no(LT(a,Z)),spec(T['a<=0 -> a=0'],a=S(a)),ax_succ0(a))
    sm=T["a<=b -> a<=b'"]
    P=lambda t:LE(S(a),S(t))
    T["a<=b -> a'<=b'"]=impI(LE(a,b),along(hl,P,refl_(S(a)),allI('n','x',spec(sm,a=S(a),b=S(x)))))
    T['102 r03']=spec(T["a<=b -> a'<=b'"],a=S(a),b=n)
    tr=along(hyp(LE(b,n)),lambda t:LE(a,t),hl,allI('n','x',spec(sm,b=x)))
    T['a<=b & b<=n -> a<=n']=impI(an(LE(a,b),LE(b,n)),mp(mp(impI(LE(a,b),impI(LE(b,n),tr)),taut(LE(a,b),hyp(an(LE(a,b),LE(b,n))))),taut(LE(b,n),hyp(an(LE(a,b),LE(b,n))))))
    aS=mp(spec(sm,b=a),refl_(a))
    T["a'<=b -> a<=b"]=taut(im(LE(S(a),b),LE(a,b)),spec(T['a<=b & b<=n -> a<=n'],b=S(a),n=b),aS)
    P=lambda t:orr(eq(t,a),LE(S(a),t))
    c1=rw(sym(cong(hyp(eq(x,a)),S)),lambda u:LE(S(a),u),refl_(S(a)))
    st=allI('n','x',impI(P(x),taut(P(S(x)),hyp(P(x)),impI(eq(x,a),c1),spec(sm,a=S(a),b=x))))
    T["a<=b -> b=a v a<b"]=impI(LE(a,b),along(hl,P,taut(P(a),refl(a)),st))
    # --- induction
    if mode=='least':
        M=B(lambda u:orr(eq(u,Z),eq(u,b))); e=('eps',M); I=lambda t:inst(M,'n',t)
        m0=taut(I(Z),refl(Z)); mb=taut(I(b),refl(b))
        l0=mp(ax_least(M,Z),m0); lb=mp(ax_least(M,b),mb)
        e0=mp(spec(T['a<=0 -> a=0'],a=e),l0)      # e<=0, so e=0; and e<=b
        T['0<=b']=rw(e0,lambda u:LE(u,b),lb)
        def induct(P,th0,step,t): return along(spec(T['0<=b'],b=t),P,th0,step)
    else:
        def induct(P,th0,step,t): return mp(ax_ind(B(P),t),taut(an(th0.c,step.c),th0,step))
        T['0<=b']=induct(lambda t:LE(Z,t),refl_(Z),allI('n','x',spec(sm,a=Z,b=x)),b)
    # a sample of the schema with an undetermined set, h(x)=0
    st_=ALL(lambda u:im(eq(ap(h,u),Z),eq(ap(h,S(u)),Z))); q=an(eq(ap(h,Z),Z),st_)
    T['induction for h(x)=0']=impI(q,induct(lambda t:eq(ap(h,t),Z),taut(q[1],hyp(q)),taut(q[2],hyp(q)),n))
    # irreflexive
    P=lambda t:no(LE(S(t),t)); ih=hyp(P(x)); L=hyp(LE(S(S(x)),S(x)))
    d=mp(spec(T['102 r09'],a=S(x),n=x),L)
    i1=spec(T["a'<=b -> a<=b"],a=S(x),b=x)
    i2=impI(eq(S(x),x),rw(hyp(eq(S(x),x)),lambda u:LE(S(x),u),refl_(S(x))))
    st=allI('n','x',impI(P(x),taut(P(S(x)),ih,impI(L.c,d),i1,i2)))
    T['not a<a']=induct(P,spec(T['not a<0'],a=Z),st,a)
    T['a<n -> a/=n']=taut(im(LT(a,n),no(eq(a,n))),impI(LT(a,n),impI(eq(a,n),rw(sym(hyp(eq(a,n))),lambda u:LT(a,u),hyp(LT(a,n))))),T['not a<a'])
    # agreement of < with pages 98 and 116
    T['a<b <-> a<=b & a/=b']=taut(iff(LT(a,b),an(LE(a,b),no(eq(a,b)))),T["a'<=b -> a<=b"],spec(T['a<n -> a/=n'],n=b),T["a<=b -> b=a v a<b"],
        impI(eq(b,a),sym(hyp(eq(b,a)))))
    P=lambda t:orr(LE(t,b),LT(b,t)); 
    j1=impI(eq(b,x),rw(hyp(eq(b,x)),lambda u:LT(b,S(u)),refl_(S(b))))
    st=allI('n','x',impI(P(x),taut(P(S(x)),hyp(P(x)),spec(T["a<=b -> b=a v a<b"],a=x),j1,spec(sm,a=S(b),b=x))))
    T['a<=b v b<a']=induct(P,taut(P(Z),T['0<=b']),st,a)
    T['a<b <-> not b<=a']=taut(iff(LT(a,b),no(LE(b,a))),spec(T['a<=b v b<a'],a=b,b=a),spec(T['a<=b & b<=n -> a<=n'],a=S(a),n=a),T['not a<a'])
    # --- pages 101, 102 up to r17
    def R(f,x): return eq(ap(f,S(x)),('bb',ap(f,x),x))
    def Alam(lam,n): # A(lam,n), lam a term with open place
        return inst(B(lambda f:an(eq(ap(f,Z),A0),ALL(lambda x:im(LT(x,n),R(f,x)))),'f'),'f',lam)
    A_=lambda f,n:Alam(var(f),n); EA=lambda n:EXF(lambda f:A_(f,n))
    g0=B(lambda x:('phi',x,Z,A0,Z))
    T['101 r20']=mp(ax_phi1(Z,Z,A0,Z),refl(Z))
    AG=Alam(g0,Z)
    T['101 r21']=taut(AG,T['101 r20'],allI('n','x',taut(inst(AG[2][1],'n',x),spec(T['not a<0'],a=x))))
    T['101 r22']=impI(AG,exI(EA(Z),g0,hyp(AG))); base=mp(T['101 r22'],T['101 r21'])
    bn=('bb',ap(f,n),n); g=lambda t:('phi',t,S(n),bn,ap(f,t)); glam=B(g)
    off=ax_phi2(x,S(n),bn,ap(f,x)); T['101 r26']=off
    gz=mp(spec(off,x=Z),taut(no(eq(Z,S(n))),impI(eq(Z,S(n)),sym(hyp(eq(Z,S(n))))),ax_succ0(n))); T['101 r27a']=gz
    gn1=mp(ax_phi1(S(n),S(n),bn,ap(f,S(n))),refl(S(n)))
    nn=taut(no(eq(n,S(n))),spec(T['a<n -> a/=n'],a=n,n=S(n)),refl_(S(n)))
    gn=mp(spec(off,x=n),nn); gn0=cong(sym(gn),lambda u:('bb',u,n)); gn2=trans(gn1,gn0)
    T['101 r27b']=taut(an(gn1.c,gn0.c),gn1,gn0)
    T['102 r01']=impI(eq(ap(f,Z),A0),trans(gz,hyp(eq(ap(f,Z),A0))))
    ax=spec(T['a<n -> a/=n'],a=S(x),n=S(n)); hx=hyp(LT(x,n))
    o1=mp(spec(off,x=S(x)),mp(ax,mp(spec(T['102 r03'],a=x),hx)))
    o2=mp(off,mp(spec(T['a<n -> a/=n'],a=x,n=S(n)),mp(spec(sm,a=S(x),b=n),hx)))
    T['102 r04']=impI(LT(x,n),taut(an(o1.c,o2.c),o1,o2))
    Rg=lambda t:eq(g(S(t)),('bb',g(t),t))
    r5=trans(trans(o1,hyp(R(f,x))),cong(sym(o2),lambda u:('bb',u,x)))
    T['102 r05']=impI(LT(x,n),impI(R(f,x),r5))
    T['102 r06']=taut(im(im(LT(x,n),R(f,x)),im(LT(x,n),Rg(x))),T['102 r05'])
    at=impI(eq(x,n),rw(sym(hyp(eq(x,n))),(lambda u:eq(('phi',S(u),S(n),bn,ap(f,S(u))),('bb',('phi',u,S(n),bn,ap(f,u)),u))),gn2))
    T['102 r07']=taut(im(im(LT(x,n),R(f,x)),im(LT(x,S(n)),Rg(x))),T['102 r06'],spec(T['102 r09'],a=x),at)
    Af=A_(f,n); Ag=Alam(glam,S(n))
    u1=mp(T['102 r07'],allE(taut(Af[2],hyp(Af)),x))
    T['102 r11']=impI(Af,taut(Ag,mp(T['102 r01'],taut(Af[1],hyp(Af))),allI('n','x',u1)))
    T['102 r14']=impI(A_(h,S(n)),exI(EA(S(n)),var(h),hyp(A_(h,S(n)))))
    T['102 r15']=specf(T['102 r14'],'h',glam); need(T['102 r15'].c==im(Ag,EA(S(n))),'r15')
    T['102 r16']=impI(EA(n),exE(hyp(EA(n)),'f',mp(T['102 r15'],mp(T['102 r11'],hyp(Af)))))
    T['102 r17']=induct(EA,base,allI('n','n',T['102 r16']),n)
    # --- the repaired end
    U=an(A_(f,n),A_(h,m)); HU=hyp(U); P=lambda t:im(an(LE(t,n),LE(t,m)),eq(ap(f,t),ap(h,t)))
    z=taut(P(Z),trans(taut(eq(ap(f,Z),A0),HU),sym(taut(eq(ap(h,Z),A0),HU))))
    C=an(LE(S(x),n),LE(S(x),m)); HC=hyp(C)
    fx=mp(hyp(P(x)),taut(P(x)[1],HC,spec(T["a'<=b -> a<=b"],a=x,b=n),spec(T["a'<=b -> a<=b"],a=x,b=m)))
    e1=mp(allE(taut(U[1][2],HU),x),taut(LT(x,n),HC)); e2=mp(allE(taut(U[2][2],HU),x),taut(LT(x,m),HC))
    e=trans(trans(e1,cong(fx,lambda u:('bb',u,x))),sym(e2))
    T['(i) unique']=impI(U,induct(P,z,allI('n','x',impI(P(x),impI(C,e))),a))
    Ab=lambda n:B(lambda f:A_(f,n),'f'); fam=lambda n:('epsf',Ab(n)); ff=lambda n:var(fam(n))
    ch=ax_epsf(Ab(n),var(f)); fn=exE(T['102 r17'],'f',mp(ch,hyp(A_(f,n)))); need(fn.c==Alam(ff(n),n),'(ii)')
    T['(ii) A(f_n,n)']=fn
    Fl=B(lambda x:ap(fam(x),x)); Fx=lambda t:ap(fam(t),t)
    F0=taut(eq(Fx(Z),A0),spec(fn,n=Z)); As=spec(fn,n=S(x))
    s1=mp(allE(taut(As.c[2],As),x),refl_(S(x)))   # f_{x'}(x') = b(f_{x'}(x),x)
    un=specf(specf(T['(i) unique'],'f',ff(S(V('#p')))),'h',ff(V('#q')))
    un=spec(un,**{'#p':x,'#q':x}); un=spec(un,n=S(x),m=x,a=x)
    s2=mp(mp(un,taut(un.c[1],As,spec(fn,n=x))),taut(un.c[2][1],mp(spec(sm,a=x,b=x),refl_(x)),refl_(x)))
    s=trans(s1,cong(s2,lambda u:('bb',u,x)))
    T["(iii) F(0), F(x')"]=taut(an(F0.c,s.c),F0,s)
    Bf=B(lambda f:an(eq(ap(f,Z),A0),ALL(lambda x:R(f,x))),'f')
    BF=inst(Bf,'f',Fl); T['102 r21']=exI(('exf',Bf),Fl,taut(BF,F0,allI('n','x',s)))
    T['102 r22']=mp(ax_epsf(Bf,Fl),taut(BF,F0,allI('n','x',s)))
    T['_forms']=dict(EA=EA,Bf=Bf,LT=LT,Ab=Ab)
    return T
