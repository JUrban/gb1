"""Exercise the optional adapter on invented folders. Never read a real run."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from worker65 import C, audit, block


def save(path, v):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(v))


class Worker(unittest.TestCase):
    def test_exclusions(self):
        ts = [{"text": x, "struck": False} for x in ["$P$", "zwei Worte", "hier"]]
        pages = [(1, ts, {"a": 0, "b": 1, "c": 2}, ["a", "b", "c"], {})]
        out = block(["zwei", "worte", "hier"], pages, {})
        self.assertEqual(out["excluded_zero_or_multi"], 2)
        self.assertEqual(out["required"], 1)

    def test_demo(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(C, "a", C.Ctx()):
            root = Path(tmp)
            mapping = {f"n{i}": i for i in range(1, 12)}
            save(root / "pages.json", [{"name": n} for n in mapping])
            save(root / "map.json", mapping)
            save(
                root / "readings_corrected_layout_marked/n11.json",
                {"lines": [{"line": 0, "lm_text": "outside"}]},
            )
            groups = []
            for g, pgs in enumerate(([1, 2, 3, 4], [5, 6, 7], [8, 9, 10]), 1):
                rd = f"d{g:02d}"
                pages = []
                hidden = {}
                for p in pgs:
                    name = f"n{p}"
                    pid = f"page{p:03d}"
                    pages.append({"number": p, "pid": pid, "name": name})
                    hidden[name] = ["r00.1", "r00.2"]
                    save(
                        root / f"base/{name}.json",
                        [{"text": "deleted", "struck": True}]
                        + [
                            {"text": w, "struck": False}
                            for w in ["das", "ist,", "klar"]
                        ],
                    )
                    save(
                        root / f"ids/{name}.json", {"r00.1": 1, "r00.2": 2, "r00.3": 3}
                    )
                    folder = root / "readers" / rd / pid
                    folder.mkdir(parents=True)
                    (folder / "changes.tsv").write_text(
                        "r00.1\tchange\tdas\t91\nr00.2\tchange\tist\t90\n"
                    )
                save(root / f"masked/{rd}.json", hidden)
                groups.append(
                    {
                        "reader": rd,
                        "pages": pages,
                        "variant": "masked",
                        "run": str(root),
                        "map": str(root / "map.json"),
                    }
                )
            save(root / "readers/index.json", groups)
            save(
                root / "maskscore.json",
                {
                    "hidden words": 20,
                    "hidden words the chain has right": 10,
                    "hidden words the chain has wrong": 10,
                    "word differences before": 10,
                    "chain right: the chain's word": 10,
                    "chain wrong: the chain's word": 10,
                },
            )
            save(
                root / "key.json",
                {
                    "test": {
                        "ms": "1927",
                        "source": "dev",
                        "sub": "word",
                        "page": 3,
                        "tid": "r00.2",
                        "x": "B",
                        "right": "A",
                        "A": "war",
                        "B": "ist",
                    }
                },
            )
            keys = {
                p: (None, ["das", "war", "klar"] * (2 if p == 4 else 1))
                for p in range(1, 11)
                if p != 5
            }
            with (
                patch.dict(os.environ, {"GB_NO_1927": ""}),
                patch("worker65.key_1927", return_value=keys),
            ):
                out = audit(root, root / "key.json")
            self.assertEqual(out["paired draft helps on repeats"], 1)
            self.assertEqual(out["required"], 10)
            self.assertEqual(out["repairable"], 10)
            self.assertEqual(out["gain_11"], 10)
