from unittest import TestCase

from h25_qwen_eval import analyze, order
from outline_eval import index


class Linked(TestCase):
    def test_strictly_new_arms(self):
        rows = [dict(address=f"target/{d}/001",pick="other") for d in ("forward","reverse")]
        self.assertEqual(list(index(rows, 1, ("target",))["001"]), ["target"])
        with self.assertRaises(ValueError):
            index(rows, 1)
        with self.assertRaises(ValueError):
            index(rows[:1], 1, ("target",))

    def test_matched_effect(self):
        pairs = {"a": ("old", "A", "positive"), "b": ("next", "B", "distant"),
                 "c": ("last", "A", "confusable")}
        a = dict(forward="A", reverse="B")
        b = dict(forward="B", reverse="A")
        other = dict(forward="other", reverse="other")
        past = {"one": {"1": dict(gallery=b, target=a), "2": dict(gallery=b,target=b)},
                "two": {"1": dict(gallery=other,target=b)}}
        address = dict(a=("one","1"), b=("one","2"), c=("two","1"))
        new = {f"{i:03}": dict(target=other if name == "b" else a)
               for i,name in enumerate(order("bc"), 1)}
        report = analyze(pairs, address, past, new)
        self.assertEqual(report["both"], dict(correct=1, false_choices=1, original_choices=2,
                                              original_to_other=1, pass_joint=False))
        self.assertEqual(report["distant"]["original_substitute"]["both"]["matrix"][0][2], 1)
        self.assertEqual(report["confusable"]["gallery_substitute"]["both"]["matrix"][2][0], 1)
        self.assertEqual(report["positive"]["both"]["matrix"][1][0], 1)
