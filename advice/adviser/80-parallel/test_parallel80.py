"""Synthetic tests. No manuscripts or real server calls."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest

import parallel80 as p
import check80 as c
import answers80 as a


class Stub:
    def request(self, route, body):
        if route=="/apply-template":
            return dict(prompt="item")
        if route=="/tokenize":
            return dict(tokens=[10,20])
        if route=="/v1/chat/completions":
            return dict(choices=[dict(message=dict(content="a"),finish_reason="stop")],usage={})
        raise AssertionError()


class TestParallel(unittest.TestCase):
    def test_phrase(self):
        self.assertTrue(a.quotes("nur […] dort","Als **nur […] dort**."))
        self.assertFalse(a.quotes("nur […] dort","nur dort"))
        self.assertFalse(a.quotes("mit", "damit"))
        self.assertTrue(a.mentions("p. 90 r17–18"))
        self.assertFalse(a.mentions("p92 r17, p90 r180"))

    def setUp(self):
        rows = {(92,1):"first",(90,16):"before",(90,17):"alpha",(90,18):"beta",(90,19):"after"}
        self.s = p.sheets(rows)

    def test_isolation(self):
        first = p.decode(p.request(self.s,"first"))
        self.assertEqual(len(first["messages"]),2)
        self.assertNotIn("p90 r",first["messages"][1]["content"])
        a,b = [p.decode(p.request(self.s,k,"one reply"))["messages"] for k in ("full","reduced")]
        self.assertEqual(a[:-1],b[:-1])
        self.assertEqual(a[:2],first["messages"])
        self.assertEqual(a[2],dict(role="assistant",content="one reply"))
        self.assertEqual(a[3]["content"].replace("p90 r17 | alpha\n\np90 r18 | beta\n\n",""),b[3]["content"])
        self.assertRaises(ValueError,p.request,self.s,"first","previous")

    def test_seal(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            path = Path(d)
            requests = {"x":p.request(self.s,"first")}
            live = p.phase(Stub(),path,"one",requests,True,{})
            def replay():
                return p.phase(None,path,"one",requests,False,{})
            self.assertEqual(live,replay())
            self.assertRaises(ValueError,p.phase,None,path,"one",requests,False,{"parent":"changed"})
            f, = (path/"calls").glob("*.json")
            f.write_bytes(f.read_bytes().replace(b'"answer":"a"',b'"answer":"b"'))
            self.assertRaises(ValueError,replay)

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            body = p.request(self.s,"first")
            self.assertRaises(ValueError,p.phase,Stub(),Path(d),"one",{"x":body,"y":body},True,{})

    def test_strict_grades(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"grades.tsv"
            self.assertIsNone(c.strict(path))
            grades = "".join(f"{r}\t{dim}\tyes\trow\twhy\n" for r,dim in sorted(c.ITEMS))
            hard = "hard failure\t-\tno\trow\twhy\n"
            path.write_text(grades+hard)
            self.assertEqual(len(c.strict(path)),11)
            for value in ("",grades,hard,grades+hard*2,grades+hard.replace("no","not sure"),
                          grades.replace("yes","yesterday",1)+hard,grades+hard.replace("why","")):
                path.write_text(value)
                self.assertIsNone(c.strict(path))
