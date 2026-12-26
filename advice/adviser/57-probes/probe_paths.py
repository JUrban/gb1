"""What can each reading token do on any cheapest score1927.pieces alignment?

Accept already normalised word sequences. No files or page data are read.
State is (cost, possibly matched, possibly charged, always inside a window).
Each bit represents one position in the reading, irrespective of spelling.
"""
from typing import NamedTuple


class State(NamedTuple):
    cost: int
    matched: int
    charged: int
    inside: int


def choose(a,b):
    if b is None or (a is not None and a.cost<b.cost):
        return a
    if a is None or b.cost<a.cost:
        return b
    return State(a.cost,a.matched|b.matched,a.charged|b.charged,a.inside&b.inside)


def step(state,bit=0,match=False):
    if state is None:
        return None
    if match:
        return State(state.cost,state.matched|bit,state.charged,state.inside|bit)
    return State(state.cost+1,state.matched,state.charged|bit,state.inside|bit)


def audit(ref,hyp,cuts=2,gap=15):
    """Return minimum edits and the set of possible roles at each zero-based position.

    'match' is an exact diagonal, 'charged' a substitution or extra word.
    'free' covers the prefix, suffix and any skipped interior passage.
    Roles describe possible alignments, not historical truth.
    """
    if type(cuts) is not int or type(gap) is not int or cuts<0 or gap<1:
        raise ValueError("Expected nonnegative cuts and a positive gap")
    m = len(hyp)
    empty = State(0,0,0,0)
    previous = [[empty]*(m+1)] + [[None]*(m+1) for _ in range(cuts)]
    for i,r in enumerate(ref,1):
        current = []
        for k,last in enumerate(previous):
            row = [step(last[0])]
            jump = None
            for j,h in enumerate(hyp,1):
                bit = 1<<(j-1)
                best = choose(step(last[j-1],bit,r==h),step(last[j]))
                if k and i<len(ref) and j>=gap:
                    # Each possible start of the new window needs all tied endpoints.
                    jump = choose(jump,current[k-1][j-gap])
                    best = choose(best,jump)
                row.append(choose(best,step(row[-1],bit)))
            current.append(row)
        previous = current
    best = None
    for row in previous:
        for state in row:
            best = choose(best,state)
    roles = []
    for j in range(m):
        bit = 1<<j
        roles.append(frozenset(name for name,mask in (
            ("match",best.matched),("charged",best.charged),("free",~best.inside)) if bit&mask))
    return best.cost,roles
