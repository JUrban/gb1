from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import h20_qwen_eval as h
import h20_score as s


class SetB(TestCase):
    def test_blind_until_replay(self):
        with patch.object(h, "truth") as lookup, patch.object(h, "sealed", side_effect=ValueError):
            with self.assertRaises(ValueError):
                h.evaluate(Path("packet"), Path("out"))
            lookup.assert_not_called()

    def test_commitments(self):
        with patch.object(s, "source", return_value=b"x"), patch.object(s, "resources", return_value={}), \
                patch.object(s, "read", return_value=b'{"set_b":{"target_pages":[]}}'):
            with self.assertRaisesRegex(ValueError, "commitment"):
                s.truth()

    def test_permutation(self):
        keys = [str(n) for n in range(81)]
        labels = {path: ("part" if i < 30 else "different", "B" if i % 2 else "A")
                  for i, path in enumerate(keys)}
        items = {}
        for n, k in enumerate(h.order(labels), 1):
            answer = labels[k][1]
            other = "B" if answer == "A" else "A"
            items[f"{n:03}"] = dict(gallery=dict(forward=other, reverse=answer),
                                     target=dict(forward=answer, reverse=other))
        with patch.object(h, "truth", return_value=(labels, {})), \
                patch.object(h, "sealed", return_value=(items, {})) as replay:
            result = h.evaluate("packet", "out")
            replay.assert_called_once_with("packet", "out", h.study, 81, 320)
        for group, n in h.CLASSES.items():
            paired = result["scores"][group]["both"]
            self.assertEqual(paired["matrix"][1][0], n)
            self.assertNotIn("advance", paired)
