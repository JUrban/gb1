import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import passage as m


class Passage(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(line=1,greedy="s ist",lm_text="first_one",text="key_one",
                          nbest=[dict(text="guess_one")]),dict(line=2,greedy="¤",lm_text="first_two")]
        self.keys,self.req = m.draft_query(self.rows,8,"delayed")
        self.reply = dict(account="eine bedingung",readings={"01":"so ist"},tests=[
            dict(row="01",rival="es ist",constraint="anfang",inspect="zwei zeichen")])

    def test_isolation(self):
        self.assertEqual(self.keys,{"01":"s ist"})
        keys,immediate = m.draft_query(self.rows,8,"immediate")
        self.assertEqual(keys,self.keys)
        remove_prompt = lambda q:{k:v for k,v in q.items() if k!="prompt"}
        self.assertEqual(remove_prompt(self.req),remove_prompt(immediate))
        for field in ("first_one","first_two"):
            self.assertNotIn(field,self.req["prompt"])
            self.assertIn(field,immediate["prompt"])
        for request in (self.req,immediate):
            self.assertIn("¤",request["prompt"])
            for field in ("key_one","guess_one"):
                self.assertNotIn(field,json.dumps(request))
        changed = [dict(row,lm_text="xyz") for row in self.rows]
        self.assertEqual((self.keys,self.req),m.draft_query(changed,8,"delayed"))
        with self.assertRaises(ValueError):
            m.draft_query(self.rows,8,"both")

    def test_malformed(self):
        def read(x):
            return m.validate("draft",8,self.keys,self.req,x)
        self.assertEqual(read(self.reply),self.reply)
        for obj in [dict(account=""),dict(tests=[{}]),dict(tests=[self.reply["tests"][0]]*4),
                    dict(readings={"02":"so"}),dict(readings={"01":None}),dict(extra=2),
                    dict(tests=[dict(self.reply["tests"][0],row="02")])]:
            self.assertRaises(ValueError,read,dict(self.reply,**obj))

    def test_guide(self):
        other = dict(self.reply,readings={"01":"so ist","03":"elsewhere"})
        for stage,targets in (("text",self.keys),("look",[type("Row",(),{"key":"01"})()])):
            with patch.object(m.lp,"requests",return_value=[(targets,self.req)]):
                req = list(m.factory(None,"delayed",{8:other})(None,stage,8))[0][1]
                plain = list(m.factory(None,"delayed",{8:{}})(None,stage,8))[0][1]
                self.assertEqual(plain,self.req)
                self.assertIn("so ist",req["prompt"])
                self.assertIn("zwei zeichen",req["prompt"])
                self.assertNotIn("elsewhere",req["prompt"])

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m.lp,"batch") as run:
            base = Path(td)
            for stage in ("text","look"):
                with self.assertRaises(FileNotFoundError):
                    m.run(base,base,"immediate",stage,"read")
            run.assert_not_called()
