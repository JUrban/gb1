"""Referee's own checks (independent of proof/checks). Exact integer/rational arithmetic on small grids."""
import itertools as I
from fractions import Fraction as F
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cr2(a,b): return a[0]*b[1]-a[1]*b[0]
def cr(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sg(x): return (x>0)-(x<0)
G=list(I.product(range(4),repeat=2))
def ang(o,a,b):
    u,w=sub(a,o),sub(b,o); k=dot(u,w); return (sg(k),F(k*k,dot(u,u)*dot(w,w)))
TRI=[t for t in I.permutations(G,3) if cr2(sub(t[1],t[0]),sub(t[2],t[0]))]
def J01():
    "III5 (with III1-2 data): all ordered triangles of the 4x4 grid: AB, AC, angle A determine BC, angle B, angle C"
    d={}
    for a,b,c in TRI:
        k=(dot(sub(b,a),sub(b,a)),dot(sub(c,a),sub(c,a)),ang(a,b,c))
        v=(dot(sub(c,b),sub(c,b)),ang(b,a,c),ang(c,a,b))
        if d.setdefault(k,v)!=v: return False
    return len(d)>50
def J02():
    "III4 uniqueness: integer directions in [-4,4]^2, each ray and side: equal angle number on one side means one ray"
    D=[v for v in I.product(range(-4,5),repeat=2) if v!=(0,0)]
    for e in D:
        for side in (1,-1):
            seen={}
            for w in D:
                if sg(cr2(e,w))!=side: continue
                k=ang((0,0),e,w); x=seen.setdefault(k,w)
                if cr2(x,w) or dot(x,w)<=0: return False
    return True
def J03():
    "III3: collinear grid triples with B between A and C: sqrt|AB|+sqrt|BC|=sqrt|AC| (squared form)"
    n=0
    for a,b,c in I.permutations(G,3):
        u,v=sub(b,a),sub(c,b)
        if cr2(u,v) or dot(u,v)<=0: continue
        p,q,r=dot(u,u),dot(v,v),dot(sub(c,a),sub(c,a)); n+=1
        if not (r-p-q>0 and (r-p-q)**2==4*p*q): return False
    return n>0
def J04():
    "II4 and the use of Pasch in V2(b): triangles of the 3x3 grid, D midpoint of AB, P grid: line PD, not AB and not through C, meets open AC or BC"
    H=list(I.product(range(3),repeat=2)); n=0
    for a,b,c in I.permutations(H,3):
        if not cr2(sub(b,a),sub(c,a)): continue
        A,B,C=[(2*x,2*y) for x,y in (a,b,c)]; D=(a[0]+b[0],a[1]+b[1])
        for p in H:
            u=sub((2*p[0],2*p[1]),D)
            if u==(0,0): continue
            fa,fb,fc=(cr2(u,sub(X,D)) for X in (A,B,C))
            if fa==0 or fc==0: continue
            n+=1
            if not (fa*fc<0 or fb*fc<0) or fa*fb>=0: return False
    return n>0
def J05():
    "I5-I7 and V2(c): tetrahedron 0,2e1,2e2,2e3; P in [-2,2]^3 off line AB: PAB meets ACD in a line through A on which lies a point E not on AB"
    A=(0,0,0); B,C,D=(2,0,0),(0,2,0),(0,0,2); n=cr(C,D)
    for P in I.product(range(-2,3),repeat=3):
        m=cr(B,P)
        if m==A: continue
        E=cr(m,n)
        if E==A or dot(E,m) or dot(E,n) or cr(B,E)==A or dot(B,n)==0: return False
    return True
def J06():
    "V2(d): every plane normal in {-1,0,1}^3, Q=0, R off pi: two planes through QR cut pi in points E,F with Q,E,F non-collinear"
    V=[v for v in I.product((-1,0,1),repeat=3) if any(v)]; k=0
    for p in V:
        for R in V:
            if dot(p,R)==0: continue
            N=[x for x in (cr(R,v) for v in V) if any(x)]
            for a,b in I.combinations(N,2):
                if not any(cr(a,b)): continue
                E,Fv=cr(p,a),cr(p,b); k+=1
                if not any(cr(E,Fv)): return False
    return k>0
def J07():
    "III4 in space: planes through a ray of direction e (entries -1,0,1), integer directions of the plane, each side: equal angle number means one ray"
    V=[v for v in I.product((-1,0,1),repeat=3) if any(v)]; n=0
    W=[v for v in I.product(range(-2,3),repeat=3) if any(v)]
    for e in V:
        for m in V:
            if dot(e,m): continue
            f=cr(m,e); seen={}
            for w in W:
                if dot(w,m) or dot(w,f)<=0: continue
                x=seen.setdefault(ang((0,0,0),e,w),w); n+=1
                if any(cr(x,w)) or dot(x,w)<=0: return False
    return n>0
def J08():
    "IV: 4x4 grid, every line a and point P off it: among grid directions through P exactly one line misses a"
    D={(x,y) for x in range(-3,4) for y in range(-3,4) if x>0 or (x==0 and y>0)}
    prim=[d for d in D if not any(e!=d and cr2(d,e)==0 and abs(e[0])+abs(e[1])<abs(d[0])+abs(d[1]) for e in D)]
    for a,b in I.combinations(G,2):
        u=sub(b,a)
        for P in G:
            if cr2(u,sub(P,a))==0: continue
            miss=[d for d in prim if cr2(d,u)==0]   # other directions meet a (Cramer), checked below
            for d in prim:
                if cr2(d,u):
                    t=F(cr2(sub(a,P),u),cr2(d,u)); X=(P[0]+t*d[0],P[1]+t*d[1])
                    if cr2(u,sub(X,a))!=0: return False
            if len(miss)!=1: return False
    return True
for f in (J01,J02,J03,J04,J05,J06,J07,J08):
    try: ok=f()
    except Exception as e: ok=False
    print(f.__name__,"PASS" if ok else "FAIL",f.__doc__)
