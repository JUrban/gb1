from copy import deepcopy
from unittest import TestCase
from small_list import lines, trim
from qwen_text import fields
from fewer_eval import costs, qualifies, row_counts


class Shorter(TestCase):
    def job(self):
        opts = ["eins ¤ .", "zwei ¤ .", "drei ¤.", "vier ¤ ."]
        options = {str(i): s for i, s in enumerate(opts, 1)}
        keys = {"02": dict(type="string", enum=list(options))}
        text = "PAGE 004\n\nrow 01\n  first : ¤ .\n\nrow 02\n  raw   : eins\n"
        text += "\n".join(lines(opts, opts[0])) + "\n\nnext"
        return {"02": opts[0]}, {"02": options}, dict(prompt=text, schema=fields(keys))

    def test_exact(self):
        job = self.job()
        self.assertEqual(trim(job, 9), job)
        snapshot = deepcopy(job)
        _, options, req = trim(job, 2)
        self.assertEqual(job, snapshot)
        self.assertEqual(list(options["02"]), ["1", "2"])
        self.assertEqual(req["schema"]["properties"]["02"]["enum"], list(options["02"]))
        self.assertIn("row 01\n  first : ¤ .", req["prompt"])
        self.assertTrue(req["prompt"].endswith("  2 : zwei ¤ .\n\nnext"))
        for k in (0, 1, 10, True, 2.5):
            with self.assertRaises(ValueError):
                trim(job, k)
        job[2]["prompt"] = job[2]["prompt"].replace("zwei", "vier")
        with self.assertRaises(ValueError):
            trim(job, 3)

    def test_retention_and_non_target(self):
        refs = {1: ("wort", "wort"), 2: "drei ¤ ."}
        saved = {"02": refs[2]}
        kept, rows = row_counts(trim(self.job(), 3), saved, refs)
        self.assertEqual(kept, 1)
        self.assertEqual(costs(rows), dict(scored=2, optical=1, available=0, fallback=0))
        kept, rows = row_counts(trim(self.job(), 2), saved, refs)
        self.assertEqual((kept, costs(rows)["fallback"]), (0, 1))

    def test_boundaries(self):
        self.assertTrue(qualifies(80, 100, 19, 20, 0))
        self.assertFalse(qualifies(81, 100, 19, 20, 0))
        self.assertFalse(qualifies(80, 100, 18, 20, 0))
        self.assertFalse(qualifies(80, 100, 19, 20, 1))
