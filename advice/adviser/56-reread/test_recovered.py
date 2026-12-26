from collections import Counter
import itertools
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import recovered as r


def scripts(a,b,selected):
    if not a or not b:
        yield len(a)+len(b),0
        return
    for d,c in scripts(a[1:],b[1:],selected):
        yield d+(a[0]!=b[0]),c+int(a[0]==b[0] and a[0] in selected)
    for x,y in ((a[1:],b),(a,b[1:])):
        for d,c in scripts(x,y,selected):
            yield d+1,c


class Recovered(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(r.words("„Öl!“ daß, (es) 5 ¤ ¤x i.e. a-b"),["öl","dass","es"])

    def test_displayed(self):
        one = dict(line=1,lm_text="so",greedy="er ja",text="key",nbest=[
            dict(text=s) for s in "so ja ja a b c d e f g hidden".split()])
        two = dict(line=2,lm_text="es",greedy="ist")
        missing = dict(line=3,lm_text=None,greedy="invisible")
        group = r.classes([one,two,missing])[1]
        self.assertEqual([group.get(w) for w in "so ja er es ist hidden invisible key".split()],
                         ["first","alternative","raw","page","page",None,None,None])

    def test_paths(self):
        strings = [t for n in range(4) for t in itertools.product("ab",repeat=n)]
        for a,b,selected in itertools.product(strings,strings,["a","b","ab"]):
            all_paths = list(scripts(a,b,selected))
            d = min(all_paths)[0]
            options = [c for e,c in all_paths if e==d]
            self.assertEqual(r.bounds(a,b,selected),(d,min(options),max(options)))

    def test_copy_and_tie(self):
        counts = {g:Counter() for g in r.GROUPS}
        r.add(counts,["so"],["so","so"],{})
        self.assertEqual(counts["absent"],dict(reference=1,emitted=2,low=1,high=1))
        self.assertEqual(r.bounds("ab","ba","a"),(2,0,1))

    def test_gate(self):
        with tempfile.TemporaryDirectory() as td,patch.object(r,"projection") as project:
            root = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                r.evaluate(root,root,root,"pilot")
            project.assert_not_called()
