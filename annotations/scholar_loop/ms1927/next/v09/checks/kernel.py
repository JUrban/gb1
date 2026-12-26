"""Proof kernel: number terms, unary function variables, epsilon for both sorts.
A Thm can be made only by the rules in this file; it carries its hypotheses and the axioms it used.
Bound variables are de Bruijn indices (one count for both sorts), free ones carry names, so nothing is ever captured.
There is NO rule of induction unless ALLOW_INDUCTION is set, and no recursion schema at all.
Functions occur only applied, f(t); for f(.) a term with one open place (index 0) may be put (page 117, rule of insertion)."""
import itertools
ALLOW_INDUCTION = False
BIND = {'alln':'n','allf':'f','exn':'n','exf':'f','eps':'n','epsf':'f'}
ARITY = {'0':0,'a':0,'S':1,'bb':2,'phi':4}
STEPS = {}

def lift(t, k, d=0):
    if k == 0 or not isinstance(t, tuple): return t
    if t[0] in ('b','fb'): return (t[0], t[1]+k) if t[1] >= d else t
    if t[0] in ('v','fv'): return t
    if t[0] in BIND: return (t[0], lift(t[1], k, d+1))
    return (t[0],)+tuple(lift(s, k, d) for s in t[1:])
def inst(t, kind, val, d=0):
    "put val for index d (kind n: a closed term; kind f: a term with open place 0)"
    h = t[0]
    if h == 'b': return lift(val, d) if (kind == 'n' and t[1] == d) else t
    if h in ('v','fv','fb'): return t
    if h == 'ap' and kind == 'f' and t[1] == ('fb', d):
        return beta(val, inst(t[2], kind, val, d))
    if h in BIND: return (h, inst(t[1], kind, val, d+1))
    return (h,)+tuple(inst(s, kind, val, d) for s in t[1:])
def beta(lam, s, k=0):
    "lam with its open place filled by s (s may itself contain indices of outer binders)"
    h = lam[0]
    if h == 'b': return lift(s, k) if lam[1] == k else lam
    if h in ('v','fv','fb'): return lam
    if h in BIND: return (h, beta(lam[1], s, k+1))
    return (h,)+tuple(beta(x, s, k) for x in lam[1:])
def close(t, kind, name, d=0):
    "turn the free variable into index d"
    h = t[0]
    if h == 'v': return ('b', d) if kind == 'n' and t[1] == name else t
    if h == 'fv': return ('fb', d) if kind == 'f' and t[1] == name else t
    if h in ('b','fb'): return t
    if h in BIND: return (h, close(t[1], kind, name, d+1))
    return (h,)+tuple(close(s, kind, name, d) for s in t[1:])
def free(t, kind, name):
    if t[0] in ('v','fv'): return t == (('v' if kind == 'n' else 'fv'), name)
    if t[0] in ('b','fb'): return False
    return any(free(s, kind, name) for s in t[1:])
def term(t, ctx=()):
    h = t[0]
    if h == 'v': return True
    if h == 'b': return t[1] < len(ctx) and ctx[t[1]] == 'n'
    if h in ARITY: return len(t) == ARITY[h]+1 and all(term(s, ctx) for s in t[1:])
    if h == 'eps': return formula(t[1], ('n',)+ctx)
    if h == 'ap':
        f = t[1]
        ok = f[0] == 'fv' or (f[0] == 'fb' and f[1] < len(ctx) and ctx[f[1]] == 'f') or (f[0] == 'epsf' and formula(f[1], ('f',)+ctx))
        return ok and term(t[2], ctx)
    return False
def formula(A, ctx=()):
    h = A[0]
    if h == '=': return len(A) == 3 and term(A[1], ctx) and term(A[2], ctx)
    if h == '~': return len(A) == 2 and formula(A[1], ctx)
    if h in ('&','|','>','<>'): return len(A) == 3 and formula(A[1], ctx) and formula(A[2], ctx)
    if h in ('alln','allf','exn','exf'): return formula(A[1], (BIND[h],)+ctx)
    return False
class Refused(Exception): pass
def need(c, why):
    if not c: raise Refused(why)
_key = object()
class Thm:
    __slots__ = ('hyps','c','ax')
    def __init__(self, key, rule, hyps, c, ax):
        need(key is _key, 'only the rules make theorems'); need(formula(c), 'not a formula')
        object.__setattr__(self,'hyps',frozenset(hyps)); object.__setattr__(self,'c',c); object.__setattr__(self,'ax',frozenset(ax))
        STEPS[rule] = STEPS.get(rule, 0)+1
    def __setattr__(self, *a): raise Refused('a theorem cannot be altered')
def _u(ths): return frozenset().union(*[t.hyps for t in ths]), frozenset().union(*[t.ax for t in ths])
# --- logic
def hyp(A): return Thm(_key,'assume',[A],A,[])
def impI(A, th): need(formula(A),'formula'); return Thm(_key,'discharge',th.hyps-{A},('>',A,th.c),th.ax)
def mp(i, a): need(i.c[0]=='>' and i.c[1]==a.c,'detachment'); return Thm(_key,'detach',i.hyps|a.hyps,i.c[2],i.ax|a.ax)
def _atoms(A, s):
    if A[0] in ('~','&','|','>','<>'):
        for x in A[1:]: _atoms(x, s)
    else: s.setdefault(A, len(s))
def _ev(A, s, v):
    h = A[0]
    if h == '~': return not _ev(A[1],s,v)
    if h == '&': return _ev(A[1],s,v) and _ev(A[2],s,v)
    if h == '|': return _ev(A[1],s,v) or _ev(A[2],s,v)
    if h == '>': return (not _ev(A[1],s,v)) or _ev(A[2],s,v)
    if h == '<>': return _ev(A[1],s,v) == _ev(A[2],s,v)
    return v[s[A]]
def taut(goal, *ths):
    s = {}; need(formula(goal),'formula')
    for x in [goal]+[t.c for t in ths]: _atoms(x, s)
    need(len(s) <= 14, 'too many atoms')
    for v in itertools.product((False,True), repeat=len(s)):
        if not _ev(goal,s,v) and all(_ev(t.c,s,v) for t in ths): raise Refused('not a truth-table consequence')
    h, a = _u(ths); return Thm(_key,'truth table',h,goal,a)
def allI(kind, name, th):
    need(not any(free(h,kind,name) for h in th.hyps),'variable free in a hypothesis')
    return Thm(_key,'generalise',th.hyps,('all'+kind,close(th.c,kind,name)),th.ax)
def _arg(kind, val): need(term(val) if kind=='n' else term(val,('n',)),'argument')
def allE(th, val):
    need(th.c[0] in ('alln','allf'),'no universal'); k = BIND[th.c[0]]; _arg(k,val)
    return Thm(_key,'instance',th.hyps,inst(th.c[1],k,val),th.ax)
def exI(goal, val, th):
    need(goal[0] in ('exn','exf') and formula(goal),'no existential'); k = BIND[goal[0]]; _arg(k,val)
    need(inst(goal[1],k,val)==th.c,'instance does not match'); return Thm(_key,'exist. intro',th.hyps,goal,th.ax)
def exE(ex, name, th):
    need(ex.c[0] in ('exn','exf'),'no existential'); k = BIND[ex.c[0]]
    A = inst(ex.c[1],k,('v',name) if k=='n' else ('ap',('fv',name),('b',0)))
    rest = th.hyps-{A}
    need(not any(free(h,k,name) for h in rest|{th.c,ex.c}),'variable free')
    return Thm(_key,'exist. elim',ex.hyps|rest,th.c,ex.ax|th.ax)
def refl(t): need(term(t),'term'); return Thm(_key,'equality',[],('=',t,t),[])
def leib(eq, body, th):
    "from s=t and A(s): A(t); body is A with the open place 0"
    need(eq.c[0]=='=' and formula(body,('n',)),'form'); need(inst(body,'n',eq.c[1])==th.c,'A(s)')
    return Thm(_key,'equality',eq.hyps|th.hyps,inst(body,'n',eq.c[2]),eq.ax|th.ax)
# --- axioms
Z = ('0',)
def S(t): return ('S',t)
def LE(s, t):
    "page 37: every h that is 0 at s and hands 0 on to the successor is 0 at t"
    s, t = lift(s,1), lift(t,1); f = ('fb',0); g = ('fb',1); x = ('b',0)
    return ('allf',('>',('&',('=',('ap',f,s),Z),('alln',('>',('=',('ap',g,x),Z),('=',('ap',g,S(x)),Z)))),('=',('ap',f,t),Z)))
def _ax(name, A): return Thm(_key,'axiom '+name,[],A,[name])
def ax_succ0(t): return _ax("a'/=0",('~',('=',S(t),Z)))
def ax_inj(s,t): return _ax("a'=b'->a=b",('>',('=',S(s),S(t)),('=',s,t)))
def ax_eps(body,t): need(formula(body,('n',)),'form'); _arg('n',t); return _ax('098 r03',('>',inst(body,'n',t),inst(body,'n',('eps',body))))
def ax_least(body,t): need(formula(body,('n',)),'form'); _arg('n',t); return _ax('098 r04',('>',inst(body,'n',t),LE(('eps',body),t)))
def ax_epsf(body,lam): need(formula(body,('f',)),'form'); _arg('f',lam); return _ax('100 r01',('>',inst(body,'f',lam),inst(body,'f',('ap',('epsf',body),('b',0)))))
def ax_phi1(a,b,u,v): return _ax('101 r10',('>',('=',a,b),('=',('phi',a,b,u,v),u)))
def ax_phi2(a,b,u,v): return _ax('101 r11',('>',('~',('=',a,b)),('=',('phi',a,b,u,v),v)))
def ax_ind(body,t):
    need(ALLOW_INDUCTION,'no induction in this system'); need(formula(body,('n',)),'form'); _arg('n',t)
    x = ('v','#i'); need(not free(body,'n','#i'),'variable')
    st = ('alln',close(('>',inst(body,'n',x),inst(body,'n',S(x))),'n','#i'))
    return _ax('induction',('>',('&',inst(body,'n',Z),st),inst(body,'n',t)))
