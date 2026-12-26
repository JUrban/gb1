"""Artificial manifests and folders only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import fold_lm as lm
import fold_train as ft
from project_fold import CODE, RESERVED, digest, json, os, sets, write


class Inputs(unittest.TestCase):
    def make(self, folder, extra=None):
        k = 3
        meta = json.loads((CODE/"config/folds.json").read_bytes())
        train, targets = sets(meta, k)
        (folder/"bank").mkdir()
        (folder/"data/lm").mkdir(parents=True)
        for path in ("bank/index.jsonl", "lines.json"):
            (folder/path).write_text("{}")
        pages = sorted(train)
        if extra is not None:
            pages.append(extra)
        (folder/lm.TEXT).write_text(json.dumps(dict(pages=pages, text="eins zwei"))+"\n")
        m = dict(train=sorted(train), targets=sorted(targets), heldout=sorted(targets | RESERVED),
                 monitor=meta["folds"][4]["pages"][:2], fold=k, templates=1,
                 files={p:digest(folder/p) for p in (lm.TEXT,"bank/index.jsonl","lines.json")})
        write(folder/"projection.json", m)
        return m

    def test_digest_and_flags(self):
        with TemporaryDirectory() as d, patch.dict(os.environ, {"GB_NO_1927":"1","GB_1927_PART":""}):
            root = Path(d)
            m = self.make(root)
            self.assertEqual(lm.inputs(root)[0], m)
            with patch.dict(os.environ, {"GB_1927_PART":"bad"}), self.assertRaises(ValueError):
                lm.inputs(root)
            with patch.dict(os.environ, {"GB_NO_1927":""}), self.assertRaises(ValueError):
                lm.inputs(root)
            (root/"lines.json").write_text("changed")
            with self.assertRaises(ValueError):
                lm.inputs(root)

    def test_held_or_reserved(self):
        for p in (11, 25, 45, 64, 85, 91, 113):
            with TemporaryDirectory() as d, patch.dict(os.environ, {"GB_NO_1927":"1","GB_1927_PART":""}):
                self.make(Path(d), p)
                with self.assertRaises(ValueError):
                    lm.inputs(Path(d))

    def test_schedule(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            m = self.make(base)
            for s, ep, steps, batch in (("cpu",2,2,2), ("timing",3,10,24), ("full",100,100,24)):
                args = ft.arguments(base, base/"unused", m, s)
                def arg(key):
                    return args[args.index(key)+1]
                self.assertEqual([int(arg(k)) for k in ("--epochs","--steps-per-epoch","--bs")], [ep,steps,batch])
                self.assertEqual(arg("--device"), "cpu" if s == "cpu" else "cuda")
                self.assertIn("--synth-no-1927", args)
                self.assertEqual(set(map(int,arg("--heldout").split(","))), set(m["targets"]) | RESERVED)
                self.assertTrue(set(map(int,arg("--eval-pages").split(","))) <= set(m["train"]))

    def test_monitor_and_source(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            m = self.make(base)
            with self.assertRaises(ValueError):
                ft.providers(base, dict(m, monitor=[11, 12]), [])


if __name__ == "__main__":
    unittest.main()
