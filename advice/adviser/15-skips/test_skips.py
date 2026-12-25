import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from skips import check, inspect


class Checks(unittest.TestCase):
    def test_strip(self):
        self.assertIsNone(check("a b c", ""))
        self.assertEqual(check("a b c d e", "a ⟨?:h-f⟩")["excess_words"], 4)
        self.assertEqual(check("", "a", 5)["excess_groups"], 4)
        self.assertIsNone(check("", "a ¤", 5))
        self.assertIsNone(check("", "a „ „", 5))

    def test_pipeline_pair(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            ans = base / "reader"
            ans.mkdir()
            passes = base / "passes"
            (passes / "readings").mkdir(parents=True)
            (passes / "pages.json").write_text(json.dumps({"004": "image_L"}))
            (passes / "readings" / "p004.json").write_text(
                json.dumps(
                    {
                        "lines": [
                            {"line": 0, "lm_text": "a b c d e"},
                            {"line": 1, "lm_text": "x"},
                        ]
                    }
                )
            )
            file = ans / "p004.json"
            x = {"page": 4, "rows": {"00": {"reading": "a"}, "01": {"reading": "x"}}}
            file.write_text(json.dumps(x))
            result = inspect(base, [ans])
            self.assertEqual((result["rows"], len(result["flags"])), (2, 1))
            self.assertEqual(result["flags"][0]["image"], "image_L")
            self.assertNotIn("a b", json.dumps(result))
            with self.assertRaises(ValueError):
                inspect(base, [ans, ans])
            del x["rows"]["00"]
            file.write_text(json.dumps(x))
            with self.assertRaises(ValueError):
                inspect(base, [ans])


if __name__ == "__main__":
    unittest.main()
