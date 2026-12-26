import os,re
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D={2:'c01/page002',3:'c01/page003',4:'c01/page004',5:'c02/page005'}
def text(p): return open(f'{T}/units/{D[p]}/text.md',encoding='utf8').read()
def rows(p):
    return {m[1]:dict(re.findall(r'(\d+):(\S+)',m[2])) for m in re.finditer(r'^(r\d\d) \| T \| (.*)$',text(p),re.M)}
R={p:rows(p) for p in D}
n=0
def K(ok,s):
    global n; n+=1; print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {s}")
def ink(p,box,thr=0.45):
    im=Image.open(f'{T}/units/{D[p]}/overview.jpg').convert('L').crop(box); a,b=im.getextrema()
    w,h=im.size; px=im.load()
    pts={(x,y) for x in range(w) for y in range(h) if px[x,y]<a+thr*(b-a)}
    best=set()                      # largest connected piece = the sign itself
    while pts:
        st=[pts.pop()]; c=set(st)
        while st:
            x,y=st.pop()
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    q=(x+dx,y+dy)
                    if q in pts: pts.remove(q); c.add(q); st.append(q)
        if len(c)>len(best): best=c
    return best
def tail(p,box,th):                  # width right of the first peak of the upstroke / whole width
    s=ink(p,box,th); top=min(y for x,y in s); x0=min(x for x,y in s); x1=max(x for x,y in s)
    px=min(x for x,y in s if y<=top+1); return (x1-px)/(x1-x0)
marks=[(p,r,k) for p in D for r in sorted(R[p]) for k,v in R[p][r].items() if re.fullmatch(r'\d\.?\)',v)]
K([(p,r) for p,r,_ in marks]==[(2,'r05'),(3,'r09'),(4,'r14'),(5,'r08')],'numbered marks on pp. 2-5: 1), 2.), 3) and once more 3); no 4)')
K(R[5]['r07']=={'1':'S.','2':'4'} and R[5]['r08']['1']=='Nun' and R[5]['r08']['2']=='3)','p. 5: "Nun 3)" stands with the page reference "S. 4", and 3) is on p. 4')
for th in (0.6,0.7):                # below 0.6 the thin strokes break into pieces
    t=[tail(4,(188,1284,315,1370),th),tail(3,(150,1625,280,1700),th),tail(3,(655,1735,790,1810),th)]
    K(t[0]<0.2 and min(t[1:])>0.25,f'threshold {th}: part of the outline after its peak: r14.2 {t[0]:.2f}; "weitere" {t[1]:.2f}, "weiteren" {t[2]:.2f} (p. 3): r14.2 has no wave')
def shape(p,box,th):                # sign scaled to height 1, width kept in proportion, centred
    s=ink(p,box,th); ys=[y for x,y in s]; h=max(ys)-min(ys); mx=sum(x for x,y in s)/len(s); my=sum(ys)/len(s)
    return [((x-mx)/h,(y-my)/h) for x,y in s]
def dist(a,b):                      # mean distance to the nearest ink point, both ways
    f=lambda a,b: sum(min((x-u)**2+(y-v)**2 for u,v in b)**.5 for x,y in a)/len(a)
    return (f(a,b)+f(b,a))/2
B={'p3 end':(3,(1285,1855,1345,1956)),'p5 start':(5,(126,60,180,160)),'p4 r19':(4,(335,1866,403,1918)),'p5 r08':(5,(358,700,425,770))}
for th in (0.5,0.6):
    S={k:shape(*v,th) for k,v in B.items()}; N=list(B)
    d={(a,b):dist(S[a],S[b]) for i,a in enumerate(N) for b in N[i+1:]}
    same=[('p3 end','p5 start'),('p4 r19','p5 r08')]; other=[d[k] for k in d if k not in same]
    K(max(d[k] for k in same)<min(other),f'threshold {th}: shape distance of the four signs: p3 end/p5 start {d[same[0]]:.3f}, p4 r19/p5 r08 {d[same[1]]:.3f}; smallest across the pairs {min(other):.3f}')
