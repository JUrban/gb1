from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import reader_index as ri


class Index(TestCase):
    def test_graph(self):
        plan = dict(a=dict(parents=""), b=dict(parents="a"), c=dict(parents="a b"), d=dict(parents="b c"))
        self.assertEqual(ri.ancestors(plan, ["d"]), list("abcd"))
        for k in ("z", "d"):
            plan["a"]["parents"] = k
            with self.assertRaises(ValueError):
                ri.ancestors(plan, ["a"])

    def test_identity(self):
        profiles = dict(original=dict(model="A"), new=dict(model="B", supersedes="old"))
        a = dict(run="old", reader="original", report="x.md", revision="1234567", reasoning_tokens="", parents="")
        b = dict(a, run="second", reader="new", reasoning_tokens="0")
        rev = {"1234567": "a"*40}
        runs, reports, changes = ri.build([a, b], profiles, rev)
        self.assertEqual(changes, {"old": "second"})
        self.assertEqual(runs["second"]["reasoning_tokens"], 0)
        self.assertNotIn("reasoning_tokens", runs["old"])
        for bad in ([a, a], [b], [dict(b, reader="not_here")]):
            with self.assertRaises(ValueError):
                ri.build(bad, profiles, rev)

    def test_ledger(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            identity = {"run": "a", "model": "one"}
            self.assertIsNone(ri.count_units(base, "a", identity))
            folder = base/"a"/"units"
            folder.mkdir(parents=True)
            blob = json.dumps(dict(format=1, identity=identity)).encode()
            (base/"a/reader.json").write_bytes(blob)
            self.assertEqual(ri.count_units(base, "a", identity), 0)
            unit = dict(format=1, run="a", unit="page", reader_sha256=sha256(blob).hexdigest())
            f = folder/"page.json"
            f.write_text(json.dumps(unit))
            self.assertEqual(ri.count_units(base, "a", identity), 1)
            with self.assertRaises(ValueError):
                ri.count_units(base, "a", dict(identity, model="two"))
            for k in ("run", "unit", "reader_sha256"):
                f.write_text(json.dumps(dict(unit, **{k: "stale"})))
                with self.assertRaises(ValueError):
                    ri.count_units(base, "a", identity)

    def test_procedure(self):
        self.assertEqual(ri.procedure("qwen_text.py"), "scripts/qwen_text.py")
        self.assertTrue(ri.procedure("astra-independent-v1").endswith("/parallel.md"))
        self.assertTrue(ri.procedure("../45-ordnung/compare45.py").endswith("45-ordnung/compare45.py"))
        for bad in ("/bad.py", "../../../bad.py", "path\nfile.py", "../../x.json"):
            with self.assertRaises(ValueError):
                ri.procedure(bad)
