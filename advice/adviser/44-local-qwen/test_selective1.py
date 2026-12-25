"""Paired CPU replay with empty pages, length retry, failure and roster checks."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import selective1 as s
from test_choice import mock, Stub


def packet(root):
    mock(root)
    a = root/"pages/p030.txt"
    raw = a.read_text()
    a.unlink()
    for p in s.PAGES:
        label = f"{p:03d}"
        value = raw.replace("030", label) if p != 10 else "PAGE 010\n\nrow 01\n  first : ¤"
        (root/f"pages/p{label}.txt").write_text(value)
    s.save_new(root/"sources.json", {str(p): "digest" for p in s.PAGES})


class Paired(unittest.TestCase):
    def test_seal(self):
        for fail in (True, False):
            with TemporaryDirectory() as d, patch.object(s, "PAGES", (8, 9, 10)), redirect_stdout(StringIO()):
                root = Path(d)
                packet(root)
                self.assertEqual([x[1] for x in s.tasks(root)],
                                 ["forward", "reverse", "reverse", "forward", "forward", "reverse"])
                out = root/"out"
                server = Stub(fail)
                server.check = lambda: None
                ch, costs = s.run(root, out, server)
                self.assertEqual(len(ch), 2)
                self.assertEqual(server.limits, [768, 1536]*4)
                digest = sha256((out/"frozen.json").read_bytes()).hexdigest()
                (out/"answers.sha256").write_text(digest)
                plan, selections, usage = s.rank(root, out)
                self.assertEqual((ch, costs), (selections, usage))
                self.assertEqual(usage["reverse"]["failed"], 2*fail)
                self.assertEqual(usage["forward"]["output"], 2*(768 + (1536 if fail else 7)))
                self.assertEqual(plan["keep"], 1)
                self.assertEqual([g["order_changes"] for g in plan["groups"]], [int(not fail)]*2)
                (out/"reverse/pages/p010.json").write_text("{}")
                with self.assertRaises(ValueError):
                    s.rank(root, out)

    def test_receipt_checks(self):
        with TemporaryDirectory() as d, patch.object(s, "PAGES", (8,)):
            root = Path(d)
            packet(root)
            server = Stub()
            p, arm, task = next(s.tasks(root))
            usage = dict(prompt_tokens=5, completion_tokens=1)
            for value in (True, -100, 1.5):
                bad = dict(failures=[], calls=[dict(usage=dict(usage, prompt_tokens=value))])
                with self.assertRaises(ValueError):
                    s.check_transport(task, bad, root, server)
            rec = dict(failures=[dict(usage=usage)], calls=[])
            s.check_transport(task, rec, root, server)
            name = sha256(s.choice.Ask(server, None).body(**task[2])).hexdigest()
            s.save_new(root/"requests"/(name+".json"), {})
            with self.assertRaises(ValueError):
                s.check_transport(task, rec, root, server)

    def test_extras(self):
        with TemporaryDirectory() as d, patch.object(s, "PAGES", (8, 9)):
            root = Path(d)
            packet(root)
            list(s.tasks(root))
            (root/"pages/p008.txt").rename(root/"pages/p012.txt")
            with self.assertRaises(ValueError):
                list(s.tasks(root))
