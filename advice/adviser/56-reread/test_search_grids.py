from collections import Counter
import itertools
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import search_grids as g
import search_coverage as c


class Grids(unittest.TestCase):
    def test_packet_contract(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td)/"l01.png"
            file.write_bytes(b"ink")
            entries = [("01","der",file)]
            row = dict(row="01",image=g.digest(b"ink"),text=g.digest(b"der"),ranked=[dict(word="die")])
            self.assertEqual(g.check_entries([row],entries,["die"]),{"der"})
            self.assertRaises(ValueError,g.check_entries,[row],entries,["das"])
            file.write_bytes(b"different")
            self.assertRaises(ValueError,g.check_entries,[row],entries,["die"])

    def test_protect(self):
        opts = [["b","e","f"],["e","g"]]
        self.assertEqual(g.replace(["a","b","c","d"],{"d"},opts),["g","b","e","d"])
        self.assertEqual(g.replace(["a","b"],set(),[["b"],["a","d"]]),["a","b"])
        self.assertEqual(g.replace(["a","b","c"],set(),[["d","e"]]),["a","b","d"])
        self.assertEqual(g.replace([],set(),opts),[])

    def test_size_and_existing_candidate(self):
        alphabet = "abcde"
        for n in range(5):
            old = list(alphabet[:n])
            for seq in itertools.product(alphabet,repeat=4):
                result = g.replace(old,{"a"},[seq[:2],seq[2:]])
                self.assertEqual(len(result),len(set(result)))
                self.assertEqual(len(old),len(result))
                self.assertLessEqual(len(set(result)-set(old)),2)
                for j,w in enumerate(old):
                    if w in seq:
                        self.assertEqual(result[j],w)

    def test_rotate(self):
        items = [dict(page=p,rows=v) for p,v in [(8,"ab"),(8,"c"),(9,"def"),(9,"gh")]]
        self.assertEqual(list(g.rotated(items)),[(1,list("cc")),(0,["a"]),(3,list("ghg")),(2,list("de"))])
        with self.assertRaises(ValueError):
            list(g.rotated(items[:1]))

    def test_coverage(self):
        bank = {"formel","formeln","wort"}
        labels = dict(original={"formeln"},matched={"formel"},shifted={"wort"})
        proposals = dict(matched=["formeln","formel"],shifted=["wort"])
        counter = Counter()
        for w in ("formel","formeln"):
            c.one(counter,w,bank,(labels,proposals))
        c.one(counter,"wort",bank,None)
        self.assertEqual((counter["total"],counter["strip"],counter["available"]),(3,2,3))
        self.assertEqual((counter["matched_gain"],counter["matched_loss"]),(1,1))
        self.assertEqual((counter["matched_top1"],counter["matched_top5"]),(1,2))
        self.assertEqual((counter["original_related"],counter["matched_related"]),(2,2))
        self.assertEqual(counter["shifted"],0)

    def test_unsealed(self):
        with tempfile.TemporaryDirectory() as td,patch.object(c,"projection") as project:
            root = Path(td)
            for fn in (c.evaluate,g.build):
                with self.assertRaises((ValueError,FileNotFoundError)):
                    fn(root,root,root)
            project.assert_not_called()
