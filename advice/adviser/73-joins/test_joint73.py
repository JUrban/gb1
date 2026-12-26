"""Controls for the revised defaults in 08bc5213."""
import json
import unittest

import joint73 as joint
import test_moves72 as historical


class Controls(unittest.TestCase):
    def test_expanded_word(self):
        for op, source, expansion, expected in (
            ("replace", "a", "x y", ["x", "y"]),
            ("formula", "¤", "$x$!", ["$x$", "!"]),
            ("formula", "(¤)", "$x$", ["(", "$x$", ")"]),
        ):
            for first in (False, True):
                for stay in (False, True):
                    actual = historical.Edge().apply(op, source, expansion, first=first, stay=stay)
                    self.assertEqual(actual, ["target", *expected, "left", "right"])

    def test_insertion(self):
        historical.Edge().test_genuine_insert()

    def test_public_layout(self):
        result = joint.study()
        self.assertEqual(json.loads(json.dumps(result)), json.loads((joint.HERE/"joint.json").read_text()))
        self.assertTrue(all(result["expanded"].values()))
        self.assertEqual(result["raw"]["collisions"],1)
        self.assertEqual(result["layout"][41]["readings"],6)
        for k, v in result["layout"][41]["position"].items():
            self.assertEqual(v == "back_after_4", k[-1]=="1")
        for k, v in result["layout"][75]["right_pair"].items():
            self.assertEqual(v, k[0]=="1")
