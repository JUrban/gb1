"""Derivation of r30 from I 1, I 2, I 4 and N alone.  Proof terms are only the way of writing the proof down: they are unfolded
into lines, and `check` accepts a line only as an instance of one of the four axioms or by detachment from two earlier lines."""
import itertools
V=lambda x:x
def imp(a,b): return ("imp",a,b)
def no(a): return ("no",a)
AX={"I1":imp("A",imp("B","A")),"I2":imp(imp("A",imp("A","B")),imp("A","B")),
    "I4":imp(imp("B","C"),imp(imp("A","B"),imp("A","C"))),"N":imp(imp(no("A"),no("B")),imp("B","A"))}
def ap(f,*xs):
    for x in xs: f=("@",f,x)
    return f
K,W,B,N="I1","I2","I4","N"
def chain(p,q): return ap(B,q,p)              # a->b, b->c gives a->c
exf=chain(K,N)                                # ~b -> (b -> a)                r17
dne=ap(W,chain(exf,N))                        # ~~a -> a                      r25
dni=ap(N,dne)                                 # a -> ~~a                      r29
def contr(p): return ap(N,chain(chain(dne,p),dni))   # a->b gives ~b->~a
h1=ap(B,K)                                    # (p->x) -> (p -> (c->x))
h2=contr(h1)
h5=chain(chain(h2,exf),K)                     # ~e -> e
def clavius(p):                               # ~e->e gives e
    return ap(N,ap(W,chain(chain(p,dni),exf)),K)
assertion=clavius(h5)                         # p -> ((p->x)->x)
drop=ap(assertion,dne)                        # ((~~A->A)->x) -> x
suffix=chain(B,drop)                          # (A->B) -> (~~A->B)
r30=chain(suffix,ap(B,dni))                   # (A->B) -> (~~A->~~B)
r33=chain(r30,N)
T,b=assertion,B
I3=ap(b,ap(T,ap(b,b,T)),ap(b,b,T))            # Church: C = B(T(BBT))(BBT)
def unfold(term,target):
    """list of (formula, reason); the target's letters are kept"""
    cnt=itertools.count(); s={}
    def fresh(f,m): return m.setdefault(f,f"?{next(cnt)}") if isinstance(f,str) else (f[0],)+tuple(fresh(x,m) for x in f[1:])
    def w(f):
        while isinstance(f,str) and f in s: f=s[f]
        return f
    def full(f):
        f=w(f); return f if isinstance(f,str) else (f[0],)+tuple(full(x) for x in f[1:])
    def occ(v,f):
        f=w(f); return f==v if isinstance(f,str) else any(occ(v,x) for x in f[1:])
    def uni(a,b):
        a,b=w(a),w(b)
        if a==b: return
        if isinstance(a,str) and a[0]=="?":
            assert not occ(a,b); s[a]=b; return
        if isinstance(b,str) and b[0]=="?": return uni(b,a)
        assert not isinstance(a,str) and not isinstance(b,str) and a[0]==b[0],"no unifier"
        for x,y in zip(a[1:],b[1:]): uni(x,y)
    lines=[]
    def go(t):
        if isinstance(t,str): lines.append((fresh(AX[t],{}),t)); return len(lines)-1
        f,a=go(t[1]),go(t[2]); r=f"?{next(cnt)}"; uni(lines[f][0],imp(lines[a][0],r)); lines.append((r,(a,f))); return len(lines)-1
    uni(lines[go(term)][0],target)
    def ground(f): return ("A" if f[0]=="?" else f) if isinstance(f,str) else (f[0],)+tuple(ground(x) for x in f[1:])
    out=[]; new={}; idx=[]
    for f,why in lines:                       # equal formulas once only
        f=ground(full(f))
        if f not in new:
            out.append((f,why if isinstance(why,str) else (idx[why[0]],idx[why[1]]))); new[f]=len(out)-1
        idx.append(new[f])
    return out[:new[target]+1]
def inst(f,p,m):
    if isinstance(p,str): return m.setdefault(p,f)==f
    return not isinstance(f,str) and f[0]==p[0] and all(inst(x,y,m) for x,y in zip(f[1:],p[1:]))
def check(lines,target,allowed):
    used=set()
    for n,(f,why) in enumerate(lines):
        if isinstance(why,str):
            if why not in allowed or not inst(f,AX[why],{}): return False,used
            used.add(why)
        else:
            a,i=why
            if not(a<n and i<n and lines[i][0]==imp(lines[a][0],f)): return False,used
    return lines[-1][0]==target,used
def show(f): return f if isinstance(f,str) else "~"+show(f[1]) if f[0]=="no" else "("+show(f[1])+" -> "+show(f[2])+")"
