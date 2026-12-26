"""Synthetic source-selection tests. No manuscript labels, images or keys."""
import io
import unittest

import project_fold as f


class TrainingOnly(unittest.TestCase):
    def test_skip_before_parsing(self):
        data = (b'{"pages": [2,25], "text": \xff}\n'
                b'{"pages": [50], "text": \xff}\n'
                b'{"pages": [2,3], "text": "allowed"}\n')
        self.assertEqual([x["pages"] for x, _ in f.select(io.BytesIO(data), {2,3})], [[2,3]])
        with self.assertRaises(ValueError):
            list(f.select(io.BytesIO(data), {25}))

    def test_crop_filter(self):
        data = (b'{"id":4, "page": 2, "token":"x"}\n'
                b'{"id":5, "page": 25, "token":\xff}\n'
                b'{"id":6, "page": 22, "token":\xff}\n')
        self.assertEqual([x["id"] for x, _ in f.select(io.BytesIO(data), {2}, True)], [4])
        for bad in (b'{"page": 2, "page": 1, "id":4}\n', b'{"id":4}\n'):
            with self.assertRaises(ValueError):
                list(f.select(io.BytesIO(bad), {2}, True))

    def test_only_training_addresses(self):
        for p in (25, 45, 64, 85, 91, 113, 1):
            with self.assertRaises(ValueError):
                list(f.lines(None, p, {3,4,5}, {}))

    def test_fold_exclusion(self):
        meta = f.json.loads((f.CODE/"config/folds.json").read_bytes())
        for k in (3, 4):
            training, targets = f.sets(meta, k)
            self.assertFalse(training & (targets | f.RESERVED))
            self.assertEqual(len(training), 89 if k == 3 else 99)
        for k in (-1, 0, 1, 2, 5):
            with self.assertRaises(ValueError):
                f.sets(meta, k)
        meta["folds"][3]["pages"][0] = 45
        with self.assertRaises(ValueError):
            f.sets(meta, 3)


if __name__ == "__main__":
    unittest.main()
