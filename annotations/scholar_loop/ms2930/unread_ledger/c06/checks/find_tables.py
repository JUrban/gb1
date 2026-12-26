import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
K="A->(B->A)"; W="(A->(A->B))->(A->B)"; B="(B->C)->((A->B)->(A->C))"; C="(A->(B->C))->(B->(A->C))"
cp="(A->B)->(~B->~A)"; rd="(A->~A)->~A"; dn="~~A->A"
ax=dict(K=K,W=W,B=B,C=C,cp=cp,rd=rd,dn=dn)
for d in sys.argv[2:]:
    for des in ((0,),(0,1)):
        r=solve_tables([v for k,v in ax.items() if k!=d],ax[d],int(sys.argv[1]),des,int(os.environ.get("SEC","12")))
        print(d,des,r)
        if isinstance(r,tuple):
            for H,s in ((("A&B->A","A&B->B","(A->B)->((A->C)->(A->(B&C)))"),"and"),(("A->(A|B)","B->(A|B)","(B->A)->((C->A)->((B|C)->A))"),"or"),(("(A<->B)->(A->B)","(A<->B)->(B->A)","(A->B)->((B->A)->(A<->B))"),"iff")):
                c=cells_two_place(H,s,r[0],int(sys.argv[1]),des); print("  ",s,"possible",all(c.values()))
