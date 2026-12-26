import sys,os,time,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from finder import *
G={"I1":"A->(B->A)","I2":"(A->(A->B))->(A->B)","I3":"(A->(B->C))->(B->(A->C))","I4":"(B->C)->((A->B)->(A->C))",
"II1":"A&B->A","II2":"A&B->B","II3":"(A->B)->((A->C)->(A->B&C))","III1":"A->A|B","III2":"B->A|B","III3":"(B->A)->((C->A)->(B|C->A))",
"IV1":"(A<->B)->(A->B)","IV2":"(A<->B)->(B->A)","IV3":"(A->B)->((B->A)->(A<->B))","V1":"(A->B)->(~B->~A)","V2":"(A->~A)->~A","V3":"~~A->A"}
if __name__=="__main__":
  out={}
  for var in ("","d"):
    g=dict(G)
    if var: g["V2"]="A->~~A"
    for k in g:
      if k=="I2" and not var: continue
      r=None
      for n,nd in ((2,1),(3,1),(3,2),(4,1),(4,2)):
        try: r=find([g[j] for j in g if j!=k],g[k],n,nd,2.0)
        except TimeoutError: r=None; print(k+var,n,nd,"time")
        if r: break
      if r: out[k+var]={"n":n,"nd":nd,"tab":{o:[[*( [c] if isinstance(c,int) else c),x] for c,x in t.items()] for o,t in tables(r).items()}}
      print(k+var,(n,nd) if r else "NONE",flush=True)
  json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"matrices.json"),"w"))
