from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import lookup as m


class Lookup(unittest.TestCase):
    def setUp(self):
        self.rows = [SimpleNamespace(key="01",now="die formel"),
                     SimpleNamespace(key="02",now="so ist")]
        self.draft = dict(readings={"01":"die folge","02":"und aussagen"},
                          tests=[dict(row="01",rival="satz")])
        self.labels = "formel alt es so satz folge aussage und".split()
        self.bank = {k:[Path(k)] for k in self.labels}
        self.base = [(k,Path(k)) for k in self.labels[:4]]

    def test_exact_and_protect(self):
        selected = m.select(self.rows,self.draft,self.bank,self.base)
        self.assertEqual([w for w,_ in selected],["formel","und","satz","so"])
        self.assertEqual(m.select(self.rows,{},self.bank,self.base),self.base)
        self.assertEqual(m.select(self.rows,self.draft,self.bank,[]),[])
        del self.bank["und"]
        selected = m.select(self.rows,self.draft,self.bank,selected[:1]+[self.base[1]])
        self.assertEqual([w for w,_ in selected],["aussage","satz"])
        protected = [("satz",Path("satz"))]
        self.assertEqual(m.select(self.rows,self.draft,self.bank,protected),protected)

    def test_labels_and_images_together(self):
        old = [("alt",None)]
        new = [("neu",None)]
        req = dict(images=[b"strip",b"alt"],prompt="x Labels in order: alt. y",system="unchanged")
        with patch.object(m.look,"_gallery_sheet",side_effect=lambda x:x[0][0].encode()):
            revised = m.revise(req,old,new)
            self.assertEqual(revised,dict(req,images=[b"strip",b"neu"],prompt="x Labels in order: neu. y"))
            self.assertIs(m.revise(req,old,old),req)
            self.assertRaises(ValueError,m.revise,dict(req,prompt="empty"),old,new)
            self.assertRaises(ValueError,m.revise,dict(req,images=[b"wrong"]),old,new)
        self.assertEqual(m.pair_order(0),m.pair_order(1)[::-1])

    def test_replay_shared_and_paired(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            client = m.lp.Client()
            page = m.FIRST[0]
            job = lambda q:dict(system="read",prompt=q,tag="test",images=[b"\xff\xd8\xffx"],
                                schema={},max_tokens=512)
            bodies = dict(repeat=job("old"),target=job("new"))
            seeds = {k:m.lp.identity(client,q) for k,q in bodies.items()}
            row = self.rows[0]
            item = dict(page=page,keys=[row.key],changed=True,pins=seeds)
            jobs = [(item,[row],bodies,{}),(dict(item,keys=["02"],changed=False),
                                          [self.rows[1]],bodies,{"02":dict(final="so",checks=[])})]
            obj = dict(page=page,rows={"01":dict(final="formel",checks=[])})
            import json
            reply = dict(choices=[dict(finish_reason="stop",message=dict(content=json.dumps(obj)))])
            with patch.object(client,"check"),patch.object(m,"size",return_value=dict(calls=2)), \
                 patch.object(client,"request",return_value=reply) as request:
                trial = m.execute(root,{},jobs,client)
                self.assertEqual(request.call_count,2)
            self.assertEqual(trial[2]["target"],{"read":1,"shared":1})
            self.assertEqual(trial,m.execute(root,{},jobs,m.lp.Client(replay=True)))
            next((root/"repeat/requests").glob("*.json")).unlink()
            with self.assertRaises(FileNotFoundError):
                m.execute(root,{},jobs,m.lp.Client(replay=True))
