from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import material
from roster import roster, FIRST, LOOK, TEXT, RESERVED, projection, text, save_new
from qwen_text import page_rows


class Materials(unittest.TestCase):
    def test_isolation(self):
        _,held = roster()
        self.assertEqual(len(FIRST),12)
        self.assertFalse(RESERVED.intersection(held))
        for team,parent in LOOK.items():
            self.assertTrue(set(TEXT[team]).isdisjoint(TEXT[parent]))
            self.assertEqual(LOOK[parent],team)
        with self.assertRaises(KeyError):
            projection(Path("."),min(RESERVED))

    def test_exclude_answer_and_evidence_fields(self):
        with tempfile.TemporaryDirectory() as td:
            data = Path(td)
            folder = data/"cv/a1_lmb"
            group = roster()[0][1]
            model = "models/cv/a1_f1/last.pt"
            save_new(folder/"fold_1.json",dict(model=model,pages=group,fold=1,blind=True,lm="models/cv/lmb_f1"))
            row = dict(line=0,text="secret",greedy="gh",lm_text="geh",confidence="secret",
                       nbest=[dict(text="geh"),dict(text="geht",label="secret")])
            item = dict(blind=True,page="p008",model=model,heldout=group+sorted(RESERVED),lines=[row])
            path = folder/"p008.json"
            save_new(path,item)
            clean,_ = projection(data,8)
            self.assertNotIn("secret",str(clean))
            self.assertIn("geht",page_rows(text(8,clean).decode(),8)["00"])
            path.unlink()
            save_new(path,dict(item,heldout=group))
            with self.assertRaises(ValueError):
                projection(data,8)

    def test_select_gallery_before_decode(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            (folder/"wordbank_b4a").mkdir()
            (folder/"wordbank_b4a/index.jsonl").write_bytes(
                b'{"page": 25,disabled}\n{"page": 29,disabled}\n{"page": 3,disabled}\n')
            def inspect(rows,banned):
                self.assertEqual(list(rows),[])
                self.assertTrue(set(FIRST)|RESERVED <= banned)
                return {"test":[]}
            with patch.object(material.look_again,"gallery_choice",side_effect=inspect):
                self.assertEqual(material.gallery(folder,folder/"gallery",0),(1,0))
