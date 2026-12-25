"""Integration check against gb1's character decoder with a nonbinding beam."""

import math
import unittest
from types import SimpleNamespace

import numpy as np

from search_audit import ctc

try:
    from htr.charset import STOI, encode, vocab_size
    from htr.decode import Decoder, Lexicon
except ModuleNotFoundError:
    Decoder = None


@unittest.skipIf(Decoder is None, "set PYTHONPATH to the gb1 src directory")
class TestDecoder(unittest.TestCase):
    def test_compare_gate(self):
        rng = np.random.default_rng(2029)
        for t in (2, 4, 7):
            lp = np.full((t, vocab_size()), -80.0)
            lp[:, [0, STOI["a"], STOI["b"]]] = np.log(rng.dirichlet(np.ones(3), size=t))
            for top, floor in [(1, 0.001), (2, 0.3), (5, 0.001)]:
                decoder = Decoder(
                    SimpleNamespace(logp=lambda w, ctx: 0.0),
                    Lexicon([]),
                    beam=4096,
                    char_floor=math.log(floor),
                    max_chars=top,
                )
                for item in decoder.decode(lp, nbest=4096):
                    _, score = ctc(lp, encode(item["text"]), top, floor)
                    self.assertAlmostEqual(item["am"], float(score), places=10)


if __name__ == "__main__":
    unittest.main()
