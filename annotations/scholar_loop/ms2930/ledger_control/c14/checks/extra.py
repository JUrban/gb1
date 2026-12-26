"""Not claims of the pages: which axioms the theorem of page 56 needs; independence of the simplified axioms."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import *
ax = {"A":A,"B'":B1,"C'":C1,"D'":D1,"9'":N1}
for k in range(6):
    for s in itertools.combinations(ax, k):
        if derive(EQ+[ax[x] for x in s], r01) is None: print("theorem from", s)
for x in ax: 
    m = derive(EQ+[ax[y] for y in ax if y != x], ax[x]); print(x, "dependent" if m is None else "independent")
print("theorem from A,C',9' and D', equality axiom that can be left out:", [n for n,q in zip("E1 E2 E3 E4".split(), EQ) if derive([e for e in EQ if e != q]+[A,C1,D1,N1], r01) is None])
