from lib import *
from lib import _f
C=[]   # (page, place, function)
def claim(page,place):
    def d(f): C.append((page,place,f)); return f
    return d
def T(b,msg): return bool(b),msg
nn="~~A"; n3="~~~A"
# ---------------------------------------------------------------- page 26
R05="B -> (A -> B)"; R07=CONTRA; R09="B -> (~B -> ~A)"; R10="A -> (~A -> ~~A)"; R12="(~A -> ~~A) -> ~~A"; R14="A -> ~~A"
@claim("page026","r02.1")
def a():
    s="(A -> ~A) -> ~A)"; r="("+s
    return T(ok(s),f"as read the brackets do not balance; with '(' in front it parses and is a tautology: {ok(r) and taut(r)}")
@claim("page026","r01-r14")
def a():
    return T(chain(R05,R07,R09) and inst(R10,R09) and inst("("+R12+")",REDUCT) and chain(R10,R12,R14) and inst(R05,I1),"A -> nn A derived from r05, contraposition, (A -> nA) -> nA, chain rule")
@claim("page026","r05.2-r07.2")
def a(): return T(chain("A -> B","B -> C","A -> C"),"rule reduced to I 4 and two detachments")
@claim("page026","r05-r09")
def a(): return T(chain(R05,R07,R09),"r09 = chain(r05, r07)")
@claim("page026","r10.1")
def a(): return T(eq(subst(R09,{"B":"A","A":"~A"}),R10),"r10 = r09 with A for B, nA for A")
@claim("page026","r12.1")
def a():
    s="~A -> ~~A) -> ~~A"
    return T(ok(s),f"as read unbalanced; with '(' it is r02 with nA for A: {eq(subst(REDUCT,{'A':'~A'}),'('+s)}")
@claim("page026","r14.1")
def a(): return T(chain(R10,R12,R14),"r14 = chain(r10, r12 with its bracket)")
S16="(~A -> ~B) -> (B -> A)"; S17="~B -> (B -> A)"; S19="~~A -> (~A -> ~~~A)"; S20="(~A -> ~~~A) -> (~~A -> A)"
S22="~~A -> (~~A -> A)"; S23="(~~A -> (~~A -> A)) -> (~~A -> A)"; S25="~~A -> A"; S26="~~~A -> ~A"; S27="(~~~A -> ~A) -> (A -> ~~A)"
S29="A -> ~~A"; S30="(A -> B) -> (~~A -> ~~B)"; S31="(~~A -> ~~B) -> (~B -> ~A)"; S33=CONTRA
@claim("page026","r16.2")
def a(): return T(taut(S16),"truth table")
@claim("page026","r17.5")
def a(): return T(inst("~B -> (~A -> ~B)",I1) and chain("~B -> (~A -> ~B)",S16,S17),"I 1 instance chained with r16")
@claim("page026","r19.4")
def a(): return T(eq(subst(S17,{"B":"~A","A":"~~~A"}),S19),"r19 = r17 with nA for B, nnnA for A")
@claim("page026","r20.1")
def a(): return T(eq(subst(S16,{"B":"~~A"}),S20),"r20 = r16 with nnA for B")
@claim("page026","r22.1")
def a(): return T(chain(S19,S20,S22),"r22 = chain(r19, r20)")
@claim("page026","r23.1")
def a(): return T(inst(S23,I2),"instance of the second formula of I")
@claim("page026","r25.1")
def a(): return T(mp(S22,S23,S25),"detachment r22, r23")
@claim("page026","r26.4")
def a(): return T(eq(subst(S25,{"A":"~A"}),S26),"r26 = r25 with nA for A")
@claim("page026","r27.1")
def a(): return T(eq(subst(S16,{"A":"~~A","B":"A"}),S27),"r27 = r16 with nnA for A, A for B")
@claim("page026","r29.1")
def a(): return T(mp(S26,S27,S29),"detachment r26, r27")
@claim("page026","r30")
def a():
    x="(A -> B) -> (~~A -> B)"; y="(~~A -> B) -> (~~A -> ~~B)"
    uses4=inst(imp(S25,x),I4) and under(subst(S29,{"A":"B"}),y) and chain(x,y,S30)
    return T(uses4 and swap(I4,PRE),"r25 and r29 into the two orders of I 4, chained: r30; of I 1-3 only I 3 is used, to change the order")
@claim("page026","r31.1")
def a(): return T(eq(subst(S16,{"A":"~A","B":"~B"}),S31),"r31 = r16 with nA, nB for A, B")
@claim("page026","r33.1")
def a(): return T(chain(S30,S31,S33),"r33 = chain(r30, r31): contraposition")
# ---------------------------------------------------------------- page 27
P3="~A -> (A -> ~B)"; P4="(A -> ~A) -> (A -> (A -> ~B))"; P5read="(A -> (A -> B)) -> (A -> ~B)"; P5="(A -> (A -> ~B)) -> (A -> ~B)"
P6="(A -> ~A) -> (A -> ~B)"; P8="(A -> ~B) -> (~~B -> ~A)"; P9="(A -> ~A) -> (~~B -> ~A)"
P10="(~~B -> ~A) -> ((B -> ~~B) -> (B -> ~A))"; P12="(A -> ~A) -> ((B -> ~~B) -> (B -> ~A))"; P14="(A -> ~A) -> (B -> ~A)"
P16="~~B -> ((A -> ~A) -> ~A)"; P17="B -> ~~B"; P19="B -> ((A -> ~A) -> ~A)"
@claim("page027","r01-r20")
def a():
    K=subst(P19,{"B":"A -> ~~A"})
    g=[swap(subst(R09,{"B":"A","A":"B"}),P3),under(P3,P4),inst(P5,I2),chain(P4,P5,P6),inst(P8,CONTRA),chain(P6,P8,P9),swap(P9,P16),chain(P17,P16,P19),mp("A -> ~~A",K,REDUCT)]
    bad=inst(P5read,I2) and chain(P4,P5read,P6)
    return T(all(g) and bad,f"with r05 as read the steps to r05 and r06 fail; with nB in r05 all {len(g)} steps go through: {all(g)}")
@claim("page027","r03.1")
def a(): return T(swap(subst(R09,{"B":"A","A":"B"}),P3),"page 26 r09 renamed and permuted by I 3")
@claim("page027","r04.1")
def a(): return T(under(P3,P4),"r03 with A put before both sides (I 4 permuted)")
@claim("page027","r05.1")
def a():
    n=[]
    pos=[(x,y,z,w,v) for x,y,z,w,v in itertools.product(["A","~A","B","~B"],repeat=5) if sum(p!=q for p,q in zip((x,y,z,w,v),("A","A","B","A","~B")))==1]
    for x,y,z,w,v in pos:
        f=f"({x} -> ({y} -> {z})) -> ({w} -> {v})"
        if inst(f,I2) and chain(P4,f,P6): n.append(f)
    return T(inst(P5read,I2) and taut(P5read),f"not an instance of I 2, not a tautology ({counter(P5read)}); single-letter repairs that give r06 from r04: {n}")
@claim("page027","r06.1")
def a(): return T(chain(P4,P5read,P6),f"with r05 as read the chain rule does not apply; r06 = chain(r04, r05 with nB): {chain(P4,P5,P6)}")
@claim("page027","r08.1")
def a(): return T(inst(P8,CONTRA),"instance of contraposition")
@claim("page027","r09.1")
def a(): return T(chain(P6,P8,P9),"r09 = chain(r06, r08)")
@claim("page027","r10.1")
def a(): return T(inst(P10,PRE),f"instance of (B->C)->((A->B)->(A->C)); of the other order (A->B)->((B->C)->(A->C)): {inst(P10,I4)}; the orders pass into each other by I 3: {swap(I4,PRE) and swap(PRE,I4)}")
@claim("page027","r12.1")
def a(): return T(chain(P9,P10,P12),"r12 = chain(r09, r10)")
@claim("page027","r14.1")
def a():
    m="(B -> ~~B) -> ((A -> ~A) -> (B -> ~A))"
    return T(swap(P12,m) and mp(P17,m,P14),"r12 permuted by I 3, B -> nnB detached")
@claim("page027","r15-r16")
def a(): return T(swap(P9,P16),f"r16 from r09 by I 3 and one detachment; by I 1, I 2 or I 4: {[inst(imp(P9,P16),x) for x in (I1,I2,I4)]}")
@claim("page027","r17-r19")
def a(): return T(ren(P17,"A -> ~~A") and chain(P17,P16,P19),"r19 = chain(r17, r16); r17 is A -> nnA renamed")
@claim("page027","r20")
def a():
    K=subst(P19,{"B":"A -> ~~A"}); return T(mp("A -> ~~A",K,REDUCT),"r19 with (A -> nnA) for B, then detachment gives (A -> nA) -> nA")
# ---------------------------------------------------------------- page 28
II1="A & B -> A"; II2="A & B -> B"; II3="(A -> B) -> ((A -> C) -> (A -> B & C))"
III1="A -> A | B"; III2="B -> A | B"; III3="(B -> A) -> ((C -> A) -> (B | C -> A))"
ADJ="A -> (B -> A & B)"
def ii3_from_adj():
    D="B & C"; adj=subst(ADJ,{"A":"B","B":"C"})
    t1=imp("A -> B",f"A -> (C -> {D})"); t2=imp(f"A -> (C -> {D})",f"C -> (A -> {D})")
    t3=imp(f"C -> (A -> {D})",f"(A -> C) -> (A -> (A -> {D}))"); t4=imp(f"(A -> C) -> (A -> (A -> {D}))",f"(A -> C) -> (A -> {D})")
    c1=imp("A -> B",f"C -> (A -> {D})"); c2=imp("A -> B",f"(A -> C) -> (A -> (A -> {D}))")
    return all([under(adj,t1),inst(t2,I3),inst(t3,PRE),under(imp(f"A -> (A -> {D})",f"A -> {D}"),t4),inst(imp(f"A -> (A -> {D})",f"A -> {D}"),I2),chain(t1,t2,c1),chain(c1,t3,c2),chain(c2,t4,II3)])
def const_false_and(f,v):
    """two-valued value with A & B false throughout"""
    f=_f(f); k=f[0]
    if k=="var": return v[f[1]]
    if k=="not": return not const_false_and(f[1],v)
    x,y=const_false_and(f[1],v),const_false_and(f[2],v)
    return {"imp":(not x) or y,"or":x or y,"and":False,"iff":x==y}[k]
def holds_cf(f): return all(const_false_and(f,dict(zip("ABC",v))) for v in itertools.product((True,False),repeat=3))
@claim("page028","r01-r03")
def a():
    rest=[I1,I2,I3,I4,II1,II2,III1,III2,III3,"(A <-> B) -> (A -> B)","(A <-> B) -> (B -> A)","(A -> B) -> ((B -> A) -> (A <-> B))",CONTRA,REDUCT,S25,"A -> (B -> A | B)"]
    lost=all(map(holds_cf,rest)) and not holds_cf(II3)
    return T(not lost,f"with 'or' the third formula of II is lost (A & B always false satisfies all the rest: {lost}); with '&' it is derived from r03 by I: {ii3_from_adj()}")
@claim("page028","r04.6")
def a():
    s="B -> (B -> A)"; z=[]
    for i,x in itertools.product(range(3),("A","B","C")):
        l=["B","B","A"]; l[i]=x; f="%s -> (%s -> %s)"%tuple(l)
        if ren(f,I1): z.append(f)
    return T(taut(s),f"not a tautology: {counter(s)}; single-letter repairs that are a formula of I: {z}")
@claim("page028","r03-r04")
def a():
    m="(B -> A & B) -> (B -> A)"
    return T(under(II1,m) and chain(ADJ,m,I1),"A -> (B -> A) from A -> (B -> A & B) and A & B -> A by I 3, I 4 (with both formulas as the ink has them)")
@claim("page028","r05")
def a():
    def dual(f):
        f=_f(f); k=f[0]
        if k=="var": return f
        if k=="imp": return ("imp",dual(f[2]),dual(f[1]))
        return ({"and":"or","or":"and"}[k],dual(f[1]),dual(f[2]))
    (p,q),(r1,r)=parts(II3),(None,None); r1,r=parts(q)
    d=imp(dual(p),imp(dual(r1),dual(r)))
    p2,q2=parts(ADJ); y,z=parts(q2)
    return T(ren(dual(II1),III1) and ren(dual(II2),III2) and ren(d,III3) and not any(ren(dual(ADJ),x) for x in (III1,III2,III3)),"turning the inner arrows and exchanging & and v carries II 1-3 into III 1-3; r03 goes into none of them")
def strip(f):
    """~X | Y replaced by X -> Y"""
    f=_f(f)
    if f[0]=="var": return f
    if f[0]=="or" and f[1][0]=="not": return ("imp",strip(f[1][1]),strip(f[2]))
    return (f[0],)+tuple(strip(x) for x in f[1:])
W1=strip(subst(III1,{"A":"~A"})); W2=strip(subst(III2,{"A":"~A"})); W3=strip(subst(III3,{"A":"C","B":"~A","C":"B"}))
@claim("page028","r08.1")
def a():
    s="~B -> (A -> B)"; g=[f for f in ("~A -> (A -> B)","B -> (A -> B)","~B -> (B -> B)","~B -> (A -> A)") if eq(f,W1)]
    return T(taut(s) and eq(s,W1),f"not a tautology: {counter(s)}; III 1 gives {show(W1)}; candidate that fits: {g}")
@claim("page028","r09.1")
def a(): return T(eq("B -> (A -> B)",W2),"III 2 with nA for A, then the replacement")
@claim("page028","r10.1")
def a():
    s="(~A -> C) -> ((B -> B) -> ((A -> B) -> C))"; g="(~A -> C) -> ((B -> C) -> ((A -> B) -> C))"
    return T(taut(s) and eq(s,W3),f"not a tautology: {counter(s)}; III 3 gives {show(W3)}; (B -> C) for (B -> B) fits: {eq(g,W3)}")
@claim("page028","r11.1")
def a():
    s="((A -> B) -> C) -> (~A -> C)"; return T(taut(s) and inst(imp(W1,s),I4),"tautology; I 4 applied to r08 (with nA)")
@claim("page028","r12.1")
def a():
    s="((A -> B) -> C) -> (B -> C)"; return T(taut(s) and inst(imp(W2,s),I4),"tautology; I 4 applied to r09")
@claim("page028","r06, r10-r12")
def a():
    SI=["((A -> B) -> C) -> (~A -> C)","((A -> B) -> C) -> (B -> C)","(~A -> C) -> ((B -> C) -> ((A -> B) -> C))"]
    mine=["((A -> B) -> C) -> (~A -> C)","((A -> B) -> C) -> (B -> C)",show(W3)]
    return T(all(eq(x,y) for x,y in zip(SI,mine)) and inst(imp("(A -> B) -> (A -> B)",imp("~A","A -> B")),SI[0]) and inst(imp("(A -> B) -> (A -> B)",imp("B","A -> B")),SI[1]),"r11, r12, r10 (repaired) are the three formulas of S I on page 21; r08, r09 follow from r11, r12 with A -> B for C")
@claim("page028","r14-r16")
def a():
    n=[]
    for t in itertools.product((False,True),repeat=4):
        g=dict(zip(itertools.product((False,True),repeat=2),t)); im=lambda x,y:(not x) or y
        if all(im(a,g[a,b]) and im(b,g[a,b]) for a,b in g) and all(im(im(a,c),im(im(b,c),im(g[a,b],c))) for a,b in g for c in (False,True)): n.append(t)
    return T(n==[(False,True,True,True)],f"truth functions that satisfy the three formulas: {len(n)} of 16, the table of 'or'")
def fold(o1,o2):
    """from A->o2, B->o2 and the third formula for o1:  o1 -> o2"""
    third=imp(imp("A",o2),imp(imp("B",o2),imp(o1,o2)))
    sch="(A -> C) -> ((B -> C) -> (O -> C))"
    return inst(third,sch) and mp(imp("A",o2),third,imp(imp("B",o2),imp(o1,o2))) and mp(imp("B",o2),imp(imp("B",o2),imp(o1,o2)),imp(o1,o2))
@claim("page028","r18.4")
def a(): return T(fold("A | B","O"),"III 3 with A o B for C, detached with r14 and r15")
@claim("page028","r19.1")
def a(): return T(fold("O","A | B"),"r16 with A v B for C, detached with III 1 and III 2")
@claim("page028","r20")
def a():
    o="O"; return T(mp("O",imp("O","A | (A -> B)"),"A | (A -> B)") and taut("A | (A -> B)"),"r19 with A -> B for B, one detachment; the conclusion is a tautology")
@claim("page028","r21-r22")
def a(): return T(fold("O","P") and fold("P","O"),"two connectives O, P with the three formulas each: O -> P and P -> O")
# ---------------------------------------------------------------- page 29   values 0..N stand for 0, 1/N, ..., 1
N=12
def J(a,b): return max(b-a,0)          # r09 with 0 (ink)
def Jread(a,b): return max(b-a,b)      # r09 as transcribed
def val(f,v,j):
    f=_f(f); k=f[0]
    if k=="var": return v[f[1]]
    x,y=val(f[1],v,j),val(f[2],v,j)
    return {"imp":lambda:j(x,y),"and":lambda:max(x,y),"or":lambda:min(x,y),"iff":lambda:abs(x-y)}[k]()
def zero(f,j,n=N):
    names=sorted(atoms(_f(f)))
    for t in itertools.product(range(n+1),repeat=len(names)):
        if val(f,dict(zip(names,t)),j)!=0: return False
    return True
IV=["(A <-> B) -> (A -> B)","(A <-> B) -> (B -> A)","(A -> B) -> ((B -> A) -> (A <-> B))"]
OTHERS=[I1,I3,I4,PRE,II1,II2,II3,III1,III2,III3]+IV
@claim("page029","r09.1")
def a():
    alt={"0":J,"B":Jread,"A":lambda a,b:max(b-a,a),"1":lambda a,b:max(b-a,N)}
    good=[k for k,j in alt.items() if all(zero(f,j,6) for f in OTHERS) and all(j(0,b)!=0 for b in range(1,N+1))]
    return T(zero(I1,Jread) and all(zero(f,Jread,6) for f in OTHERS),f"as transcribed the value is always B and I 1 takes the value A; second place of Max for which all formulas used give 0 and detachment is safe: {good}")
@claim("page029","r01-r04, r09-r12")
def a():
    bad=[f for f in OTHERS if not zero(f,J)]
    return T(not bad and val(I2,{"A":6,"B":12},J)==6,f"no countermodel among values k/{N} for the {len(OTHERS)} other formulas of I-IV; the formula of r02 takes 1/2 at A = 1/2, B = 1")
@claim("page029","r08")
def a(): return T(all(b==0 for b in range(N+1) if J(0,b)==0),"A = 0 and A -> B = 0 force B = 0: detachment keeps the value 0")
@claim("page029","r15.2")
def a(): return T(zero(I1,J),f"value 0 at all k/{N}; with r09 as transcribed: {zero(I1,Jread)}")
@claim("page029","r13-r17")
def a(): return T(all(J(a,J(b,a))==max((a-b)-a,0-a,0)==0 for a in range(N+1) for b in range(N+1)),"A -> (B -> A) = Max((A-B)-A, 0-A, 0) = 0")
@claim("page029","r18.1")
def a(): return T(zero(I4,J),f"no countermodel at k/{N} (r09 with 0); III 3 = (A->C)->((B->C)->(AvB->C)) also always 0: {zero('(A -> C) -> ((B -> C) -> (A | B -> C))',J)}")
@claim("page029","r19-r20")
def a():
    j=lambda a,b:max(b-a,Q(0)); A,B=Q(1,2),Q(1)
    return T(j(j(A,j(A,B)),j(A,B))==(1-Q(1,2))-((1-Q(1,2))-Q(1,2)),"both sides 1/2 (exact fractions; r09 with 0)")
@claim("page029","r21")
def a(): return T((1-Q(1,2))-((1-Q(1,2))-Q(1,2))==Q(1,2)-0==Q(1,2)!=0,"1/2 - 0 = 1/2")
tr=[(a,b,c) for a in range(N+1) for b in range(N+1) for c in range(N+1)]
@claim("page029","r24.3")
def a(): return T(all((c-a)-(c-b)==b-a for a,b,c in tr),"identity on the grid (linear, so in general)")
@claim("page029","r23-r26")
def a():
    g=True
    for a,b,c in tr:
        v=J(J(b,c),J(a,c))
        case=v==b-a or v==0 or (b>=c>=a and v==c-a)
        g&=case and (v==b-a if c>=b>=a else True) and (v==c-a if b>=c>=a else True)
    return T(g,"the three cases exhaust the grid; C >= B >= A gives B-A, B >= C >= A gives C-A, otherwise 0")
@claim("page029","r26")
def a(): return T(all(J(J(a,b),J(J(b,c),J(a,c)))==0 and (b-a>=c-a if b>=c>=a else True) for a,b,c in tr),"whole expression 0; B-A >= C-A when B >= C")
# ---------------------------------------------------------------- remark, not on the page
def k_from_later_groups():
    F="(B -> A) & A"
    s1=imp(F,"B -> A"); s2=imp("B",imp(F,"A")); s3=imp(imp(F,"A"),imp("A -> A",imp(f"({F}) | A","A")))
    s4=imp("B",imp("A -> A",imp(f"({F}) | A","A"))); s5=imp("A -> A",imp("B",imp(f"({F}) | A","A"))); s6=imp("B",imp(f"({F}) | A","A"))
    s7=imp(f"({F}) | A",I1.split("->",1)[1]); s8=imp("A",f"({F}) | A")
    return all([chain("A -> ~~A","~~A -> A","A -> A"),inst(s1,II1),swap(s1,s2),inst(s3,III3),chain(s2,s3,s4),swap(s4,s5),mp("A -> A",s5,s6),swap(s6,s7),inst(s8,III2),chain(s8,s7,I1)])
