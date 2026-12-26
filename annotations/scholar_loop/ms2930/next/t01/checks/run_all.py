import os, sys, itertools
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U=os.path.join(R,'units','c29')
sys.path.insert(0,os.path.join(U,'checks')); sys.path.insert(0,os.path.join(U,'tools'))
import so
from PIL import Image
ok=True
def K(n,b,t):
    print(f"K{n:02d} {'PASS' if b else 'FAIL'} {t}")
# ---- brackets: the row as text, insertion r20 in its place; < > stand for the curly ones
core="&(x)(Ey)Y(x,y)&(Ex)<(y)~Y(y,x)&(Z)[Z(x)&(u)(v)(Z(u)&Y(u,v)->Z(v))->(w)Z(w)]"
withb="(EY)(U(Y)"+core; without="(EY)U(Y)"+core
P={')':'(',']':'[','>':'<'}
def st(s):
    k=[]; s=s.replace('->','')
    for c in s:
        if c in '([<': k.append(c)
        elif c in P:
            if not k or k.pop()!=P[c]: return None
    return ''.join(k)
def comps(s): return [''.join(t) for n in range(4) for t in itertools.product(')]>',repeat=n) if st(s+''.join(t))=='']
K(1,st(withb)=='(<' and comps(withb)==['>)'],"with the bracket after (EY): only }) completes the row (all endings of up to 3 signs)")
K(2,st(without)=='<' and comps(without)==['>'],"bracket after (EY) taken as cancelled: only } completes it")
K(3,st(withb+'>')=='(',"row read with }: exactly the bracket of (EY) stays open")
# ---- parse the page notation to a tree; ')' of (EY) may be missing at the very end
def tree(s):
    i=0
    def peek(): return s[i] if i<len(s) else ''
    def imp():
        nonlocal i
        a=conj()
        if s.startswith('->',i): i+=2; return ('imp',a,imp())
        return a
    def conj():
        nonlocal i
        a=un()
        while peek()=='&': i+=1; a=('and',a,un())
        return a
    def un():
        nonlocal i
        c=peek()
        if c=='~': i+=1; return ('not',un())
        if c in '([<':
            j=s.index(')',i) if c=='(' else 0
            q=s[i+1:j] if c=='(' else ''
            if q and (len(q)==1 or (len(q)==2 and q[0]=='E')): i=j+1; return ('ex' if len(q)==2 else 'all',q[-1],un())
            i+=1; f=imp()
            if i==len(s): return f            # unclosed at the end: scope runs to the end
            assert P[peek()]==c; i+=1; return f
        j=s.index(')',i); f=('at',s[i:j+1]); i=j+1; return f
    f=imp(); assert i==len(s); return f
T=[tree(withb+e) for e in ('','>','>)')]
K(4,T[0]==T[1]==T[2],"tree of the formula is the same with ], with ]} and with ]})")
# ---- the formula
UE="(all x. all y. all z. (Y(x,y) & Y(x,z) -> y = z)) & (all x. all y. all z. (Y(y,x) & Y(z,x) -> y = z))"
TOT="(all x. ex y. Y(x,y))"
def ind(a): return f"(all Z. (Z({a}) & (all u. all v. (Z(u) & Y(u,v) -> Z(v))) -> all w. Z(w)))"
F=f"ex Y. ({UE} & {TOT} & ex x. ((all y. ~Y(y,x)) & {ind('x')}))"
K(5,so.model(F,3) is None,"formula of p. 121: no model with 1 to 3 things (general proof in answer.md)")
# general finite reason: a one-one map of a finite set into itself leaves nothing out
K(6,all(set(f)==set(range(n)) for n in range(1,7) for f in itertools.product(range(n),repeat=n) if len(set(f))==n),
    "one-one map of n things into themselves: every thing has a predecessor (all maps, n up to 6)")
K(7,so.counter(f"(all y. ~Y(y,a)) & {ind('b')} -> a = b",3) is None,"first thing = start of the induction, no countermodel up to 3 (proof in answer.md)")
# ---- the ink on the back: photograph of p. 122, right end of r22 seen through, x counted from the sheet's edge
p=Image.open(os.path.join(U,'page122','overview.jpg')).convert('L')
def dark(x,y,r=9,d=5):
    v=sorted(p.getpixel((a,b)) for a in range(max(2,x-r),x+r+1) for b in range(y-r,min(1964,y+r)+1))
    return p.getpixel((x,y))<v[int(len(v)*.7)]-d
rows=range(1866,1956)
def share(x0,x1,r=rows): return sum(any(dark(x,y) for x in range(x0,x1)) for y in r)/len(r)
a=share(12,33); b=share(3,10); c=share(12,33,range(1766,1856))
K(8,a>.8 and b<.1 and c<.4,f"seen through on p. 122: ink over {a:.0%} of the height at 12-32 px from the edge, {b:.0%} at 3-9 px; empty paper above {c:.0%}")
