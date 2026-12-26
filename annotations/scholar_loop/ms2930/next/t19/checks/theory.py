"""The axioms of pages 108-112 used, and the lemmas.  pr(x,y): the pair (axioms II, or supplement 1)."""
def al(vs, f): return ('all', [(v, 't') for v in vs.split()], f)
def ex(vs, f): return ('ex', [(v, 't') for v in vs.split()], f)
def alc(vs, f): return ('all', [(v, 'c') for v in vs.split()], f)
def H(x, m): return ('H', x, m)
def E(x, y): return ('E', x, y)
def A(x): return ('A', x)
def eq(x, y): return ('=', x, y)
def pr(x, y): return ('pr', x, y)
def iff(a, b): return ('<->', a, b)
def imp(a, b): return ('->', a, b)
def an(*f): return ('&',) + f
def no(f): return ('~', f)
def pairs(R): return al('u', imp(H('u', R), ex('x y', eq('u', pr('x', 'y')))))
def triples(R): return al('u', imp(H('u', R), ex('x y z', eq('u', pr(pr('x', 'y'), 'z')))))
def sub(m, n): return al('y', imp(H('y', m), H('y', n)))
D, EP = 'DIAG', 'EPS'
AX = {
 'typ':  al('x y', imp(E('x', 'y'), an(A('x'), A('y')))),
 'I1':   ex('o', an(A('o'), al('y', no(E('y', 'o'))))),
 'inj':  al('x y v w', imp(eq(pr('x', 'y'), pr('v', 'w')), an(eq('x', 'v'), eq('y', 'w')))),
 'cong': al('x y v w', imp(an(eq('x', 'v'), eq('y', 'w')), eq(pr('x', 'y'), pr('v', 'w')))),
 'III1': al('a', imp(A('a'), al('y', iff(H('y', ('sg', 'a')), eq('y', 'a'))))),
 'III2u': alc('M N', al('y', iff(H('y', ('un', 'M', 'N')), ('|', H('y', 'M'), H('y', 'N'))))),
 'III2c': alc('M N', al('y', iff(H('y', ('cut', 'M', 'N')), an(H('y', 'M'), H('y', 'N'))))),
 'III2r': alc('M N', imp(sub('N', 'M'), al('y', iff(H('y', ('rest', 'M', 'N')), an(H('y', 'M'), no(H('y', 'N'))))))),
 'III3': al('u', iff(H('u', D), ex('x', eq('u', pr('x', 'x'))))),
 'III4': al('u', iff(H('u', EP), ex('x y', an(eq('u', pr('x', 'y')), E('x', 'y'))))),
 'III5d': alc('M', imp(pairs('M'), al('x', iff(H('x', ('dom', 'M')), ex('y', H(pr('x', 'y'), 'M')))))),
 'III5c': alc('M', imp(pairs('M'), al('u', iff(H('u', ('conv', 'M')), ex('x y', an(eq('u', pr('x', 'y')), H(pr('y', 'x'), 'M'))))))),
 'III6': alc('M N', al('u', iff(H('u', ('prod', 'M', 'N')), ex('x y', an(eq('u', pr('x', 'y')), H('x', 'M'), H('y', 'N')))))),
 'r10':  alc('M', imp(triples('M'), al('u', iff(H('u', ('al', 'M')),
            ex('x y z', an(eq('u', pr('x', pr('y', 'z'))), H(pr(pr('x', 'y'), 'z'), 'M'))))))),
}
def IV2(R, a, repaired=True):
    """page 111 r11-r15 for one class R and one set a; repaired: all second members are A-things"""
    pre = [pairs(R), A(a), al('x', iff(ex('y', H(pr('x', 'y'), R)), E('x', a))),
           al('x y z', imp(an(H(pr('x', 'y'), R), H(pr('x', 'z'), R)), eq('y', 'z')))]
    if repaired: pre.append(al('x y', imp(H(pr('x', 'y'), R), A('y'))))
    return imp(an(*pre), ex('b', an(A('b'), al('y', iff(E('y', 'b'), ex('x', H(pr('x', 'y'), R)))))))
