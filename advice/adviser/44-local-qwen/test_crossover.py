from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

import crossover as cross
from test_serial_read import sample


class Crossover(unittest.TestCase):
    def test_disjoint_and_balanced(self):
        jobs = sample()
        excluded = set(cross.serial.select(jobs))
        settings, _ = cross.plan(jobs)
        self.assertEqual(settings, cross.plan(jobs[::-1])[0])
        def h(s):
            return sha256(("crossover-v1/"+s).encode()).hexdigest()
        sites = {(i%16,i//16) for i in range(170)} - {k[:2] for k in excluded}
        chosen = sorted(sites,key=lambda k:h("%s/%s" % k))[:64]
        self.assertEqual(len(settings["rounds"]),32)
        for i,r in enumerate(settings["rounds"]):
            self.assertEqual(r["block"],1+i//4)
            self.assertEqual(r["arm"],"SDDSDSSD"[i%8])
            self.assertEqual(r["run"],1+(i//2)%2)
            loc = chosen[8*(i//4):8*(i//4+1)]
            expect = sorted([(*k,rev) for k in loc for rev in (False,True)],
                            key=lambda k:h("%d/%d/%d/%d"%(r["run"],*k)))
            self.assertEqual([tuple(q["address"]) for q in r["items"]],expect)

    def test_modified_body_rejected_before_network(self):
        client = cross.Timed({"bodies":["bogus"]},0)
        with patch.object(cross.reader.Reader,"request") as send:
            with self.assertRaisesRegex(ValueError,"body"):
                client.request("/v1/chat/completions",b"{}")
            send.assert_not_called()

    def test_intervals(self):
        spec = dict(arm="S", items=[dict(address=[1,2,True],bodies=["a","b"])])
        row = dict(page=1,row=2,reverse=True,condition="image",call=dict(sha256="b"),ceiling=256)
        result = dict(ns=6,rows=[row],intervals=[[[1,2,"a"],[3,5,"b"]]])
        self.assertEqual(cross.audit(spec,result),1)
        for intervals in ([[1,2,"wrong"],[3,5,"b"]], [[3,5,"b"]], [[1,2,"a"],[1,5,"b"]], [[1,2,"a"],[3,7,"b"]]):
            with self.assertRaises(ValueError):
                cross.audit(spec,dict(result,intervals=[intervals]))

    def test_fresh_calls_and_offline_replay(self):
        def answer(route,body):
            time.sleep(.002)
            return dict(choices=[dict(finish_reason="stop",message={"content":'{"pick":"X"}'})],
                        usage=dict(prompt_tokens=7,completion_tokens=5),timings=dict(cache_n=0))
        with TemporaryDirectory() as d, patch.object(cross.reader,"jobs",return_value=sample()), \
                patch.object(cross.reader.Reader,"check"), redirect_stdout(StringIO()):
            out = Path(d)/"fresh"
            with patch.object(cross.reader.Reader,"request",side_effect=answer) as send:
                frozen = cross.study(None,out,"read")
                self.assertEqual(send.call_count,512)
                with self.assertRaises(FileExistsError):
                    cross.study(None,out,"read")
            with patch.object(cross.reader.Reader,"request",side_effect=AssertionError):
                self.assertEqual(frozen,cross.study(None,out,"replay"))
            files = list((out/"rounds").glob("*/requests/*.json"))
            self.assertEqual(len(files),512)
            self.assertEqual(len(set(p.name for p in files)),128)
            files[-1].write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError,"seal"):
                cross.study(None,out,"replay")
