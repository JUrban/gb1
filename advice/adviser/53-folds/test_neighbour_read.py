"""Paired reader tests with synthetic addresses, including retry and seal checks."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import neighbour_read as r
from choice import Failed
from neighbours import questions, request_digests
from qwen_local import encoded
from test_neighbours import fixture


def mini():
    folder = fixture(11)
    ask = r.Ask(r.Client(True),None)
    order, jobs = [], {}
    pairs = questions(11,folder,"read")
    for arm in r.ARMS:
        work = [(t,opts[arm]) for t,opts in pairs]
        jobs[11,arm] = work
        calls = [dict(targets=list(t),bodies=request_digests(req,ask)) for t,req in work]
        order.append(dict(page=11,arm=arm,source="abc",calls=calls))
    return dict(fold=3,orders=order,rows=len(folder["lines"])),jobs


class Stub(r.Client):
    def __init__(self,status):
        super().__init__()
        self.status = status
        self.calls = []

    def check(self):
        pass

    def request(self, route, body):
        req = r.decode(body)
        self.calls.append(req["max_tokens"])
        usage = dict(prompt_tokens=21,completion_tokens=8)
        if self.status == "length" or req["max_tokens"] == 4648:
            raise Failed("length",usage)
        tags = req["response_format"]["json_schema"]["schema"]["required"]
        answer = {k:dict(strict="neu",best="",changes=[]) for k in tags} if self.status == "read" else {}
        choice = dict(finish_reason="stop",message=dict(content=encoded(answer).decode()))
        return dict(choices=[choice],usage=usage)


class Measure:
    def __init__(self,n):
        self.n = n

    def text_size(self,**params):
        return request_digests(params,r.Ask(r.Client(True),None))[1],self.n,6144


class Reader(unittest.TestCase):
    def test_sizing(self):
        plan,jobs = mini()
        good = r.sizing(plan,jobs,Measure(10240))
        self.assertEqual(good["tokens"],dict(full=[10240]*2,first=[10240]*2))
        for bad in (0,-1,10241):
            with self.assertRaises(ValueError):
                r.sizing(plan,jobs,Measure(bad))

    def test_roundtrip(self):
        plan,jobs = mini()
        sizes = r.sizing(plan,jobs,Measure(21))
        for status in ("length","validation","read"):
            with TemporaryDirectory() as d, redirect_stdout(StringIO()):
                out = Path(d)/"new"
                s = Stub(status)
                args = (plan,jobs,sizes)
                live = r.execute(out,s,*args)
                self.assertEqual(sorted(s.calls),[4648]*4+[6144]*4)
                for page in live[0]:
                    self.assertEqual([x["status"] for x in page["calls"]],[status,status])
                    self.assertEqual(len(page["changes"]),7 if status=="read" else 0)
                with self.assertRaises(FileExistsError):
                    r.execute(out,s,*args)
                with patch.object(r.Client,"request",side_effect=AssertionError):
                    self.assertEqual(live,r.execute(out,r.Client(True),*args))
                    first = next((out/"first/failed").glob("*.json"))
                    first.write_bytes(first.read_bytes()+b" ")
                    with self.assertRaises(ValueError):
                        r.execute(out,r.Client(True),*args)

    def test_unplanned(self):
        plan,jobs = mini()
        sizes = r.sizing(plan,jobs,Measure(21))
        plan["orders"][0]["calls"][0]["bodies"].reverse()
        with TemporaryDirectory() as d, self.assertRaises(ValueError):
            r.execute(Path(d)/"new",Stub("read"),plan,jobs,sizes)
