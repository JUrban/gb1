"""Probe of the first reader's programs: K07 with the last line compared; how many of K06's formulas contain x free."""
import io, contextlib, random, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'proof', 'checks', 'run_all.py')
src = open(p).read().replace('\nr184(); r186(); r187()', '\n')
g = {}; exec(src, g)
rng = random.Random(1); ok = 0; fr = 0
for _ in range(1500):
    F = g['rand'](5, rng); P = g['derive'](F, 'x')
    want = ('imp', ('R','E','a','b'), ('imp', g['sub'](F,'x','a'), g['sub'](F,'x','b')))
    ok += g['check'](P, g['LAWS']) and P[-1][0] == want; fr += 'x' in g['free'](F)
print('K07 with conclusion compared:', ok, 'of 1500; x free in', fr)
a = [F for n in (0,1,2) for F in g['formulas'](n)]
print('K06 formulas', len(a), 'x free in', sum('x' in g['free'](F) for F in a))
