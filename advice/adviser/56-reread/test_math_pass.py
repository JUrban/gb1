import tempfile
from pathlib import Path
import unittest

from math_pass import (COPY, WITH, counterpart, LOOK, split_fold, lock, tree, save_new)


class Notation(unittest.TestCase):
    def test_assignment(self):
        for p in WITH.values():
            past, = [r for r,g in split_fold().items() if p in g]
            copy, = [r for r,g in COPY.items() if p in g]
            readers = [r for r in WITH if p in counterpart(r)]
            self.assertIn(copy,(past,LOOK[past]))
            self.assertEqual(len(readers),2)
            self.assertEqual(set(readers)|{past,LOOK[past]},set(WITH))
            self.assertEqual(sum(WITH[t]==p for t in readers),1)

    def test_copy_covers_every_physical_line(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            for p in COPY["r1"]:
                d = out/f"rows/p{p:03d}"
                d.mkdir(parents=True)
                for key in ["01","02"]:
                    (d/f"r{key}.jpg").write_bytes(b"test")
                save_new(out/f"answers/p{p:03d}.json",dict(page=p,rows={"01":"x+y","02":""}))
            inputs = tree(out)
            self.assertEqual(len(lock(out,"r1",inputs)),2)
            (out/"rows/p016/r01.jpg").write_bytes(b"changed")
            self.assertRaises(ValueError,lock,out,"r1",inputs)
            (out/"rows/p016/r03.jpg").write_bytes(b"new")
            self.assertRaises(ValueError,lock,out,"r1",tree(out))
