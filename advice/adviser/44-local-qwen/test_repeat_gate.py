from datetime import timedelta
from pathlib import Path
import unittest
from unittest.mock import patch

import repeat_gate as gate
import repeat_eval as score
import test_paired_adapter as sample


class Gate(unittest.TestCase):
    def setUp(self):
        self.plan = gate.plan()
        self.end = gate.utc(gate.STOP)
        self.work = gate.queues(self.plan)
        self.all = {t:set(jobs) for t,jobs in self.work.items()}

    def test_complete_even_before_deadline(self):
        allowed,info = gate.closed(self.plan,self.all,self.end-timedelta(seconds=10))
        self.assertEqual(len(allowed),179)
        self.assertEqual(info["expansion_groups"],9)
        self.assertTrue(info["audit_complete"])
        self.assertEqual(info["unpooled"],0)
        pairs = [(score.table(self.plan,t,g,p),p) for t,g,p in allowed]
        self.assertEqual(len(set(pairs)),179)

    def test_unfinished_queue(self):
        self.all["r3"].remove(self.work["r3"][-1])
        with self.assertRaisesRegex(ValueError,"open"):
            gate.closed(self.plan,self.all,self.end-timedelta(seconds=1))
        allowed,info = gate.closed(self.plan,self.all,self.end)
        self.assertEqual(info["expansion_groups"],8)
        self.assertEqual(len(allowed),172)
        self.assertEqual(info["unpooled"],6)

    def test_hole_invalid_at_deadline(self):
        self.all["r4"].remove(self.work["r4"][3])
        with self.assertRaisesRegex(ValueError,"Gap"):
            gate.closed(self.plan,self.all,self.end)

    def test_partial_audit_produces_no_score(self):
        self.all["r2"] = set(self.work["r2"][:1])
        allowed,info = gate.closed(self.plan,self.all,self.end)
        self.assertEqual(len(allowed),0)
        self.assertFalse(info["audit_complete"])

    def test_no_primary_results_before_closure(self):
        with patch.object(score,"roster",side_effect=ValueError("open")), \
             patch.object(score.primary,"evaluate",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"open"):
                score.evaluate(None,None,None,Path("nonexistent.json"))

    def test_artificial_record_projection(self):
        fixture = sample.Adapter()
        fixture.setUp()
        raw = fixture.blobs()
        pins = sample.Bindings(rows=2, **{k:sample.digest(v) for k,v in raw.items()})
        later = fixture.diplomatic
        later["pipeline"] = gate.PIPELINE
        later["lines"][0]["conjecture"] = "unused"
        counts = score.content("B001",pins,raw,sample.encoded(later))
        self.assertEqual(counts["single"]["words_all_same"],1)
        self.assertEqual(counts["all"]["exclude_nontext"],1)
        self.assertEqual(counts["repeat_supplemental"]["nonblank"],1)
        self.assertNotIn("unused",str(counts))
        later["image_size"][0] += 1
        with self.assertRaisesRegex(ValueError,"size"):
            score.content("B001",pins,raw,sample.encoded(later))

    def test_extra_roles_are_repeat_only(self):
        for role,mapped in (("deletion","cancellation"),("exercise","other_text"),
                            ("fragment","other_text"),("revision","nontext"),("group","nontext")):
            line = dict(id=1,rows=[0],text="wort",role=role,confidence="medium",bbox=[1,1,3,3])
            _,values = score.convert(dict(image_size=[4,4],lines=[line]),[4,4])
            self.assertEqual(values[1].role,mapped)
            self.assertNotIn(role,score.ROLE_MAP)
        line["role"] = "unmapped"
        with self.assertRaisesRegex(ValueError,"Unknown role"):
            score.convert(dict(image_size=[4,4],lines=[line]),[4,4])
