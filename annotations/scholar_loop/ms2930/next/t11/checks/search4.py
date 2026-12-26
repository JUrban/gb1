"""bounded backtracking for an n-valued table: axioms hold, detachment sound, r30 fails.  usage: search4.py n seconds seed axioms..."""
import sys, itertools, random, time
def go(n,secs,seed,kinds):
    rnd=random.Random(seed); R=range(n); end=time.time()+secs
    F={"I1":(2,lambda a,b,g:(a,(b,a))),"I2":(2,lambda a,b,g:((a,(a,b)),(a,b))),
       "I4":(3,lambda a,b,c,g:((b,c),((a,b),(a,c)))),"N":(2,lambda a,b,g:((g[a],g[b]),(b,a))),
       "r25":(1,lambda a,g:(g[g[a]],a)),"r29":(1,lambda a,g:(a,g[g[a]]))}
    tried=0
    while time.time()<end:
        d=rnd.randint(1,n-1); g=[rnd.randrange(n) for _ in R]
        gs=[F[k][1](*x,g) for k in kinds for x in itertools.product(R,repeat=F[k][0])]
        a,b=rnd.randrange(n),rnd.randrange(n); goal=((a,b),(g[g[a]],g[g[b]]))
        T={}; cnt=[0]; lim=3000; tried+=1
        def ev(t):
            """value, or (None, cell)"""
            if type(t) is int: return t,None
            x,c=ev(t[0])
            if c: return None,c
            y,c=ev(t[1])
            if c: return None,c
            z=T.get((x,y))
            return (z,None) if z is not None else (None,(x,y))
        def rec():
            cnt[0]+=1
            if cnt[0]>lim or time.time()>end: return False
            votes={}
            x,c=ev(goal)
            if c: votes[c]=5
            elif x<d: return False
            for t in gs:
                x,c=ev(t)
                if c: votes[c]=votes.get(c,0)+1
                elif x>=d: return False
            if not votes:
                free=[(x,y) for x in R for y in R if (x,y) not in T]
                if not free: return True
                c=free[0]
            else: c=max(votes,key=votes.get)
            vals=list(R); rnd.shuffle(vals)
            for z in vals:
                if c[0]<d and c[1]>=d and z<d: continue
                T[c]=z
                if rec(): return True
                del T[c]
            return False
        if rec(): return dict(n=n,d=d,neg=g,imp=[[T[x,y] for y in R] for x in R],at=(a,b),tried=tried)
    return f"none, {tried} starts"
if __name__=="__main__":
    print(sys.argv[4:],go(int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]))
