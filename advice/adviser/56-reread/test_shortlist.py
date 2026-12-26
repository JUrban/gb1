"""Artificial proposals and images only. No reference or inference server needed."""
from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import ink_words as ink
import shortlist as s
import shortlist_score as scoring


def answer(action="KEEP", index=0, word="-"):
    return dict(action=action,index=index,word=word,ink="stroke",constraint="rule",rival="other")


class Options(unittest.TestCase):
    def test_query(self):
        row = dict(row="07",ranked=[dict(word=w) for w in ("zwei","drei")])
        query = dict(page=8,rows=[row])
        search = dict(pipeline="a1-gallery-search-v1",queries=[query])
        bank = ink.index(search)
        self.assertEqual(ink.lookup(bank,8,7,1),["zwei"])
        self.assertRaises(ValueError,ink.lookup,bank,8,8)
        self.assertRaises(ValueError,ink.lookup,bank,8,7,31)
        self.assertRaises(ValueError,ink.index,dict(search,queries=[query,query]))

    def test_edits(self):
        text = "die (zwei worte), ¤"
        for a,i,w,expected in [
            ("REPLACE2",1,"sprache","die (sprache), ¤"),
            ("REPLACE1",2,"sätze","die (zwei sätze), ¤"),
            ("INSERT",4,"gilt","die (zwei worte), ¤ gilt")]:
            self.assertEqual(s.revise(text,answer(a,i,w)),(expected,"edit"))
        for a,i,w in [("REPLACE1",3,"neu"),("REPLACE2",0,"neu"),("INSERT",-1,"neu"),
                      ("INSERT",1,"zwei worte"),("INSERT",True,"neu"),("KEEP",0,"neu")]:
            self.assertEqual(s.revise(text,answer(a,i,w)),(text,"invalid"))

    def test_gain_and_loss(self):
        t = Counter()
        versions = dict(parent=["ja"], matched=["nein"],empty=["ja"],shifted=["ja"])
        scoring.recovery(t,["ja","nein"],versions,{})
        self.assertEqual((t["matched_gained"],t["matched_lost"],t["matched_low"]),(1,1,1))

    def test_blind_replay(self):
        case = dict(context=dict(account="test",page={"02":"wort"}),images=[b"\x89PNG\r\n\x1a\ntest"],
                    targets=[dict(row="02",text="wort",options=dict(empty=[],matched=["hin"],shifted=["her"]))])
        def fake(server,route,body):
            if route.endswith("/input_tokens"):
                return dict(input_tokens=12)
            content = s.encoded({"02":answer()}).decode()
            return dict(choices=[dict(message=dict(content=content),finish_reason="stop")])
        with tempfile.TemporaryDirectory() as tmp:
            args = ([case],{},Path(tmp))
            with patch.object(s.Server,"request",fake),patch.object(s.Server,"check",lambda server:None):
                for mode in ("plan","size","read"):
                    s.run(*args,mode,2)
            records = s.run(*args,"replay")[1]
            self.assertTrue(all(v["results"]["02"]==["wort","keep"] for v in records))
            f = next((Path(tmp)/"calls").glob("*.json"))
            f.write_bytes(f.read_bytes()+b" ")
            self.assertRaises(ValueError,s.run,*args,"replay")
