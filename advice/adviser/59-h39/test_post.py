from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from export_votes import IDS, PANEL, emit, side, tab
from items import digest, encode
import judge
import post
from test_h39 import sample, reply


class Export(unittest.TestCase):
    def test_return_to_new_work_folder(self):
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work)/"returns"/"ink"
            rows = dict.fromkeys(IDS,"missing")
            streams = [("q4_ink","a"*64,rows)]
            first = emit(dest,streams)
            self.assertEqual((dest/"q4_ink.tsv").read_bytes(),tab(rows))
            self.assertEqual(emit(dest,streams),first)
            rows[IDS[0]] = "A"
            with self.assertRaises(ValueError):
                emit(dest,streams)

    def test_strict_files(self):
        rows = dict.fromkeys(IDS,"missing")
        self.assertEqual(len(tab(rows).splitlines()),136)
        with self.assertRaises(ValueError):
            tab(dict(rows,i0001="unexpected"))
        with self.assertRaises(ValueError):
            tab(dict(rows,i0136="B"))
        self.assertEqual([side(x) for x in [None,-1,0,1]],["missing","B","tie","A"])
        with self.assertRaises(ValueError):
            side(float("nan"))

    def test_reconstruct_and_detect_change(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root/"ink"
            (src/"cache").mkdir(parents=True)
            keys = [digest(str(j).encode()) for j in (0,1)]
            plan = dict(arm="ink",model=judge.ALIAS,archive=PANEL,limit=judge.LIMIT,
                        budget=judge.BUDGET,items=dict.fromkeys(IDS,keys))
            (src/"plan.json").write_bytes(encode(plan))
            h = digest(encode(plan))
            logs = []
            for j,key in enumerate(keys):
                rec = dict(model=judge.ALIAS,key=key,finish="stop",content=encode(reply("XY"[j])).decode())
                path = src/"cache"/(key+".json")
                path.write_bytes(encode(rec))
                logs.append(dict(status="read",request=key,reply=digest(encode(rec))))
            items = {k:sample(uid=k) for k in IDS}
            for k in IDS[:71]:
                it = items[k]
                items[k] = type(it)(k,("Seite","Seiten"),it.text,it.strips,it.sheet)
            v = {k:dict(orders=logs,vote="AB"[it.order(0)[0]]) for k,it in items.items()}
            out = dict(items=v,plan=h,arm="ink")
            (src/"votes.json").write_bytes(encode(out))
            with patch.dict(post.PLANS,ink=h),patch.object(post,"prepare",return_value=(items,None,None)):
                rows,report = post.verified_arm(root,"ink")
                self.assertEqual(report["counts"]["endings"]["choice"],71)
                self.assertEqual(len(rows),135)
                out["items"][IDS[0]]["vote"] = "missing"
                (src/"votes.json").write_bytes(encode(out))
                with self.assertRaises(ValueError):
                    post.verified_arm(root,"ink")
