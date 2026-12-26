"""exhaustive 3-valued search: tables where the axioms hold, detachment is sound, r30 fails.  usage: search.py"""
import numpy as np, itertools
n=3
T=np.array(list(itertools.product(range(n),repeat=9)),dtype=np.int8).reshape(-1,3,3)
neg=list(itertools.product(range(n),repeat=3)); I=np.arange(len(T))
def run(kinds):
    for D in [(0,),(0,1)]:
        des=np.zeros(3,bool); des[list(D)]=True
        ok=np.ones(len(T),bool)
        for a in range(3):
            for b in range(3):
                if des[a] and not des[b]: ok&=~des[T[:,a,b]]
        i=lambda x,y:T2[J,x,y]
        T2=T[ok]; J=np.arange(len(T2)); ok=np.ones(len(T2),bool)
        for a,b,c in itertools.product(range(3),repeat=3):
            A,B,C=[np.full(len(T2),z) for z in (a,b,c)]
            if "I1" in kinds: ok&=des[i(A,i(B,A))]
            if "I2" in kinds: ok&=des[i(i(A,i(A,B)),i(A,B))]
            if "I4" in kinds: ok&=des[i(i(B,C),i(i(A,B),i(A,C)))]
        for t in T2[ok]:
            for g in neg:
                R=range(3); im=lambda x,y:t[x][y]
                if "N" in kinds and not all(des[im(im(g[a],g[b]),im(b,a))] for a in R for b in R): continue
                if "r25" in kinds and not all(des[im(g[g[a]],a)] for a in R): continue
                if "r29" in kinds and not all(des[im(a,g[g[a]])] for a in R): continue
                bad=[(a,b) for a in R for b in R if not des[im(im(a,b),im(g[g[a]],g[g[b]]))]]
                if bad: return D,t.tolist(),g,bad[0]
if __name__=="__main__":
    for k in ["I4 r25 r29","I1 I2 I4 r25 r29","I1 I4 N r25 r29","I1 I4 N","I2 I4 N r25 r29","I1 I2 N r25 r29","I1 I2 I4 N"]:
        print(k,"|",run(k.split()),flush=True)
