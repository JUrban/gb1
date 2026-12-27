"""Artificial positions, masking and archived answers substituted temporarily for inference."""
import contextlib
import io
import json
from itertools import product
from pathlib import Path
import tempfile
import unittest

import read92 as r
import repair92 as m
import score92 as s
import audit92 as audit


class TestEndings(unittest.TestCase):
    def test_isolation(self):
        c = dict(root="jed",left=["|","a"],same=["b"],next=["|","c"],other=["|","d"])
        self.assertEqual([r.request(c,a)["prompt"] for a in r.ARMS],
                         ["| a jed_","| a jed_ b","| a jed_ b | c","| a jed_ b | d"])
        self.assertRaises(ValueError,r.request,dict(c,same=["diese"]),"row")
        self.assertRaises(ValueError,r.request,dict(c,other=None),"other")

    def test_malformed(self):
        obj = dict(governor="-",reason="-",ending="er")
        reply = dict(finish="stop",content=json.dumps(obj))
        self.assertEqual(r.choose(reply),"er")
        for bad in (dict(reply,finish="length"),dict(reply,content=""),{},
                    dict(reply,content=json.dumps(dict(obj,ending="jeder"))),
                    dict(reply,content=json.dumps(dict(obj,address="a")))):
            self.assertIsNone(r.choose(bad))

    def test_all_alignments(self):
        self.assertEqual(m.positions(["a","a"],["a"],0),{0,None})
        self.assertEqual(m.positions(["a"],["a","a"],0),{0,1})
        sequences=[x for n in range(4) for x in product("ab",repeat=n)]
        for a,b in product(sequences,repeat=2):
            for i in range(len(a)):
                self.assertEqual(m.positions(a,b,i),audit.alternate_positions(a,b,i))

    def test_gain_loss(self):
        base = dict(id="8.1.0",root="jed",truth="jeder")
        cards = [base,dict(id="8.1.1",root="dies",truth="diese")]
        result = m.intervention(cards,["jeder","diesem"],{(8,1):dict(ref=["jeder","diese"],a1=["jede","diese"])},"a1")
        self.assertEqual([result[k] for k in ("fixed","broken","before_errors","after_errors","rows")],[1,1,1,1,1])
        result = m.intervention([base],[None],{(8,1):dict(ref=["jeder"],a1=["jede"])},"a1")
        self.assertEqual(result["invalid_keep"],1)
        self.assertEqual(result["after_errors"],1)

    def test_full_replay(self):
        key=m.panel()
        cards,source=r.inputs()
        client=r.Ask(r.VerifyCache(r.PORT,r.ALIAS,reasoning_budget=r.BUDGET),None)
        plan=[]
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)
            hashes=[]
            for j,(i,arm) in enumerate(r.jobs(cards)):
                pin=r.digest(client.body(**r.request(cards[i],arm)))
                plan.append(dict(index=i,arm=arm,pin=pin))
                w=key[i]["row" if arm=="other" else arm]
                suffix=w[len(cards[i]["root"]):]
                path=t/"calls"/(f"{j:03d}-"+pin+".json")
                content=json.dumps(dict(governor="-",reason="synthetic",ending=suffix))
                r.save_new(path,dict(model=r.ALIAS,request=pin,position=j,content=content,finish="stop"))
                hashes.append(r.digest(path.read_bytes()))
            identity=r.lock(t/"plan.json",dict(version="ending92-v1",model=r.ALIAS,masked=source,records=plan),True)
            self.assertEqual(identity,s.PLAN)
            sizes={j["pin"]:[100,r.ANSWER+r.BUDGET] for j in plan}
            sizing=r.lock(t/"sizes.json",dict(plan=identity,sizes=sizes),True)
            r.lock(t/"sealed.json",dict(plan=identity,sizes=sizing,replies=hashes),True)
            with contextlib.redirect_stdout(io.StringIO()):
                result=s.score(*r.run(t,"replay"))
                path.write_bytes(path.read_bytes()+b" ")
                self.assertRaises(ValueError,r.run,t,"replay")
            self.assertEqual(result["overall"]["correct"],dict(left=49,row=68,ahead=67))
            change=result["contrasts"]["row_vs_left"]
            self.assertEqual((change["gained"],change["lost"],change["better_pages"],change["worse_pages"]),(22,3,20,2))
            self.assertEqual(result["contrasts"]["ahead_vs_other"]["lost"],1)
            self.assertEqual(result["repair"],json.loads((r.HERE/"repair91.json").read_bytes()))


if __name__=="__main__":
    unittest.main()
