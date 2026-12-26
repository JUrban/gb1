import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ast
P, N = ast.literal_eval(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proof.txt')).read()); inv = {i: k for k, i in N.items()}
def s(x, k=0):
    h = x[0]; q = [s(y, k + (h == 'eps')) for y in x[1:] if isinstance(y, tuple)]
    if h == 'v': return x[1]
    if h == 'b': return f"z{k - 1 - x[1]}"
    if h == '0': return '0'
    if h == 'S': return q[0] + "'" if x[1][0] not in ('eps',) else f"({q[0]})'"
    if h == 'eps': return f"eps_z{k}[{q[0]}]"
    if h == '=': return f"{q[0]} = {q[1]}"
    if h == '~': return f"{s(x[1][1], k)} /= {s(x[1][2], k)}" if x[1][0] == '=' else f"~({q[0]})"
    if h in ('&', '->'): return f"({q[0]} {h} {q[1]})"
    return {'p': 'd', 'c': 'phi', 'D': 'D', 't': 't', 'f': 'f', 'A': 'A'}[h] + '(' + ', '.join(q) + ')'
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'derivation.txt'), 'w') as o:
    o.write("d = predecessor, D = difference, phi = case function; kinds of line as in kernel.py\n")
    for i, (F, r) in enumerate(P):
        why = {'ax': lambda: 'axiom ' + r[1], 'eps': lambda: 'eps axiom ' + 'I' * r[1], 'eq': lambda: 'equality',
               'sub': lambda: f'substitution in {r[1]}', 'tau': lambda: 'from ' + ' '.join(map(str, r[1]))}[r[0]]()
        o.write(f"{i} {inv.get(i, '')}\t{s(F)}\t[{why}]\n")
