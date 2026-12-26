"""Paired prompt tests with artificial spelling alternatives and detector rows."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import neighbours as n


def fixture(p, size=9):
    def line(i):
        choices = [] if i == 1 else ["¤"] if i == 2 else [f"abc{i}"]+[f"def{i}v{j}" for j in range(10)]
        return dict(line=i, lm_text=choices[0] if choices else "", greedy=f"roh{i}",
                    nbest=[dict(text=v) for v in choices])
    return dict(page=f"p{p:03d}",lines=[line(i) for i in range(size)])


def fake_fold(root,k):
    src = root/"readings"
    src.mkdir()
    n.write(root/"inputs.json",dict(images=n.IMAGES[k],language=n.MODELS[k],
            training="a"*64,last="b"*64,fold=k,nbest=20,decoder=n.DECODER_HASH,frequency=n.FREQ_HASH))
    pages = {}
    count, more = divmod(n.COUNTS[k],len(n.targets(k)))
    for i, p in enumerate(n.targets(k)):
        f = src/f"p{p:03d}.json"
        n.write(f,fixture(p,count+int(i < more)))
        pages[f.name] = dict(reading=n.sha(f.read_bytes()),draft="c"*64)
    seal = root/"sealed.json"
    n.write(seal,dict(inputs=n.sha((root/"inputs.json").read_bytes()),pages=pages))
    return n.sha(seal.read_bytes())


class Neighbours(unittest.TestCase):
    def test_prompts(self):
        pairs = n.questions(17,fixture(17),"read")
        self.assertEqual(len(pairs),2)
        self.assertEqual([list(t) for t,_ in pairs],[["00","03","04","05","06"],["07","08"]])
        for target, reqs in pairs:
            full, first = (r["prompt"] for r in reqs.values())
            self.assertLess(len(first),len(full))
            self.assertNotIn("def0v8",full)
            for i in range(9):
                if i == 1:
                    self.assertIn("[not read by the recogniser",first)
                    continue
                self.assertIn(f"roh{i}",full)
                self.assertEqual(f"roh{i}" in first,f"{i:02d}" in target)
                if i == 2:
                    self.assertIn("first : ¤",first)
                    continue
                self.assertIn(f"abc{i}",first)
                self.assertEqual(f"def{i}v7" in first,f"{i:02d}" in target)
        self.assertEqual(n.questions(17,dict(page="p017",lines=[dict(fixture(17)["lines"][1],line=0)]),"read"),[])

    def test_reject(self):
        for extra in (dict(text="reference"),dict(line=1),dict(lm_text="other"),
                      dict(greedy="ab\ncd"),dict(nbest=[dict(text="abc0",score=2)])):
            doc = fixture(17)
            doc["lines"][0].update(extra)
            with self.assertRaises(ValueError):
                n.questions(17,doc,"read")
        with self.assertRaises(ValueError):
            n.questions(18,fixture(17),"read")

    def test_folds(self):
        for k in (3,4):
            with TemporaryDirectory() as d:
                root = Path(d)
                pin = fake_fold(root,k)
                plan, jobs = n.packet(k,root,pin)
                self.assertEqual(n.summary(plan)["rows"],n.COUNTS[k])
                self.assertEqual(n.summary(plan)["identical"],0)
                self.assertEqual(n.packet(k,root,pin)[0],plan)
                pages = n.targets(k)
                self.assertEqual(list(jobs)[:4],[(pages[0],"full"),(pages[0],"first"),
                                                (pages[1],"first"),(pages[1],"full")])
                self.assertEqual(len(jobs),len(pages)*2)
                with self.assertRaises(ValueError):
                    n.packet(7-k,root,pin)
                with self.assertRaises(ValueError):
                    n.packet(k,root,"wrong")
                f = next((root/"readings").glob("*.json"))
                f.write_bytes(f.read_bytes()+b" ")
                with self.assertRaises(ValueError):
                    n.packet(k,root,pin)
