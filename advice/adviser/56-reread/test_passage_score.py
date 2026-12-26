from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import passage_score as ps


class Scoring(unittest.TestCase):
    def test_strict_separate_from_draft(self):
        first = {"01":"so","02":"ist","03":"das"}
        answers = dict(draft={"readings":{"01":"es","02":" "}},
                       text={"02":dict(strict="war",best="wird")},look={"02":dict(final="ist")})
        stages = ps.stages(first,answers)
        self.assertEqual(stages["01"],dict(draft="es",strict="so",best="so",ink="so"))
        self.assertEqual(stages["02"],dict(draft="ist",strict="war",best="wird",ink="ist"))
        self.assertEqual(set(stages["03"].values()),{"das"})
        answers["draft"] = {}
        self.assertEqual(ps.stages(first,answers)["01"]["draft"],"so")
        answers["draft"] = {"readings":{"04":"foo"}}
        self.assertRaises(ValueError,ps.stages,first,answers)

    def test_ceiling(self):
        values = dict(draft="so ist",strict="er war",best="es ist",ink="so war")
        metric = {k:ps.word_edits("so ist",v) for k,v in values.items()}
        for floor in (0,1):
            o = ps.additions(values,metric,floor,dict(errors=2))
            self.assertEqual((o["with_draft"],o["without_draft"],o["draft_beats_optical"]),(0,1,floor))
            self.assertEqual(o["extra_from_draft"],1)

    def test_missing_arm_prevents_scoring(self):
        with tempfile.TemporaryDirectory() as td,patch.object(ps,"primary") as previous:
            root = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                ps.evaluate(root,root,root)
            previous.assert_not_called()

    def test_synthetic_receipts(self):
        from reader_ledger import record
        from qwen_local import save_new
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            base,ledger = root/"test",root/"ledger"
            source = root/"source"
            source.write_bytes(b"synthetic")
            for arm in ps.ARMS:
                for stage in ps.STAGES:
                    run = "q4-passage-"+arm+"-"+stage
                    work = base/arm/"pilot"/(stage+"-log")
                    outputs = []
                    def store(path,obj):
                        save_new(path,obj)
                        outputs.append(path.relative_to(root))
                        return ps.digest(path.read_bytes())
                    pages = {}
                    for p in ps.FIRST:
                        folder = base/arm/stage
                        if stage=="look":
                            folder = base/arm/f"pilot/look/f{ps.roster()[1][p]}"
                        ans = folder/f"answers/p{p:03d}.json"
                        answer = store(ans,dict(page=p,rows={}))
                        marker = store(work/f"pages/p{p:03d}.json",
                                       dict(answer=answer,decisions=[dict(status="read")]))
                        pages[str(p)] = dict(answer=answer,receipt=marker)
                    store(work/"sealed.json",dict(mode=ps.VERSION+arm,pages=pages,counts={"read":12}))
                    identity = dict(run=run,model="example",pipeline="test",revision="dummy")
                    record(root,ledger,identity,"batch",["source"],outputs)
            packets,calls,pins = ps.outcomes(root,base,ledger)
            self.assertEqual(len(pins),6)
            self.assertEqual(sum(v["read"] for v in calls.values()),72)
            self.assertEqual(set(packets["immediate"][ps.FIRST[0]]),set(ps.STAGES))
            ans.write_bytes(b"changed")
            with patch.object(ps,"primary") as previous,self.assertRaises(ValueError):
                ps.evaluate(root,base,ledger)
            previous.assert_not_called()
