"""Repaired repeated expressions must retain only their own comparison."""
from itertools import product
import re
import unittest

from extra_agreement import gaps2930 as g, collate

A, B = "$a+b=c$", "$a+b=d$"


def applied(text):
    edit = dict(row=3,where="1",text=text,cert=98,op="formula")
    base = [dict(pg="P",row=3,k=1,text="¤",struck=False)]
    raw, skipped = collate.apply(base, [edit], rows=[3], page="P")
    if skipped:
        raise ValueError("Edit skipped")
    for slot, item in enumerate(raw):
        if item["text"] in (A,B):
            item["second"] = dict(text=item["text"] if slot else "$x+y=z$",same=bool(slot),slot=slot)
    repaired, count = g.repair_formula_lines(raw,[edit])
    return raw, repaired, count


class Repeated(unittest.TestCase):
    def test_partial(self):
        raw, out, count = applied(f"1) {A} {A}")
        self.assertEqual(count,1)
        self.assertEqual([x["text"] for x in out],["1)", A, A])
        self.assertEqual([g.formula_doubt(x) for x in out],[False,True,False])
        self.assertNotIn("second",out[1])
        self.assertEqual(out[2]["second"],raw[2]["second"])

    def test_strike(self):
        raw, out, count = applied(f"{A} {A} ~~{B}~~")
        self.assertEqual(count,1)
        self.assertEqual([x["struck"] for x in out],[False,False,True])
        self.assertEqual([g.formula_doubt(x) for x in out[:2]],[True,False])
        self.assertEqual([x["second"] for x in out[:2]],[x["second"] for x in raw[:2]])

    def test_occurrences(self):
        def letters(s):
            return len(re.sub(r"[\s$~]","",s))
        for n in range(1,5):
            for seq in product((A,B),repeat=n):
                for label in ("","1) "):
                    for strike in (""," ~~"+A+"~~"):
                        raw, out, _ = applied(label+" ".join(seq)+strike)
                        by_start, start = {}, 0
                        for r in raw:
                            if "second" in r:
                                by_start[start] = r["second"]
                            start += letters(r["text"])
                        self.assertEqual([t["text"] for t in out if t["text"] in (A,B) and not t["struck"]],list(seq))
                        pos = letters(label)
                        for i, t in enumerate(out[bool(label):][:n]):
                            self.assertEqual(t.get("second"),by_start.get(pos))
                            pos += letters(seq[i])
