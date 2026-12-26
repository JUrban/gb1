"""Rules used on these pages: detachment, substitution, group I of page 22. Every rule is reduced to instances + detachment."""
import os, sys, itertools
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,"..","tools"))
from logic import *
from logic import _f
from fractions import Fraction as Q
# group I of page 22.  The fourth formula is damaged in the transcription there; its two possible orders are I4 and PRE, each got from the other by I3.
I1="A -> (B -> A)"; I2="(A -> (A -> B)) -> (A -> B)"; I3="(A -> (B -> C)) -> (B -> (A -> C))"
I4="(A -> B) -> ((B -> C) -> (A -> C))"; PRE="(B -> C) -> ((A -> B) -> (A -> C))"
CONTRA="(A -> B) -> (~B -> ~A)"; CONTRA2="(~A -> ~B) -> (B -> A)"; REDUCT="(A -> ~A) -> ~A"
def imp(a,b): return ("imp",_f(a),_f(b))
def eq(a,b): return _f(a)==_f(b)
def inst(s,schema): return instance_of(s,schema) is not None
def ren(s,t):   # same formula up to renaming of variables
    return inst(s,t) and inst(t,s)
def parts(f):
    f=_f(f)
    if f[0]!="imp": raise ValueError("not an implication")
    return f[1],f[2]
def chain(p,q,r):
    """r = X->Z from p = X->Y and q = Y->Z, by I4 and two detachments"""
    try: (x,y),(y2,z)=parts(p),parts(q)
    except ValueError: return False
    if y!=y2: return False
    ax=imp(p,imp(q,imp(x,z)))
    return inst(ax,I4) and mp(p,ax,imp(q,imp(x,z))) and mp(q,imp(q,imp(x,z)),r)
def swap(p,r):
    """r = Y->(X->Z) from p = X->(Y->Z), by I3 and one detachment"""
    return inst(imp(p,r),I3)
def under(p,r):
    """r = (W->Y)->(W->Z) from p = Y->Z, by PRE and one detachment"""
    return inst(imp(p,r),PRE)
def ok(s):
    try: _f(s); return True
    except Exception: return False
