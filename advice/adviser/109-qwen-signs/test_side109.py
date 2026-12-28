from unittest import TestCase
import json
from side109 import printed_assignments, raw, s


class Diagnostic(TestCase):
    def test_constant_printed_guess(self):
        self.assertEqual(printed_assignments([(True, True)] * 16),
                         dict(assignments=24**4, at_least=24**4, observed=4))

    def test_perfect_printed_guess(self):
        self.assertEqual(printed_assignments([(x, y) for _, x, y in s.controls()]),
                         dict(assignments=24**4, at_least=1, observed=16))

    def test_registered_abstention_unchanged(self):
        reply = dict(finish="stop", content=json.dumps(dict(
            image="unavailable", before="-", after="-", left="absent", right="present")))
        self.assertEqual(raw(reply), (False, True))
        self.assertEqual(s.parse(reply), ("unavailable", s.PASS))
