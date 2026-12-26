from collections import Counter
import tempfile
from pathlib import Path
import tarfile
from io import BytesIO
import unittest

import receive as r
import score_letters as s


class Exchange(unittest.TestCase):
    def test_digest_before_content(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"test"
            p.write_bytes(b"synthetic")
            self.assertEqual(r.verified(p,r.sha(b"synthetic")),b"synthetic")
            self.assertRaises(ValueError,r.verified,p,r.sha(b"changed"))

    def test_archive_shape(self):
        def archive(names):
            buf = BytesIO()
            with tarfile.open(fileobj=buf,mode="w") as t:
                for n in names:
                    t.addfile(tarfile.TarInfo(n))
            return buf.getvalue()
        self.assertEqual(set(r.unpack(archive(["./rows_v1/"+n for n in r.MEMBERS]))),r.MEMBERS)
        for extra in ("../x","INDEX.json","/rows/B001.json","rows/B064.json"):
            self.assertRaises(ValueError,r.unpack,archive([*r.MEMBERS,extra]))
        self.assertRaises(ValueError,r.unpack,archive(["INDEX.json"]))

    def test_letter_preservation_and_collision(self):
        self.assertEqual(s.symbol(r"\mathfrak{a}"),"FRa")
        pair = dict(collator="FRa",second="a")
        self.assertEqual(s.choice("FRa",pair),"collator")
        self.assertEqual(s.choice("b",pair),"third")
        self.assertEqual(s.choice(None,pair),"abstain")
        self.assertEqual(s.choice("a",{k:s.fold(v) for k,v in pair.items()}),"both")
        self.assertEqual(s.complete(["second","third"]),"mixed")
        self.assertEqual(s.complete(["abstain","second"]),"abstain")

    def test_verdict_and_policy(self):
        vote = dict(asked=True,verdict_of_the_question="second",judge_for_the_row="second",certainty=60)
        c = Counter()
        for v in ("collator","second","third","abstain"):
            s.tally(c,[v,v],vote)
        self.assertEqual((c["row_gain"],c["row_loss"],c["row_decided_with_verdict"]),(1,1,2))
        self.assertEqual((c["row_verdict_available"],c["row_agrees_with_verdict"]),(3,1))
        for change in (dict(certainty=59),dict(judge_for_the_row="collator"),
                       dict(verdict_of_the_question=None),dict(asked=False,judge_for_the_row=None,certainty=None)):
            c = Counter()
            s.tally(c,["second"],dict(vote,**change))
            self.assertEqual(c["applied_rows"],0)

    def test_locate_or_abstain(self):
        d = dict(lines=[dict(id=1,text=r"⟦$x$⟧ $x+\mathfrak{y}$")])
        p = dict(status="located",kind="joined",axis="letters",flags=[],target=[1,2,2])
        self.assertEqual(s.extract(d,p,"all"),"FRy")
        self.assertIsNone(s.extract(d,p,"both"))
        self.assertIsNone(s.extract(d,dict(p,status="abstain"),"all"))
        self.assertRaises(ValueError,s.extract,d,dict(p,flags=["doubt"]),"all")
