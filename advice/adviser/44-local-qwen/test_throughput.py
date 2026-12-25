"""Fake server logs include ignored diagnostic text and overlapping generations."""
import unittest
from throughput import Sample, rates, samples


def sample(sec, slot, task, count):
    return Sample(sec*1000000, slot, task, count)


class Throughput(unittest.TestCase):
    def test_log(self):
        timing = b"321.42.015.123 I slot print_timing: id  0 | task 32 | n_gen =    47, tg =   8.00 t/s\n"
        self.assertEqual(list(samples([timing, b"private "+timing, timing.rstrip(), b"private\n"])),
                         [Sample((321*60+42)*1000000+15123, 0, 32, 47)])

    def test_overlap_and_reset(self):
        obs = [sample(0, 0, 8, 50), sample(0, 1, 9, 0), sample(3, 0, 8, 80),
               sample(4, 0, 10, 4), sample(6, 0, 10, 8), sample(8, 1, 9, 40)]
        a, b = rates(obs, 1, 7, 4, 2)
        self.assertEqual((a["tokens"], a["slot_seconds"], a["coverage"]), (42, 7, .875))
        self.assertEqual((b["tokens"], b["slot_seconds"], b["coverage"]), (12, 3, .75))
        self.assertEqual(a["tokens_per_slot_second"], 6)
        self.assertEqual(a["observed_tokens_per_second"], 10.5)
        self.assertEqual(b["duration_sec"], 2)

    def test_empty(self):
        cell, = rates([sample(0, 0, 2, 1), sample(2, 0, 3, 42)], 0, 4, 5, 1)
        self.assertIsNone(cell["observed_tokens_per_second"])
        self.assertEqual(cell["coverage"], 0)

    def test_failures(self):
        a = sample(10, 0, 4, 2)
        for b in [sample(12, 0, 4, 1), sample(12, 1, 4, 2), sample(9, 0, 6, 5)]:
            with self.assertRaises(ValueError):
                rates([a, b], 0, 5, 3, 2)
        with self.assertRaises(ValueError):
            rates([], -1, 1, 1, 1)


if __name__ == "__main__":
    unittest.main()
