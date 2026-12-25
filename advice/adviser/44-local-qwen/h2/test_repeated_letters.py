"""Artificial same-row repeats, a mixed question, reversed letters and ties."""
import unittest
from repeated_letters import ARMS, group, proposals, ceiling


def data(rows):
    return [dict(page=3, row=i, arm=arm, digest="mock", expressions=opts)
            for i, pair in enumerate(rows) for arm,opts in zip(ARMS, pair)]


class Repeated(unittest.TestCase):
    def test_letters(self):
        for a,b in [("A","FRA"),("x","α"),("f",r"\phi"),("B","SCB")]:
            self.assertIsNotNone(proposals([a],[b]))
        for a,b in [("?", "x"),("+", "b"),("a", "a"),("z", ""),("abc","cbd"),("1","l")]:
            self.assertIsNone(proposals(a,b))
        self.assertEqual(proposals("xy+", "yx+")[1], [tuple("xx+"), tuple("yy+")])

    def test_support(self):
        first = [(["a"]*3, ["b"]*3)]
        positions, questions = group(data(first))
        keys = {(3,0,j):(t,) for j,t in enumerate("aab")}
        self.assertEqual(ceiling(positions,questions,keys,3)["formulas"], 0)
        d = ceiling(positions,questions,keys,1)
        self.assertEqual((d["by_formula"],d["by_row"],d["by_question"]), (3,2,2))
        self.assertEqual((d["min_new"],d["max_losses"]), (2,1))
        with self.assertRaises(ValueError):
            group(data(first)[:-1])

    def test_tied(self):
        positions, questions = group(data([(["a"],["b"])]*4))
        keys = {(3,i,0):(t,) for i,t in enumerate("aabb")}
        d = ceiling(positions,questions,keys,3)
        self.assertEqual((d["by_formula"],d["by_row"],d["by_question"]), (4,4,2))
        self.assertEqual((d["net"],d["min_losses"],d["max_losses"]), (0,0,2))
        with self.assertRaises(ValueError):
            ceiling(positions,questions,{},3)
