import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import proof_pass as m


class Proof(unittest.TestCase):
    def test_assignment(self):
        for reader,group in m.THIRD.items():
            self.assertNotIn(reader,(group,m.LOOK[group]))
        self.assertEqual(set(m.THIRD.values()),set(m.TEXT))
        self.assertEqual(m.window(8,{6:2,8:2,9:1,10:2}),[8])
        self.assertEqual(m.window(8,{i:1 for i in range(2,20)}),[6,7,8,9,10])
        self.assertRaises(ValueError,m.window,25,{25:1})

    def test_separate_sources(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            a,b = m.sources(base,8,"astra")
            self.assertNotEqual(a,b)
            for path,rows in ((a,{"01":dict(strict="text",best="guess"),
                                 "02":dict(strict="retained")}),
                              (b,{"01":dict(final="ink"),"02":dict(final="")})):
                path.parent.mkdir(parents=True)
                m.save_new(path,dict(page=8,rows=rows))
            rows = [dict(line=i,lm_text="optical") for i in range(3)]
            with patch.object(m,"projection",return_value=(rows,"hash")):
                now,pins = m.current(base,base,"astra",8)
                self.assertEqual(len(pins),3)
                self.assertEqual(now,{"00":"optical","01":"ink","02":"retained"})
                self.assertRaises(FileNotFoundError,m.current,base,base,"qwen",8)
                self.assertEqual(m.current(base,base,"astra",7)[1],["hash"])

    def test_fixed_checks(self):
        now = {"02":"alt","03":"neu"}
        item = dict(prediction="neu",kind="math",constraint="test",expect="dot",against="loop")
        pred = {"02":item}
        self.assertEqual(m.validate(dict(page=8,rows=pred),8,now),pred)
        good = dict(decision="open",final="alt",seen="loop",conjecture="neu")
        m.validate(dict(page=8,rows={"02":good}),8,now,pred)
        for obj in [dict(good,final="neu"),dict(good,decision="change"),dict(good,seen="")]:
            self.assertRaises(ValueError,m.validate,dict(page=8,rows={"02":obj}),8,now,pred)
        self.assertRaises(ValueError,m.validate,dict(page=8,rows={"03":good}),8,now,pred)
        self.assertRaises(ValueError,m.validate,dict(page=8,rows={"02":dict(item,against="dot")}),8,now)
