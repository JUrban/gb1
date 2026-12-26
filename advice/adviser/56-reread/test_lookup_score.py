from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import lookup_score as m


class Score(unittest.TestCase):
    def test_change(self):
        c = Counter()
        m.changes(c,"die formel und das wort",
                  dict(original="die zahl",repeat="das wort",target="die formel"),
                  dict(die="first",und="first",das="first"),
                  dict(repeat=["wort"],target=["formeln"]))
        self.assertEqual((c["absent"],c["original_high"],c["repeat_low"],c["target_low"]),(2,0,1,1))
        self.assertEqual((c["related_gain"],c["related_loss"],c["exact_gain"],c["exact_loss"]),
                         (1,1,0,1))

    def test_no_keys_before_seal(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m,"projection") as project:
            root = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                m.evaluate(root,root,root)
            project.assert_not_called()
