from unittest import TestCase
from labels_eval import rule


class Threshold(TestCase):
    def test_timing_and_budget(self):
        def valid(saved=19, errors=302, prompt=68810, failed=0, seconds=1879.56, resumed=False):
            return rule(dict(saved=saved), dict(errors=errors), dict(prompt=prompt, failed=failed),
                        dict(seconds=seconds, resumed=resumed))
        self.assertTrue(valid())
        for arg in ({"saved": 14}, {"errors": 303}, {"prompt": 68811}, {"failed": 1},
                    {"seconds": 1879.561}, {"resumed": True}):
            self.assertFalse(valid(**arg))
        for bad in (True, 0, float("nan")):
            with self.assertRaises(ValueError):
                valid(seconds=bad)
