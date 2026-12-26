from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import context_delta as delta


class Changes(unittest.TestCase):
    def setUp(self):
        texts = ["rot $x$", "Blau", "grün", "weiß", "gold"]
        self.first = dict(page="A001", lines=[dict(id=i,rows=[i],text=s,role="text",confidence="medium")
                                               for i,s in enumerate(texts,1)])
        self.later = deepcopy(self.first)
        self.later.update(focus=[1,2,3,4,5],supplements=[dict(text="extra")],
                          changes=[dict(id=i) for i in range(1,5)])
        a,b,c,d,_ = self.later["lines"]
        a.update(text="rot $y$")
        b.update(text="blau",confidence="high")
        c.update(note="secret",conjecture="guess",confidence="low")
        d.update(text="schwarz")

    def test_partitions(self):
        counts = delta.counts(self.first,self.later,{"A002":None})
        self.assertEqual((counts["regions"],counts["changed"],counts["without_text_change"]),(5,4,1))
        self.assertEqual((counts["field_text"],counts["changed_literal_projection"],
                          counts["changed_word_projection"]),(3,2,1))
        for name in ("confidence_up","confidence_down","supplements","sources","field_note"):
            self.assertEqual(counts[name],1,name)
        for word in ("secret","guess","schwarz","extra","A002"):
            self.assertNotIn(word,json.dumps(counts))

    def test_missing_and_changed_identifier(self):
        self.later["changes"].pop()
        with self.assertRaises(ValueError):
            delta.counts(self.first,self.later,{})
        self.later["changes"].append(dict(id=4))
        self.later["lines"][0]["rows"] = [5]
        with self.assertRaises(ValueError):
            delta.counts(self.first,self.later,{})

    def test_gate_before_deltas(self):
        with patch.object(delta,"scan",side_effect=ValueError("incomplete")), \
             patch.object(delta,"read",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"incomplete"):
                delta.evaluate(None,None,None)
