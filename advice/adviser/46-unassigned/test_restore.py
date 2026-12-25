"""Small synthetic checks for the one-row diagnostic."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from restore import ARMS, ranks, report, sealed, turn


class Restoring(unittest.TestCase):
    def setUp(self):
        self.seg = dict(lab=np.zeros((12, 11), int), darkness=np.arange(132).reshape(12, 11))
        self.seg["lab"][3:6, 3] = 9
        self.seg["lab"][5, 4] = 9
        self.box = {9: [3, 3, 2, 3, 4]}

    def test_isolated_turn(self):
        moved = turn(self.seg, self.box)
        self.assertEqual(moved["lab"][3:6, 3:5].tolist(), [[9, 9], [0, 9], [0, 9]])
        self.assertEqual(moved["darkness"][1, 1], self.seg["darkness"][7, 6])
        self.assertEqual(moved["darkness"][8, 1], self.seg["darkness"][8, 1])
        self.assertEqual(self.seg["lab"][3, 4], 0)
        for key, value in turn(moved, self.box).items():
            np.testing.assert_array_equal(value, self.seg[key])

    def test_reject_other_ink_or_changed_bounds(self):
        with self.assertRaises(ValueError):
            turn(self.seg, {9: [3, 3, 3, 3, 4]})
        self.seg["lab"][1, 1] = 1
        with self.assertRaises(ValueError):
            turn(self.seg, self.box)

    def test_rank(self):
        rank, joint = ranks(["bestimmen keinen Durchschnitt", "mitbestimmen einen Schnitt,",
                             "bestimmen einen", "auf die Ordnung."])
        self.assertEqual([rank[k] for k in ("bestimmen", "einen", "Schnitt", "auf", "für")],
                         [1, 2, 2, 4, None])
        self.assertEqual(joint, 3)
        self.assertIsNone(ranks(["bestimmen", "einen"])[1])

    def test_recognizer_lowercase(self):
        rank, _ = ranks(["schnitt für ordnung", "Durchschnitt auf anordnung"])
        self.assertEqual((rank["Schnitt"], rank["Ordnung"]), (1, 1))

    def test_seal_before_report(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "drafts").mkdir()
            (folder / "geometry.json").write_text("{}")
            for arm in ARMS:
                (folder / f"{arm}.png").write_bytes(b"image")
                (folder / f"drafts/{arm}.json").write_text("{}")
            (folder / "seal.json").write_text(json.dumps(sealed(folder)))
            (folder / "drafts/rotated.json").write_text("changed")
            with self.assertRaisesRegex(ValueError, "changed output"):
                report(folder)


if __name__ == "__main__":
    unittest.main()
