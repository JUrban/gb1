import json
from pathlib import Path
import tempfile
import unittest

from geometry_roster import report, roster


class Geometry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/"lines").mkdir()
        (self.root/"pages.json").write_text(json.dumps([{"name": "a"}, {"name": "b"}]))
        for i, key in enumerate(("a", "b")):
            rows = [dict(line=r, bbox=[r, 1, r+4, 8]) for r in range(i+1)]
            (self.root/f"lines/{key}.json").write_text(json.dumps(dict(lines=rows)))

    def test_inventory(self):
        out = report(self.root, 1)
        self.assertEqual([out[s]["proposed"] for s in ("first", "remaining", "all")], [1, 2, 3])
        self.assertNotEqual(out["first"]["geometry_sha256"], out["remaining"]["geometry_sha256"])
        data = {f"B{i:03d}": dict(rows=n, geometry_sha256=h) for i, (n, h) in enumerate(roster(self.root), 1)}
        self.assertEqual(roster(self.root), roster(self.root, data))
        data["B001"]["geometry_sha256"] = data["B002"]["geometry_sha256"]
        with self.assertRaises(ValueError):
            roster(self.root, data)

    def test_duplicate_and_bad_split(self):
        with self.assertRaises(ValueError):
            report(self.root, 2)
        (self.root/"pages.json").write_text(json.dumps([{"name": "a"}]*2))
        with self.assertRaises(ValueError):
            roster(self.root)


if __name__ == "__main__":
    unittest.main()
