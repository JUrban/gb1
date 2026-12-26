from collections import Counter
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import native_read as m


class Reading(unittest.TestCase):
    def setUp(self):
        self.p = m.FIRST[0]
        self.client = m.Client()
        self.rows = [SimpleNamespace(key="01",now="die formel")]
        self.bodies = {a:dict(prompt="read",tag="test",system=a,images=[b"\xff\xd8\xffx"],
                              schema={},max_tokens=512) for a in m.ARMS}
        pins = {a:m.identity(self.client,q) for a,q in self.bodies.items()}
        record = dict(page=self.p,rows=["01"],order=list(m.ORDERS[0]),pins=pins)
        self.plan = dict(context=16384,records=[record])
        self.jobs = [(self.p,self.rows,self.bodies,[])]
        self.ctx = dict(default_generation_settings=dict(n_ctx=16384))

    def test_orders(self):
        counts = Counter(m.ORDERS[i%6] for i in range(73))
        self.assertEqual(len(counts),6)
        self.assertEqual(sorted(counts.values()),[12]*5+[13])

    def test_rotate_and_replay(self):
        def reply(result):
            obj = dict(page=self.p,rows={"01":dict(final=result,checks=[])})
            return dict(choices=[dict(finish_reason="stop",message=dict(content=json.dumps(obj)))])
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            replies = [self.ctx]+[reply(a) for a in m.ARMS]
            with patch.object(self.client,"check"),patch.object(self.client,"request",side_effect=replies) as req:
                trial = m.execute(root,self.plan,self.jobs,self.client)
                self.assertEqual(req.call_count,4)
            self.assertEqual(trial[1],{a:{"read":1} for a in m.ARMS})
            for a in m.ARMS:
                file = root/a/f"answers/p{self.p:03d}.json"
                self.assertEqual(json.loads(file.read_bytes())["rows"]["01"]["final"],a)
            replay = m.Client(replay=True)
            self.assertEqual(trial,m.execute(root,self.plan,self.jobs,replay))
            with self.assertRaises(ValueError):
                m.execute(root,self.plan,self.jobs,self.client_mock())
            next((root/"guided/requests").glob("*.json")).unlink()
            with self.assertRaises(FileNotFoundError):
                m.execute(root,self.plan,self.jobs,replay)

    @staticmethod
    def client_mock():
        c = m.Client()
        c.check = lambda:None
        return c

    def test_guard_before_generation(self):
        with tempfile.TemporaryDirectory() as td,patch.object(self.client,"check"), \
             patch.object(self.client,"request",return_value=self.ctx) as req:
            root = Path(td)
            with self.assertRaises(ValueError):
                m.execute(root,dict(self.plan,context=8192),self.jobs,self.client)
            self.assertFalse((root/"plan.json").exists())
            self.plan["records"][0]["pins"][m.ARMS[0]][0] = "unknown"
            with self.assertRaises(ValueError):
                m.execute(root,self.plan,self.jobs,self.client)
            self.assertEqual([r.args[0] for r in req.call_args_list],["/props"]*2)
