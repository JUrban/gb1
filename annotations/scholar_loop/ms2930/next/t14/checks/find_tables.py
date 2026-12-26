"""A small CDCL satisfiability solver and a finder of finite tables for the page-20 list."""
import sys, itertools, time, heapq, random
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../units/c05/checks'))
from base import AX, LIST, LAWS
def solve(nv, clauses, tmax=50, seed=0):
    t0=time.time(); rnd=random.Random(seed)
    val=[0]*(2*nv+2)             # literal index: 2v pos, 2v+1 neg ; val 1 true,-1 false
    lit=lambda x: 2*x if x>0 else -2*x+1
    W=[[] for _ in range(2*nv+2)]; units=[]
    for c in clauses:
        c=[lit(x) for x in set(c)]
        if len(c)==0: return None
        if len(c)==1: units.append(c[0])
        else: W[c[0]].append(c); W[c[1]].append(c)
    level=[0]*(nv+1); reason=[None]*(nv+1); trail=[]; lim=[]; act=[rnd.random()*1e-3 for _ in range(nv+1)]; inc=1.0
    phase=[1]*(nv+1); heap=[(-act[v],v) for v in range(1,nv+1)]; heapq.heapify(heap); qh=0
    def assign(l,r):
        v=l>>1; val[l]=1; val[l^1]=-1; level[v]=len(lim); reason[v]=r; trail.append(l)
    def prop():
        nonlocal qh
        while qh<len(trail):
            f=trail[qh]^1; qh+=1; ws=W[f]; keep=[]; n=len(ws); i=0
            while i<n:
                c=ws[i]; i+=1
                if c[0]==f: c[0]=c[1]; c[1]=f
                a=c[0]
                if val[a]==1: keep.append(c); continue
                for k in range(2,len(c)):
                    if val[c[k]]!=-1:
                        c[1]=c[k]; c[k]=f; W[c[1]].append(c); break
                else:
                    keep.append(c)
                    if val[a]==-1: keep.extend(ws[i:]); W[f]=keep; return c
                    assign(a,c)
            W[f]=keep
        return None
    for u in units:
        if val[u]==-1: return None
        if val[u]==0: assign(u,None)
    if prop(): return None
    conf=0; nextr=100
    while True:
        c=prop()
        if c:
            if not lim: return None
            conf+=1
            seen=set(); learnt=[]; cnt=0; idx=len(trail)-1; p=None; cl=c
            while True:
                for q in cl:
                    if q==p: continue
                    v=q>>1
                    if v not in seen and level[v]>0:
                        seen.add(v); act[v]+=inc; heapq.heappush(heap,(-act[v],v))
                        if level[v]==len(lim): cnt+=1
                        else: learnt.append(q)
                while (trail[idx]>>1) not in seen: idx-=1
                p=trail[idx]; idx-=1; cnt-=1
                if cnt==0: break
                cl=reason[p>>1]
            inc*=1.05
            if inc>1e100:
                act=[a*1e-100 for a in act]; inc*=1e-100; heap=[(-act[v],v) for v in range(1,nv+1)]; heapq.heapify(heap)
            learnt.sort(key=lambda q:-level[q>>1]); L=[p^1]+learnt
            back=level[learnt[0]>>1] if learnt else 0
        elif conf>=nextr: nextr=conf+100+conf//10; back=0; L=None
        else: back=None
        if back is not None:
            if len(lim)>back:
                k=lim[back]
                for l in trail[k:]:
                    v=l>>1; phase[v]=l&1; val[l]=val[l^1]=0; heapq.heappush(heap,(-act[v],v))
                del trail[k:]; del lim[back:]; qh=len(trail)
            if L:
                if len(L)>1: W[L[0]].append(L); W[L[1]].append(L); assign(L[0],L)
                else: assign(L[0],None)
            continue
        if (conf&63)==0 and time.time()-t0>tmax: return 'time'
        while heap:
            _,v=heapq.heappop(heap)
            if val[2*v]==0: break
        else:
            v=next((v for v in range(1,nv+1) if val[2*v]==0),None)
            if v is None: return [None]+[val[2*v]==1 for v in range(1,nv+1)]
        lim.append(len(trail)); assign(2*v+phase[v],None)
def variables(f): return {f[1]} if f[0]=='var' else set().union(*[variables(x) for x in f[1:]])
def find_model(keep, drop, n, nd, tmax=50, seed=0, classical=()):
    """tables on 0..n-1, designated the last nd values; keep hold, detachment safe, drop fails."""
    D=range(n-nd,n); cl=[]; ids={}
    def new(key):
        if key not in ids:
            b=len(ids)*n+1; ids[key]=b
            cl.append([b+i for i in range(n)]); cl.extend([-(b+i),-(b+j)] for i in range(n) for j in range(i))
        return ids[key]
    for op in ('and','or','imp','iff'):
        for i in range(n):
            for j in range(n): new((op,i,j))
    for i in range(n): new(('not',i))
    for d in D:
        for u in range(n-nd):
            for k in D: cl.append([-(ids['imp',d,u]+k)])
    def term(f,a):          # returns int value or var base ('b',base)
        if f[0]=='var': return a[f[1]]
        s=[term(x,a) for x in f[1:]]
        if all(isinstance(x,int) for x in s): return ('b',new((f[0],*s)))
        key=(f[0],*s)
        fresh=key not in ids; b=new(key)
        if fresh:
            for t in itertools.product(*[[x] if isinstance(x,int) else range(n) for x in s]):
                pre=[-(x[1]+i) for x,i in zip(s,t) if not isinstance(x,int)]
                c=ids[(f[0],*t)]
                for k in range(n): cl.append(pre+[-(c+k),b+k])
        return ('b',b)
    for f in keep:
        v=sorted(variables(f))
        for a in itertools.product(range(n),repeat=len(v)):
            b=term(f,dict(zip(v,a)))[1]; cl.append([b+k for k in D])
    if classical=='reduced':     # search restriction only: x~y designated exactly when x=y
        for i in range(n):
            for j in range(n):
                b=ids['iff',i,j]
                if i==j: cl.append([b+k for k in D])
                else: cl.extend([-(b+k)] for k in D)
    if classical.startswith('red2') if classical else False:   # restriction: laws as equations, involution i -> n-1-i, top n-1
        flags=classical[4:]; t=n-1
        eq=lambda p,q: cl.extend(c for k in range(n) for c in ([-(p+k),q+k],[p+k,-(q+k)]))
        for i in range(n):
            cl.append([ids['not',i]+t-i]); cl.append([ids['or',i,t]+t]); cl.append([ids['or',t,i]+t]); cl.append([ids['or',i,t-i]+t])
            if 'i' not in flags: cl.append([ids['or',i,i]+i])
            for j in range(n):
                eq(ids['imp',i,j],ids['or',t-i,j])
                for k in range(n): cl.extend(([-(ids['and',i,j]+k),ids['or',t-i,t-j]+t-k],[ids['and',i,j]+k,-(ids['or',t-i,t-j]+t-k)]))
                if j>i:
                    if 'c' not in flags: eq(ids['or',i,j],ids['or',j,i])
                    if 's' in flags: eq(ids['iff',i,j],ids['iff',j,i])
                    cl.append([-(ids['or',t-i,j]+t),-(ids['or',t-j,i]+t)])
                cl.append([ids['iff',i,j]+t] if i==j else [-(ids['iff',i,j]+t)])
            if 'z' in flags: cl.append([ids['or',0,i]+i]); cl.append([ids['or',i,0]+i])
    if classical=='boole':       # &, |, ~ are those of the Boolean algebra of subsets, n a power of 2
        for i in range(n):
            cl.append([ids['not',i]+(n-1-i)])
            for j in range(n): cl.append([ids['and',i,j]+(i&j)]); cl.append([ids['or',i,j]+(i|j)])
        for i in range(n): cl.append([ids['iff',i,i]+k for k in D])
    v=sorted(variables(drop)); sel=[]
    for a in itertools.product(range(n),repeat=len(v)):
        b=term(drop,dict(zip(v,a)))[1]; sel.append((a,b))
    nv=len(ids)*n; big=[]
    for a,b in sel:
        nv+=1; big.append(nv)
        for k in D: cl.append([-nv,-(b+k)])
    cl.append(big)
    r=solve(nv,cl,tmax,seed)
    if r is None or r=='time': return r
    g=lambda key: next(k for k in range(n) if r[ids[key]+k])
    T={op:[[g((op,i,j)) for j in range(n)] for i in range(n)] for op in ('and','or','imp','iff')}
    T['not']=[g(('not',i)) for i in range(n)]
    return T
def job(x):
    name,sysn,n,nd,tmax,seed,cls=(*x,())[:7]
    S=LIST if sysn=='list' else AX
    t=time.time(); r=find_model([AX[k] for k in S if k!=name],AX[name],n,nd,tmax,seed,cls)
    return name,sysn,n,nd,r,round(time.time()-t,1)
if __name__=='__main__':
    from multiprocessing import Pool
    jobs=[]
    for n,nd in ((3,1),(3,2)):
        jobs+=[(k,'list',n,nd,40,0) for k in LIST if k not in('r13','r18','r15b','r16b')]+[(k,'all',n,nd,40,0) for k in AX]
    with Pool(20) as p:
        for r in p.imap_unordered(job,jobs,chunksize=1): print(*r,flush=True)
