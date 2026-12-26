from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import math_eval as m


class Scoring(unittest.TestCase):
    def test_receipts_required(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m,"draft_fold") as draft:
            a = Path(td)
            with self.assertRaises((FileNotFoundError,ValueError)):
                m.evaluate(a,a,a)
            draft.assert_not_called()

    def test_two_directions(self):
        old = dict(rows=1,words=1,errors=dict(astra_ink=1,opus_ink=1))
        previous = dict(by_page={str(p):old for p in m.PAGES})
        encoded = b'{"lines":[{"line":2,"text":"ist"},{"line":3,"text":"ist","approx":true}]}'
        fake = ([dict(row=r,toks=["es"]) for r in (2,3)],[sha256(encoded).hexdigest()])
        def decisions(d):
            team = d.parent.name
            p = int(d.name[4:])
            fix = m.WITH[team]==p
            return [dict(row=i,k=1,ins=False,verdict="change" if fix else "open",
                         new="ist",cert=90) for i in (2,3)]
        with patch.object(m,"inputs",return_value=({},previous)), \
             patch.object(m,"draft_fold",return_value=fake), \
             patch.object(m.sw,"forecasts",return_value=[]), \
             patch.object(m.sw,"decisions",side_effect=decisions), \
             patch.object(Path,"read_bytes",return_value=encoded):
            a = Path(".")
            report = m.evaluate(a,a,a)
            self.assertEqual(report["comparisons"]["late_to_early"]["delta"],-4)
            self.assertEqual(report["counts"]["early"]["unscored_decisions"],4)
            self.assertEqual(report["counts"]["early"]["after"],0)
            self.assertEqual(report["counts"]["late"]["after"],4)
