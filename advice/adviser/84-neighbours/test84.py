"""Synthetic replies and mocked scoring, no server or photographs required."""
import json
import unittest
from unittest.mock import patch

import read84 as reader
import score84 as s


class Paired(unittest.TestCase):
    def test_strip(self):
        main = "The row asked about (¤ is the place):\n\n    l07: an ¤ ink"
        photos = "Pictures: overview.png\nrow band"
        for up,down in [("",""),("The rows above\n\n    l06: neighbour ¤\n\n","The rows below\n\n    l08: bar\n\n")]:
            raw = up+main+"\n\n"+down+photos
            pair = reader.views(raw)
            self.assertEqual(pair["near"],raw)
            self.assertEqual(pair["single"],main+"\n\n"+photos)
        self.assertRaises(ValueError,reader.views,raw.replace("an ¤ ink","no place"))

    def test_invalid(self):
        def reply(v="nothing",n=86):
            return dict(finish="stop",content=json.dumps(dict(location="one",evidence="two",answer=v,certainty=n)))
        self.assertEqual(s.answer(reply()),"nothing")
        self.assertEqual(s.answer(reply("cannot read")),"cannot read")
        for r in (reply(""),reply(n=True),reply(n=101),dict(reply(),finish="length"),dict(reply(),content="{}")):
            self.assertIsNone(s.answer(r))

    def test_kinds(self):
        places = {"x":dict(kind="asked",key=None)}
        for i in range(4):
            places["f"+str(i)] = dict(kind="control",key="$a$")
            places["e"+str(i)] = dict(kind="control",key="nothing")
        right = {k:s.worker.norm(x["key"] or "$x$") for k,x in places.items()}
        reference = {m:right for m in s.READERS}
        a = dict(right,f0="nothing",f1="cannot read",e0=right["x"],e2=None)
        b = dict(right,f0="nothing",e1=right["x"],x=None)
        self.assertFalse(s.counts(a,places,reference)["passes"])
        score = s.counts(b,places,reference)
        self.assertTrue(score["passes"])
        self.assertEqual(score["formula"]["nothing"],1)
        self.assertEqual(score["questions"]["as_both"],0)
        diff = s.compare(dict(single=a,near=b),places,{"e2"})
        self.assertEqual(diff["paired"]["empty"]["gained"],1)
        self.assertEqual(diff["paired"]["empty"]["lost"],1)
        self.assertEqual(diff["paired"]["formula"]["gained"],1)
        self.assertFalse(diff["identical_input"]["both_valid"])
        self.assertTrue(diff["identical_input"]["near"])

    def test_replay_precedes_key(self):
        with patch.object(s,"host",side_effect=AssertionError), patch.object(s,"digest",return_value="wrong"):
            from pathlib import Path
            with patch.object(Path,"read_bytes",return_value=b""):
                self.assertRaises(ValueError,s.evaluate,Path("."),Path("."))


if __name__=="__main__":
    unittest.main()
