import os,sys,itertools
import numpy as np
from PIL import Image
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(T)
n=[0]
def K(ok,s): n[0]+=1; print('K%02d %s %s'%(n[0],'PASS' if ok else 'FAIL',s))
rows={}
for l in open('units/c09/page036/text.md',encoding='utf-8'):
    p=l.split(' | ',2)
    if len(p)==3: rows[p[0]]=p[2]
import re
def sent(r,k):
    m=re.findall(r'\$([a-z ]+?) \\to ([a-z])\$',rows[r])[k]; return frozenset(m[0].split()),m[1]
P=[sent('r36',1),sent('r39',0),sent('r39',1)]
def follows(pr,c):
    L=sorted(set().union(*[a|{b} for a,b in pr+[c]]))
    for v in itertools.product((0,1),repeat=len(L)):
        d=dict(zip(L,v)); h=lambda s: not all(d[x] for x in s[0]) or d[s[1]]
        if all(h(s) for s in pr) and not h(c): return False
    return True
A=frozenset('abcd')
K(P==[(A,'t'),(A,'s'),(frozenset('st'),'v')],'p.36 premises over the line are abcd->t, abcd->s, st->v')
K(follows(P,(A,'v')) and sent('r40',0)==(A,'v'),'abcd->v follows (all valuations) and is what r40 writes instead')
K(not follows(P,(A,'r')),'abcd->r does not follow from the three premises (countermodel)')
K((A,'t') in P,'abcd->t would only repeat a premise')
K(sent('r21',0)==(A,'r')==sent('r41',0) and follows([(A,'r'),sent('r42',0),sent('r42',1)],sent('r43',0)),'abcd->r is proved in r21 and is the first premise of the next inference r41-r43')
# measured letters: (x,y) in overview.jpg; band the same for all
O=np.array(Image.open('units/c09/page036/overview.jpg').convert('L'),float)
C=dict(x=(1037,1672))
r=[(572,292),(465,752),(1120,975),(1008,1787)]; t=[(550,440),(488,1158),(508,1215),(1052,1557)]; v=[(1120,1722),(1260,1640),(458,1290),(525,1462)]
def comp(x,y,w=23,hh=30):
    a=O[y-hh:y+hh,x-w:x+w]; m=a<np.median(a)-45
    # largest connected component, 8-neighbour
    seen=np.zeros(m.shape,bool);best=[]
    for i,j in zip(*np.where(m)):
        if seen[i,j]: continue
        st=[(i,j)];seen[i,j]=1;c=[]
        while st:
            p,q=st.pop();c.append((p,q))
            for e in(-1,0,1):
                for f in(-1,0,1):
                    g,h=p+e,q+f
                    if 0<=g<m.shape[0] and 0<=h<m.shape[1] and m[g,h] and not seen[g,h]: seen[g,h]=1;st.append((g,h))
        if len(c)>len(best) and min(p for p,q in c)>1: best=c
    z=np.zeros(m.shape,bool)
    for p,q in best: z[p,q]=1
    return z
def height(z): y=np.where(z.any(1))[0]; return int(y.max()-y.min()+1)
hc=height(comp(*C['x'])); hr=[height(comp(*p)) for p in r]; ht=[height(comp(*p)) for p in t]; hv=[height(comp(*p)) for p in v]
K(max(hr)-6<=hc<=max(hr)+3 and hc<min(ht)-6,'height of cancelled letter %d px; r %s; t %s; v %s'%(hc,hr,ht,hv))
sys.path[:0]=['units/c07/checks']
import common as c
ap=c.ap
t1=ap('III3','o1','o2'); t2=ap('o3','III1','III2')
F=lambda p:c.F(28,p)
K(c.proves(t1,F('r18.4'),'III3 o1 o2')[0],'p.28 r18: AvB -> AoB derived by detachment from III 3 and the first two formulas for o')
K(c.proves(t2,F('r19.1'),'o3 III1 III2')[0],'p.28 r19: AoB -> AvB derived from III 1, III 2 and the third formula for o')
e,_=c.derive(ap('IV3',t1,t2))
K(e[0]=='iff' and e[1][0]=='or' and e[2][0]=='circ' and e[1][1:]==e[2][1:],'p.28 r21: the two connectives are equivalent, whatever word stands at r21.9')
held=[p for p in ('page011','page123') if any(os.path.isdir('units/%s/%s'%(u,p)) for u in os.listdir('units'))]
K(not held,'pages 11 and 123 are not in the folder, so nothing is decided on them')
