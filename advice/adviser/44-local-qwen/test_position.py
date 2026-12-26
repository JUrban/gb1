"""Only synthetic packets and fake transport."""
from contextlib import redirect_stdout
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import choice
import position
from test_choice import mock, Stub


class Position(unittest.TestCase):
    def test_orders(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            mock(root)
            path = root/"pages/p030.txt"
            path.write_text(path.read_text().replace("raw   : eins", "raw   : 1 first : 2"))
            for length in range(2, 10):
                for arm, prior in position.PARENTS.items():
                    job = choice.design(root, 30, prior)
                    first, options, req = position.renumber(job, arm)
                    other = choice.design(root, 30, "reverse" if prior == "forward" else "forward")
                    self.assertEqual(options, other[1])
                    self.assertEqual(first, job[0])
                    self.assertEqual(req["schema"], job[2]["schema"])
                    self.assertEqual(req["system"], job[2]["system"])
                    self.assertIn("raw   : 1 first : 2", req["prompt"])
                    self.assertIn("row 02\n  first : ¤", req["prompt"])
                    self.assertEqual(list(options["01"]), list(reversed(job[1]["01"])))
                    self.assertEqual(list(options["01"].values()), list(job[1]["01"].values()))
                    label = length if arm == "top" else 1
                    self.assertIn(f"  {label} first : eins ¤ .", req["prompt"])
                    for i, text in options["01"].items():
                        self.assertIn(f"  {i}{' first' if text == first['01'] else ''} : {text}", req["prompt"])
                path.write_text(path.read_text().replace("\n\nrow 02", f"\n  alt {length+1} : mehr {length}\n\nrow 02"))

    def test_drift(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            mock(root)
            job = choice.design(root, 30, "forward")
            with self.assertRaises(ValueError):
                position.renumber(job, "bottom")
            job[2]["prompt"] = job[2]["prompt"].replace("2 : zwei", "2 : fremd")
            with self.assertRaises(ValueError):
                position.renumber(job, "top")

    def test_decode_renumbered_retry(self):
        with TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            root = Path(d)
            mock(root)
            for arm, prior in position.PARENTS.items():
                job = position.renumber(choice.design(root, 30, prior), arm)
                args = job, root/"out", 30, arm
                record = choice.send(*args, Stub())
                self.assertEqual(record["selection"]["01"], "eins ¤ ." if arm == "top" else "zwei ¤ .")
                self.assertEqual(record, choice.send(*args, choice.Client(True)))


if __name__ == "__main__":
    unittest.main()
