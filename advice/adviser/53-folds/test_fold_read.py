from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import fold_read as f


class FoldRead(unittest.TestCase):
    def draft(self):
        target = dict(page=11, lines=[dict(line=0,w=48)])
        row = dict(line=0,w=48,spec=None,text=None,greedy="A",lm_text="B",nbest=[dict(text="B",am=.1)])
        rec = dict(model="model/last.pt",heldout=f.heldout(3),lm="lang",page="p011",blind=True,
                   lm_with_1927=False,lm_part_1927=None,vocab_with_1927=False,vocab_part_1927=None,
                   lines=[row])
        return target,rec

    def clean(self, rec):
        return f.clean(3,11,self.draft()[0],rec,Path("model"),Path("lang"))

    def test_isolation(self):
        target,doc = self.draft()
        self.assertEqual(self.clean(doc),dict(page="p011",lines=[
            dict(line=0,lm_text="B",greedy="A",nbest=[dict(text="B")])]))
        for changes in (dict(heldout=f.heldout(4)),dict(page="p012"),dict(lm_with_1927=True),
                        dict(blind=False),dict(vocab_part_1927="part"),dict(model="model/best.pt")):
            with self.assertRaises(ValueError):
                self.clean(dict(doc, **changes))

    def test_rows(self):
        target,doc = self.draft()
        for change in (dict(line=1),dict(w=47),dict(align="hand"),dict(text="source"),
                       dict(spec="T"),dict(lm_text="X"),dict(evidence={"text":"source"})):
            with self.assertRaises(ValueError):
                self.clean(dict(doc,lines=[dict(doc["lines"][0],**change)]))

    def test_forbidden(self):
        for p in (25,30,45,64,85,91,113):
            with self.assertRaisesRegex(ValueError, "outside fold"):
                f.clean(3,p,{},None,None,None)

    def test_wrong_training(self):
        with TemporaryDirectory() as tmp:
            for tag,k,n in (("timing",3,3),("cpu",3,2),("full",4,100),("full",3,99)):
                folder = Path(tmp)/f"{tag}-{n}"
                folder.mkdir()
                p = folder/"receipt.json"
                f.write(p,dict(kind=tag,fold=k,epochs=n))
                with self.assertRaisesRegex(ValueError,"Full training"):
                    f.training(3,folder,f.digest(p))
                with self.assertRaisesRegex(ValueError,"Wrong fit"):
                    f.training(3,folder,"1"*64)
