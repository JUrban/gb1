from datetime import datetime, timezone, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import context_record as c


def mock():
    line = dict(id=1, rows=[0], bbox=[0,0,20,10], role="text",
                text="abc", confidence="low", conjecture="def")
    page = dict(page="A001",model=c.MODEL,pipeline=c.PIPELINE,stage="diplomatic",
                lines=[line],image_size=[20,15])
    review = dict(review="Visible gap at end",focus=[1],context=[],changes=[],supplements=[])
    return page,review


class Context(unittest.TestCase):
    def test_patch(self):
        a,b = mock()
        b["changes"] = [dict(id=1,text="ab[…]",reason="end lost",conjecture=None)]
        result, = c.apply(a,b)
        self.assertEqual(result["text"], "ab[…]")
        self.assertNotIn("conjecture",result)
        self.assertEqual(a["lines"][0]["text"], "abc")
        self.assertEqual(a["lines"][0]["conjecture"], "def")

    def test_patch_limits(self):
        a,b = mock()
        good = dict(id=1,reason="unresolved",text="[…]")
        for bad in ([good,good],[dict(good,id=3)],[dict(good,reason="")],[dict(good,text="abc")],
                    [dict(good,bbox=[0,1,1,3])],[dict(good,text="a$")],[dict(good,confidence="guess")]):
            with self.assertRaises(ValueError):
                c.apply(a,dict(b,changes=bad))

    def test_supplements(self):
        a,b = mock()
        add = dict(after=0,bbox=[1,1,4,10],text="Q",role="margin",confidence="low",reason="omission")
        self.assertEqual(c.apply(a,dict(b,supplements=[add])),a["lines"])
        for bad in (dict(after=2),dict(bbox=[-1,2,3,5]),dict(reason="")):
            with self.assertRaises(ValueError):
                c.apply(a,dict(b,supplements=[dict(add,**bad)]))

    def test_review(self):
        first,review = mock()
        with TemporaryDirectory() as d:
            root = Path(d)
            for folder in ("first","inbox/A001","revisions"):
                (root/folder).mkdir(parents=True)
            for obj,name in (("image","image.png"),("geometry","geometry.json")):
                f = root/"inbox/A001"/name
                f.write_bytes(obj.encode())
                first[obj+"_sha256"] = c.digest(f)
            source = root/"first/A001.json"
            c.freeze(source,first)
            now = datetime.now(timezone.utc)
            deadline = now+timedelta(minutes=1)
            c.freeze(root/"assignment.json",dict(pages=["A001"],first={"A001":c.digest(source)},
                     reader_team="r1",end_utc=deadline.isoformat()))
            out = root/"revisions/A001.json"
            obj = c.assemble(root,"A001",review,now)
            c.freeze(out,obj)
            c.audit(root,"A001")
            with self.assertRaises(FileExistsError):
                c.freeze(out,obj)
            for changes in (dict(focus=[]),dict(review=""),dict(context=["A001"]),dict(context=["B002"])):
                with self.assertRaises(ValueError):
                    c.assemble(root,"A001",dict(review,**changes),now)
            for key,dt in (("A001",deadline), ("A009",now)):
                with self.assertRaises(ValueError):
                    c.assemble(root,key,review,dt)
            source.unlink()
            c.freeze(source,dict(first,page="A002"))
            with self.assertRaises(ValueError):
                c.audit(root,"A001")
