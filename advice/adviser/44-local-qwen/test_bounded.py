import unittest

import layout_trial as trial


class TestBounds(unittest.TestCase):
    def test_limits_without_mutating_original(self):
        counts = {1: 5, 2: 4, 3: 0}
        original = trial.layout._schema(1, counts)
        schema = trial.bounded(original, counts)["properties"]
        self.assertNotIn("maxItems", original["properties"]["rows"])
        self.assertEqual(schema["rows"]["maxItems"], 6)
        self.assertEqual(schema["order"]["anyOf"][0]["maxItems"], 3)
        strike, insertion, *_ = schema["rows"]["items"]["anyOf"]
        props = strike["properties"]
        self.assertEqual(props["struck"]["anyOf"][1]["maxItems"], 5)
        self.assertEqual(insertion["properties"]["continues"]["maxItems"], 3)
        self.assertEqual(props["seen"]["maxLength"], trial.LIMIT)
        self.assertIn("{1,4}", schema["page_number"]["anyOf"][0]["pattern"])

    def test_structure(self):
        row = dict(row=1, struck="all", sure="sure", seen="cross")
        a = dict(rows=[row], marks=[], order=None, page_number="10", continues_at=None, remarks="")
        b = dict(a, rows=[dict(row, seen="crossing stroke", sure="unsure")])
        self.assertEqual(trial.structural(a), trial.structural(b))
        self.assertEqual(trial.inspect(a, {1: 1}), [])
        self.assertEqual(trial.inspect(dict(a, rows=a["rows"] + b["rows"]), {1: 1}), ["duplicate_rows"])
        self.assertEqual(trial.inspect(dict(b, remarks="a" * 160), {1: 1}), ["capped_prose"])
