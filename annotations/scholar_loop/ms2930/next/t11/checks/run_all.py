import sys, os, itertools, re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[R+"/checks",R+"/tools"]
import proof as p, logic
from proof import imp,no,unfold,check
A,B,C="A","B","C"; nn=lambda x:no(no(x)); FOUR={"I1","I2","I4","N"}; n=[0]; bad=[0]
def K(ok,s): n[0]+=1; bad[0]+=not ok; print(f"K{n[0]:02d} {'PASS' if ok else 'FAIL'} {s}")
G30=imp(imp(A,B),imp(nn(A),nn(B)))
# the page
def conv(f): return f[1] if f[0]=="var" else (("imp" if f[0]=="imp" else "no"),)+tuple(conv(x) for x in f[1:])
page={}
for l in open(R+"/units/c07/page026/text.md",encoding="utf-8"):
    for m in re.finditer(r"(\d+):(\$[^$]*\$)",l):
        s=re.sub(r"^\$\\underline\{(.*)\}\$$",r"$\1$",m.group(2))
        try: t=logic.from_tex(s)
        except Exception: t=None
        if t: page[l[:3]+"."+m.group(1)]=conv(logic.parse(t))
K(page["r16.2"]==p.AX["N"] and page["r25.1"]==imp(nn(A),A) and page["r29.1"]==imp(A,nn(A)) and page["r30.1"]==G30
  and page["r33.1"]==imp(imp(A,B),imp(no(B),no(A))),"the formulas typed here are those of page 26, r16, r25, r29, r30, r33")
# the steps of answer.md
c=imp(A,B); d=imp(c,B); e=imp(A,d); T=imp(nn(A),A)
steps=[("1 r17",p.exf,imp(no(B),imp(B,A))),("2 r25",p.dne,T),("3 r29",p.dni,imp(A,nn(A))),("5 c->e",p.h1,imp(c,e)),
 ("6 ~e->~c",p.h2,imp(no(e),no(c))),("7 ~c->d",p.exf,imp(no(c),d)),("8 d->e",p.K,imp(d,e)),("9 ~e->e",p.h5,imp(no(e),e)),
 ("10 e",p.assertion,e),("11 (T->X)->X",p.drop,imp(imp(T,C),C)),("12 (A->B)->(~~A->B)",p.suffix,imp(imp(A,B),imp(nn(A),B)))]
for nm,t,f in steps:
    ok,u=check(unfold(t,f),f,FOUR); K(ok and "I3" not in u,f"step {nm}: derived from {' '.join(sorted(u))}")
l30=unfold(p.r30,G30); ok,u=check(l30,G30,FOUR); K(ok,f"r30 derived in {len(l30)} lines from {' '.join(sorted(u))}, no I 3")
V1=page["r33.1"]; l=unfold(p.r33,V1); ok,u=check(l,V1,FOUR); K(ok,f"r33 = V 1 derived in {len(l)} lines, no I 3")
I3=imp(imp(A,imp(B,C)),imp(B,imp(A,C))); l=unfold(p.I3,I3); ok,u=check(l,I3,FOUR); K(ok,f"I 3 itself derived in {len(l)} lines from I 1, I 2, I 4, N")
# second checker: tools/logic.py, on the written lines
sh=p.show; S={k:sh(v) for k,v in p.AX.items()}
def second(L): return all((logic.instance_of(sh(f),S[w]) is not None) if isinstance(w,str) else logic.mp(sh(L[w[0]][0]),sh(L[w[1]][0]),sh(f)) for f,w in L)
K(second(l30) and logic.parse(sh(l30[-1][0]))==logic.parse("(A->B)->(~~A->~~B)"),"the lines of r30 accepted one by one by tools/logic.py")
broken=l30[:-1]+[(imp(A,B),l30[-1][1])]; K(not check(broken,imp(A,B),FOUR)[0] and not check(l30,G30,FOUR-{"I2"})[0],"the checker rejects a spoiled last line, and the derivation without I 2")
# tables: what does not suffice
def table(kinds,N,dd,g,t,at):
    Rn=range(N); i=lambda x,y:t[x][y]; D=lambda x:x<dd
    F={"I1":lambda a,b,c:i(a,i(b,a)),"I2":lambda a,b,c:i(i(a,i(a,b)),i(a,b)),"I4":lambda a,b,c:i(i(b,c),i(i(a,b),i(a,c))),
       "N":lambda a,b,c:i(i(g[a],g[b]),i(b,a)),"r25":lambda a,b,c:i(g[g[a]],a),"r29":lambda a,b,c:i(a,g[g[a]])}
    a,b=at
    return (all(D(F[k](*x)) for k in kinds.split() for x in itertools.product(Rn,repeat=3))
      and all(D(b) for a in Rn for b in Rn if D(a) and D(i(a,b))) and not D(i(i(a,b),i(g[g[a]],g[g[b]]))))
K(table("I1 I2 I4 r25 r29",4,2,[3,3,2,0],[[0,1,2,3],[0,1,3,3],[1,0,0,0],[1,1,2,0]],(1,2)),"four values: I 1, I 2, I 4, r25, r29 hold, r30 fails (N is needed again, or I 3)")
K(table("I1 I2 N r25 r29",4,1,[1,0,3,3],[[0,2,1,2],[0,0,0,0],[0,0,0,0],[0,1,0,0]],(2,1)),"four values: I 1, I 2, N, r25, r29 hold, r30 fails (I 4 is needed)")
K(table("I1 I4 N r25 r29",4,2,[2,2,1,3],[[1,0,3,3],[0,1,2,3],[0,1,0,0],[1,1,3,1]],(0,2)),"four values: I 1, I 4, N, r25, r29 hold, r30 fails (I 2 is needed)")
print(f"{n[0]-bad[0]} of {n[0]} pass")
