"""Synthetic comparisons and a replay on simulated replies. No inference."""
from pathlib import Path
import json
import os
import shutil
import tempfile
import unittest

import read97 as r
import score97 as s


def reply(value,mode="ink",visible=None):
    if visible is None:
        visible="unclear" if mode=="ink" else "no image"
    fields=dict(syntax="a",grammar=value,rival="b",location="-",visible=visible,literal=value)
    return dict(content=json.dumps(fields),finish="stop")


class TestOrder(unittest.TestCase):
    def test_map(self):
        a,b=[s.parse(reply(k,visible=k),"ink") for k in ("A","B")]
        for direction,short,long in [("add","a1","final"),("drop","final","a1")]:
            self.assertEqual(s.pair(a,b,direction)["literal"],short)
            self.assertEqual(s.pair(b,a,direction)["literal"],long)
            self.assertEqual(s.pair(a,a,direction)["literal"],"order_differs")
            self.assertEqual(s.pair(b,None,direction)["literal"],"invalid")
            self.assertEqual(s.pair(a,b,direction)["visible"],short)

    def test_abstain(self):
        x=s.parse(reply("open"),"ink")
        self.assertEqual(s.pair(x,x,"drop")["literal"],"open")
        self.assertIsNone(s.parse(reply("B",visible="A"),"text"))
        self.assertIsNone(s.parse(reply("not sure"),"ink"))
        self.assertIsNone(s.parse(dict(reply("B"),finish="length"),"ink"))
        self.assertIsNone(s.parse(dict(content="{}",finish="stop"),"ink"))

    def test_mask(self):
        a,b=["mit","gute","Worten."],["mit","guten","Worte."]
        t=list(r.panel.select(a,b))
        self.assertEqual(len(t),2)
        self.assertEqual(r.line(a,b,t,t[0]),("mit [TARGET] [OTHER].",["gute","guten"]))
        self.assertEqual(r.line(a,b,t,t[1]),("mit [OTHER] [TARGET].",["Worte","Worten"]))
        c=dict(text="mit [TARGET] [OTHER].",words=["gute","guten"],image=b"ink")
        short=r.request(c,"ink",0)
        long=r.request(c,"text",1)
        self.assertEqual(json.loads(short["prompt"])["A"],json.loads(long["prompt"])["B"])
        self.assertEqual((short["images"],long["images"]),([b"ink"],[]))

    def test_archive(self):
        cases=[]
        for p,l,_,_,a,b,sites,_ in r.panel.decisions():
            for site in sites:
                _,words=r.line(a,b,sites,site)
                cases.append(dict(key=(p,l,site.i,site.j),words=words,source=site.direction))
        jobs=[]
        replies=[]
        for i,c in enumerate(cases):
            for m in r.MODES:
                for v in (0,1):
                    jobs.append(dict(case=i,view=m,reverse=v))
                    code="AB"[v if c["source"]=="add" else 1-v]
                    replies.append(reply(code,m,code if m=="ink" else "no image"))
        all_switch=s.evaluate(cases,jobs,replies,"fake")
        primary=all_switch["groups"]["primary"]["rules"]
        for k in ("text","ink","visible","both"):
            self.assertEqual(primary[k],primary["always"])
        self.assertEqual((primary["ink"]["fix"],primary["ink"]["harm"],primary["ink"]["tie"]),(10,56,3))
        self.assertEqual(primary["ink"]["fold_net"],[-17,-21,-8])
        self.assertEqual(primary["ink_only"],primary["keep"])
        same=s.evaluate(cases,jobs,[reply("A",j["view"]) for j in jobs],"fake")
        self.assertEqual(same["groups"]["primary"]["rules"]["ink"],primary["keep"])

    def test_missing_seal(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                s.audit(Path(d),Path(d))

    @unittest.skipUnless(os.environ.get("ENDINGS97_HOST"),"requires local page crops and saved request plan")
    def test_synthetic_replay(self):
        source=Path(os.environ["ENDINGS97_HOST"])
        root=Path(os.environ["ENDINGS97_ROOT"])
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)
            for name in ("plan.json","sizes.json"):
                shutil.copyfile(source/name,dest/name)
            plan=r.decode((dest/"plan.json").read_bytes())["records"]
            hashes=[]
            for j,item in enumerate(plan):
                pin=item["pin"]
                path=dest/"calls"/(f"{j:03d}-"+pin+".json")
                r.save_new(path,dict(model=r.ALIAS,position=j,request=pin,**reply("open",item["view"])))
                hashes.append(r.digest(path.read_bytes()))
            r.save_new(dest/"sealed.json",dict(plan=s.PLAN,sizes=s.SIZES,replies=hashes))
            result=s.audit(root,dest)
            self.assertEqual(result["invalid_replies"],0)
            self.assertEqual(result["groups"]["primary"]["rules"]["ink"]["errors"],466)
            path.write_bytes(path.read_bytes()+b" ")
            self.assertRaises(ValueError,s.audit,root,dest)


if __name__=="__main__":
    unittest.main()
