import sys, random, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kernel as K, derivation as D
from kernel import *
N=[0]
def say(ok, txt): N[0]+=1; print('K%02d %s %s'%(N[0],'PASS' if ok else 'FAIL',txt),flush=True)
def show(t, c=()):
    "print a formula; bound variables are named by depth: x0, f1, ...; s<=t and s<t are recognised by their exact form"
    h=t[0]
    if h in ('v','fv'): return t[1]
    if h in ('b','fb'): return c[t[1]]
    if h in ('0','a'): return h
    if h=='S': return show(t[1],c)+"'"
    if h in ('bb','phi'): return {'bb':'b','phi':'phi'}[h]+'('+','.join(show(x,c) for x in t[1:])+')'
    if h=='ap': return show(t[1],c)+'('+show(t[2],c)+')'
    if h=='allf':
        try:
            d=lambda u:lift(u,-1,1); s,r=d(t[1][1][1][1][2]),d(t[1][2][1][2])
            if LE(s,r)==t: return show(s[1],c)+'<'+show(r,c) if s[0]=='S' else show(s,c)+'<='+show(r,c)
        except (IndexError,TypeError): pass
    if h in BIND:
        v=('f' if BIND[h]=='f' else 'x')+str(len(c)); q={'alln':'(%s)','allf':'(%s)','exn':'(E%s)','exf':'(E%s)','eps':'eps_%s','epsf':'eps_%s'}[h]%v
        return q+'{'+show(t[1],(v,)+c)+'}'
    if h=='=': return show(t[1],c)+'='+show(t[2],c)
    if h=='~': return '~('+show(t[1],c)+')'
    return '('+show(t[1],c)+{'&':' & ','|':' v ','>':' -> ','<>':' <-> '}[h]+show(t[2],c)+')'
STEPS.clear(); L=D.derive('least'); nL=sum(STEPS.values()); STEPS.clear(); I=D.derive('induction'); nI=sum(STEPS.values())
fm=L.pop('_forms'); I.pop('_forms')
A=lambda f,n,x='x1':"(%s(0)=a & (%s){(%s<%s -> %s(%s')=b(%s(%s),%s))})"%(f,x,x,n,f,x,f,x,x)
g=lambda t:"phi(%s,n',b(f(n),n),f(%s))"%(t,t)
Gs="(%s=a & (x0){(x0<n' -> %s=b(%s,x0))})"%(g('0'),g("x0'"),g('x0'))
Ex=lambda n:'(Ef0){'+A('f0',n)+'}'
want={'102 r03':"(a<n -> a'<n')",'102 r09':"(a<n' -> (a<n v a=n))","a<a'":"a<a'",'not a<0':'~(a<0)',
 'a<b <-> a<=b & a/=b':'(a<b <-> (a<=b & ~(a=b)))','a<b <-> not b<=a':'(a<b <-> ~(b<=a))',
 '101 r20':'phi(0,0,a,0)=a','101 r21':"(phi(0,0,a,0)=a & (x0){(x0<0 -> phi(x0',0,a,0)=b(phi(x0,0,a,0),x0))})",
 '101 r26':"(~(x=n') -> %s=f(x))"%g('x'),'101 r27a':g('0')+'=f(0)',
 '101 r27b':"(%s=b(f(n),n) & b(f(n),n)=b(%s,n))"%(g("n'"),g('n')),
 '102 r01':'(f(0)=a -> %s=a)'%g('0'),'102 r04':"(x<n -> (%s=f(x') & %s=f(x)))"%(g("x'"),g('x')),
 '102 r05':"(x<n -> (f(x')=b(f(x),x) -> %s=b(%s,x)))"%(g("x'"),g('x')),
 '102 r06':"((x<n -> f(x')=b(f(x),x)) -> (x<n -> %s=b(%s,x)))"%(g("x'"),g('x')),
 '102 r07':"((x<n -> f(x')=b(f(x),x)) -> (x<n' -> %s=b(%s,x)))"%(g("x'"),g('x')),
 '102 r11':'(%s -> %s)'%(A('f','n','x0'),Gs),'102 r14':"(%s -> %s)"%(A('h',"n'",'x0'),Ex("n'")),
 '102 r15':"(%s -> %s)"%(Gs,Ex("n'")),'102 r16':'(%s -> %s)'%(Ex('n'),Ex("n'")),'102 r17':Ex('n'),
 '(i) unique':'((%s & %s) -> ((a<=n & a<=m) -> f(a)=h(a)))'%(A('f','n','x0'),A('h','m','x0')),
 '102 r21':"(Ef0){(f0(0)=a & (x1){f0(x1')=b(f0(x1),x1)})}"}
e=lambda n,d:'eps_f%d{'%d+A('f%d'%d,n,'x%d'%(d+1))+'}'
want['(ii) A(f_n,n)']="(%s(0)=a & (x0){(x0<n -> %s(x0')=b(%s(x0),x0))})"%(e('n',0),e('n',1),e('n',1))
Fx=lambda s:e(s,0)+'(%s)'%s
want["(iii) F(0), F(x')"]="(%s=a & %s=b(%s,x))"%(Fx('0'),Fx("x'"),Fx('x'))
eb=lambda d:"eps_f%d{(f%d(0)=a & (x%d){f%d(x%d')=b(f%d(x%d),x%d)})}"%(d,d,d+1,d,d+1,d,d+1,d+1)
want['102 r22']="(%s(0)=a & (x0){%s(x0')=b(%s(x0),x0)})"%(eb(0),eb(1),eb(1))
def ok(T,ks): return all(not T[k].hyps and show(T[k].c)==want[k] for k in ks)
order=['102 r03','102 r09',"a<a'",'not a<0','a<b <-> a<=b & a/=b','a<b <-> not b<=a']
page=[k for k in want if k[:3] in('101','102') and k not in('102 r21','102 r22','102 r03','102 r09')]
base={"a'/=0","a'=b'->a=b",'098 r03','101 r10','101 r11','100 r01'}
say(ok(L,order) and ok(I,order),'order facts derived, < defined as on page 37 (%d formulas, no hypotheses left)'%len(order))
say(not L['0<=b'].hyps and L['0<=b'].ax=={'098 r03','098 r04',"a'/=0"} and not L['induction for h(x)=0'].hyps
    and all('induction' not in t.ax for t in L.values()),'induction itself derived from 098 r03, r04; the schema is used nowhere')
say(ok(L,page) and ok(I,page),'page 101 r20 to page 102 r17 derived line by line (%d formulas, r12 left out)'%len(page))
say(ok(L,['(i) unique','(ii) A(f_n,n)']) and ok(I,['(i) unique','(ii) A(f_n,n)']),'(i) two solutions agree; (ii) A(f_n,n) for f_n = eps_f A(f,n)')
say(ok(L,["(iii) F(0), F(x')"]) and ok(I,["(iii) F(0), F(x')"]),"(iii) F(x)=f_x(x) satisfies the recursion")
say(ok(L,['102 r21','102 r22']) and L['102 r22'].ax==base|{'098 r04'},'r21, r22 derived without induction schema: %d kernel steps'%nL)
say(ok(I,['102 r21','102 r22']) and I['102 r22'].ax==base|{'induction'},'r21, r22 derived with the induction schema, without 098 r04: %d kernel steps'%nI)
# the page's own last step
one=allE(allI('n','n',L['102 r17']),S(('v','x')))
say(show(one.c)==Ex("x'") and one.c!=L['102 r21'].c,"x' for n in r17 gives only the premise x1<x', bound x1, free x: not r21")
def refused(fn):
    try: fn()
    except Refused: return True
    return False
f=('fv','f'); Af=L['102 r11'].c[1]
say(refused(lambda:exE(hyp(fm['EA'](('v','n'))),'f',mp(L['102 r11'],hyp(Af)))) and refused(lambda:allI('n','n',hyp(Af)))
    and refused(lambda:ax_ind(('=',('b',0),Z),Z) if not setattr(K,'ALLOW_INDUCTION',False) else 0)
    and refused(lambda:taut(('=',Z,('a',)))) and refused(lambda:Thm(None,'x',[],('=',Z,Z),[])),'kernel refuses r12 as written, a caught variable, the switched-off schema, a non-tautology, a forged theorem')
# meaning of formulas in finite structures: domain 0..k-1, any successor map
class M:
    def __init__(s,k,suc,rnd): s.k=k; s.suc=suc; s.fs=list(itertools.product(range(k),repeat=k)); s.a=rnd.randrange(k); s.b=[[rnd.randrange(k) for _ in range(k)] for _ in range(k)]
    def ev(s,t,env,c=()):
        h=t[0]; e=lambda u,cc=c:s.ev(u,env,cc)
        if h in('v','fv'): return env[t[1]]
        if h in('b','fb'): return c[t[1]]
        if h=='0': return 0
        if h=='a': return s.a
        if h=='S': return s.suc[e(t[1])]
        if h=='bb': return s.b[e(t[1])][e(t[2])]
        if h=='phi': return e(t[3]) if e(t[1])==e(t[2]) else e(t[4])
        if h=='ap': return e(t[1])[e(t[2])]
        if h in BIND:
            R=range(s.k) if BIND[h]=='n' else s.fs; g=(v for v in R if e(t[1],(v,)+c))
            if h[:3]=='eps': return next(g,R[0])
            return next(g,None) is not None if h[:2]=='ex' else all(e(t[1],(v,)+c) for v in R)
        if h=='=': return e(t[1])==e(t[2])
        if h=='~': return not e(t[1])
        p,q=e(t[1]),e(t[2]); return {'&':p and q,'|':p or q,'>':(not p) or q,'<>':p==q}[h]
rnd=random.Random(1)
def rt(d,c):
    o=[('v','p'),Z,('a',)]+[('b',i) for i,k in enumerate(c) if k=='n']*2
    if d<=0 or rnd.random()<.2: return rnd.choice(o)
    r=rnd.randrange(6)
    if r==0: return S(rt(d-1,c))
    if r==1: return ('bb',rt(d-1,c),rt(d-1,c))
    if r==2: return ('eps',rf(d-1,('n',)+c))
    if r==3: return ('ap',('epsf',rf(d-1,('f',)+c)),rt(d-1,c))
    return ('ap',rnd.choice([('fv','g')]+[('fb',i) for i,k in enumerate(c) if k=='f']*3),rt(d-1,c))
def rf(d,c):
    r=rnd.randrange(6)
    if d<=0 or r<2: return ('=',rt(d,c),rt(d,c))
    if r==2: return ('~',rf(d-1,c))
    if r==3: return (rnd.choice('&|>'),rf(d-1,c),rf(d-1,c))
    h=rnd.choice(['alln','allf','exn','exf']); return (h,rf(d-1,(BIND[h],)+c))
bad=cnt=0
while cnt<6000:
    m=M(2,[rnd.randrange(2) for _ in range(2)],rnd); env={'p':rnd.randrange(2),'g':rnd.choice(m.fs)}
    k=rnd.choice('nf'); body=rf(4,(k,)); val=rt(2,()) if k=='n' else rt(2,('n',))
    v=m.ev(val,env) if k=='n' else tuple(m.ev(val,env,(i,)) for i in range(2))
    bad+= (not formula(inst(body,k,val))) or m.ev(inst(body,k,val),env)!=m.ev(body,env,(v,))
    nm='p' if k=='n' else 'g'; whole=rf(4,()); bad+= m.ev(close(whole,k,nm),env,(env[nm],))!=m.ev(whole,env); cnt+=1
say(bad==0,"substitution and binding in the kernel keep the meaning: %d random formulas, two-element structures"%cnt)
good=True; free_=[k for k,t in L.items() if t.ax<={'098 r03',"a'/=0"} and k[:3] not in ('101','102','(i)','ind')]
for suc in itertools.product(range(3),repeat=3):
    m=M(3,suc,rnd)
    for x,y in itertools.product(range(3),repeat=2):
        r,z={x},x
        for _ in range(3): z=suc[z]; r.add(z)
        good&= m.ev(LE(('v','a'),('v','b')),{'a':x,'b':y})==(y in r)
        for k in free_:
            if "a'/=0" not in L[k].ax or 0 not in suc: good&=all(m.ev(L[k].c,{'a':x,'b':y,'n':n}) for n in range(3))
say(good and len(free_)>=6,'on all 27 successor maps on 3 things <= means "reached from"; the %d order theorems that need at most a\'/=0 and 098 r03 hold wherever a\'/=0 does'%len(free_))
# need of induction: numbers and one more thing c with c'=c; b(u,x)=phi(u,0,0',0) has no fixed value
phi=lambda a,b,u,v:u if a==b else v
say(all(phi(u,0,1,0)!=u for u in list(range(50))+['c']),"with an extra thing c=c' the equation f(c')=b(f(c),c) has no solution for b(u,x)=phi(u,0,0',0): induction or 098 r04 cannot be left out")
