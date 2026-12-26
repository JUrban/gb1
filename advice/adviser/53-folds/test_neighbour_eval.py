"""Synthetic per-row accounting, gate and exact integer boundaries for paired contexts."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import neighbour_eval as v
from project_fold import write


class Score(unittest.TestCase):
    def test_decision(self):
        main = dict(optical=102,full=90,first=92)
        part = dict(full=60,first=63)
        err = dict(main=main,main3=part,main4=dict(full=30,first=29))
        base = dict(full=dict(prompt=100,generated=100,fallback=0),first=dict(prompt=70,generated=105,fallback=0))
        self.assertTrue(v.qualifies(err,base))
        for shift in (dict(prompt=71),dict(generated=106),dict(fallback=1)):
            self.assertFalse(v.qualifies(err,dict(base,first={**base["first"], **shift})))
        for key in ("main3","main4"):
            self.assertFalse(v.qualifies(dict(err,**{key:dict(full=60,first=64)}),base))
        for shift in (dict(optical=101),dict(full=89)):
            self.assertFalse(v.qualifies(dict(err,main={**main,**shift}),base))

    def test_scores(self):
        data = {3:[dict(line=0,lm_text="also ¤"), dict(line=1,lm_text="¤")],
                4:[dict(line=0,lm_text="a")]}
        def page(p,arm):
            return dict(page=p,arm=arm,changes={"00":dict(strict="ist")} if arm=="first" else {},
                        calls=[dict(targets=[0],status="read",attempts=[dict(seconds=2,
                                   usage=dict(prompt_tokens=201,completion_tokens=13))])])
        pages = [page(p,arm) for p in data for arm in v.ARMS]
        outputs, targets, costs = v.collect(data,pages)
        d = v.measure({3,4},{(3,0):"ist",(3,1):"auch"},outputs,targets)
        self.assertEqual(d["errors"],dict(first=1,full=3,optical=3))
        self.assertEqual(d["formulas_vs_optical"]["first"]["removed"],1)
        self.assertEqual(d["scored_targets"],1)
        self.assertEqual(costs["first"]["generated"],26)
        self.assertEqual(d["comparisons"]["first_vs_full"]["unscored_pages"],1)
        with self.assertRaises(ValueError):
            v.collect(data,pages[:-1])
        pages[0]["changes"]["01"] = dict(strict="zwei")
        with self.assertRaises(ValueError):
            v.collect(data,pages)

    def test_reference_fields(self):
        p = min(v.panels()["main"])
        with TemporaryDirectory() as d:
            root = Path(d)
            (root/"readings_a1c").mkdir()
            line = dict(spec="T",align="hand",text="rot",approx=False,lm_text="alt")
            rows = [dict(line,line=0),dict(line,line=1,approx=True),dict(line,line=2,text=None,spec="U")]
            key = f"p{p:03d}"
            write(root/"readings_a1c"/(key+".json"),dict(page=key,lines=rows))
            self.assertEqual(v.references(root,p,rows),{0:"rot"})
            with self.assertRaises(ValueError):
                v.references(root,p,rows[::-1])
            with self.assertRaises(ValueError):
                v.references(root,25,[])

    def test_gate(self):
        pages = v.panels()
        self.assertEqual({k:len(r) for k,r in pages.items()},dict(main=35,main3=23,main4=12,all=38,pilot=3))
        with patch.object(v,"blind",side_effect=[({},[],1.0),ValueError("not sealed")]), \
                patch.object(v,"references",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"not sealed"):
                v.evaluate(Path("."),[],[])
