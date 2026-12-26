from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import gallery_audit as g


class Coverage(unittest.TestCase):
    def test_strip_and_stem(self):
        bank = {"formeln","wort"}
        for seen in [None,set(),{"wort"},{"formeln"}]:
            line = list(g.count({"wort":"first"},["wort","formel","formel"],bank,seen))
            self.assertEqual(len(line),3)
            self.assertEqual(line[0][0],"first")
            self.assertEqual(line[0][1]["available"],1)
            self.assertEqual(line[0][1]["available_if_strip"],int(seen is not None))
            self.assertEqual(line[0][1]["shown"],int(seen=={"wort"}))
            self.assertEqual(line[1][0],"absent")
            self.assertEqual(line[1][1]["available"],0)
            self.assertEqual(line[1][1]["related_available"],1)
            self.assertEqual(line[1][1]["related_shown"],int(seen=={"formeln"}))
            self.assertEqual(line[1],line[2])

    def test_foreign(self):
        with self.assertRaises(ValueError):
            list(g.count({},["a"],{"a"},{"b"}))

    def test_gate(self):
        with tempfile.TemporaryDirectory() as td,patch.object(g.lp,"ink") as ink:
            root = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                g.evaluate(root,root,root,"pilot")
            ink.assert_not_called()
