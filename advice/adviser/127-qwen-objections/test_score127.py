from collections import Counter
import json
import os
from pathlib import Path
import tempfile
import unittest

import score127 as s


def reply(position, word, quote, strength=88):
    v = dict(reason="check contrast", evidence=quote, position=position,
             replacement=word, strength=strength)
    return dict(content=json.dumps(v), finish="stop")


class Scores(unittest.TestCase):
    def setUp(self):
        self.card = dict(rows=[None, ["vorher"], ["kleine", "zahl"], ["danach"], None],
                         eligible=[1])

    def test_literal_citation(self):
        def parse(v):
            return s.parse(self.card, (2, 1), v)
        state, vote = parse(reply(1, "Kleiner", "Kleine Zahl"))
        self.assertEqual((state, vote), ("cited", s.Offer((2, 1, 0), "kleiner", 88)))
        for quote in ("vorher kleine", "kleine", "zahl danach", "anderes", ""):
            self.assertEqual(parse(reply(1, "kleiner", quote))[0], "uncited")
        self.assertFalse(s.cites("a b c d e f", [["a", "b", "c", "d", "e", "f"]], "a"))
        self.assertTrue(s.cites("gross", [["groß"]], "grosses"))
        self.assertEqual(parse(reply(2, "zahlen", "kleine"))[0], "outside")
        self.assertEqual(parse(reply(0, "-", "-"))[0], "pass")
        self.assertEqual(parse(reply(1, "KLEINE", "zahl"))[0], "bad_replacement")
        self.assertEqual(parse(reply(True, "kleiner", "zahl"))[0], "invalid")
        self.assertEqual(parse(dict(reply(1, "kleiner", "zahl"), finish="length"))[0], "invalid")

    def test_tied_cutoff(self):
        offers = [s.Offer((2, i, 0), "x", 90 if i < 10 else 80) for i in range(30)]
        self.assertEqual(s.rank(offers), s.rank(list(reversed(offers))))
        both = s.tie_range(s.rank(offers), lambda x: x.spot[1] % 2 == 0)
        self.assertEqual((both["minimum"], both["maximum"], both["slots"]), (10, 15, 15))
        self.assertEqual(s.tie_range([], lambda x: False)["n"], 0)

    def test_effects(self):
        rows = {(1, i): s.prep.source.Reading((), (), ("wort",)) for i in range(3)}
        offers = [s.Offer((1, i, 0), "form", 12) for i in range(3)]
        refs = {(1, 0): ("form",), (1, 1): ("wort",), (1, 2): ("name",)}
        labels = {o.spot: k for o, k in zip(offers, ("difference", "match", "difference"))}
        result = s.describe(offers, rows, refs, labels)
        self.assertEqual([result[k] for k in ("fixes", "harms", "ties", "net")], [1, 1, 1, 0])

    def test_all_pass_and_missing_rows(self):
        plan = [dict(arm=k, number=i) for k, i in s.reader.jobs()]
        result = s.score(plan, [reply(0, "-", "-", 0)] * 396)
        self.assertEqual(result["baseline"], Counter(match=1101, difference=80, ambiguous=17))
        self.assertEqual(result["outcomes"], {"pass": 396})
        self.assertEqual(result["cited"]["cuts"]["25"]["n"], 0)
        with self.assertRaises(ValueError):
            s.score(plan[:-1], [{}] * 395)

    @unittest.skipUnless(os.getenv("REVIEW127_HOST"), "use prepared requests for simulated hand-ins")
    def test_seal(self):
        host = Path(os.environ["REVIEW127_HOST"])
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work)
            for name in ("packet.json", "plan.json", "sizes.json"):
                (dest / name).write_bytes((host / name).read_bytes())
            plan = s.decode((dest / "plan.json").read_bytes())["records"]
            lengths = s.decode((dest / "sizes.json").read_bytes())["sizes"]
            hashes = []
            for j, entry in enumerate(plan):
                pin = entry["pin"]
                path = dest / "calls" / (f"{j:03d}-" + pin + ".json")
                s.reader.engine.save_new(path, dict(reply(0, "-", "-", 0),
                    model=s.reader.engine.ALIAS, request=pin, position=j,
                    usage=dict(prompt_tokens=lengths[pin][0])))
                hashes.append(s.digest(path.read_bytes()))
            s.reader.engine.save_new(dest / "sealed.json", dict(plan=s.PLAN, sizes=s.SIZES, replies=hashes))
            self.assertEqual(s.audit(dest)["results"]["outcomes"], {"pass": 396})
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                s.audit(dest)
