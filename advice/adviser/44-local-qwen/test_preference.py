import unittest

from sign_preference import preference


def result(tokens):
    top = [{"token": k, "logprob": v} for k, v in tokens]
    return {"choices": [dict(finish_reason="length", message={"content": "1"},
                             logprobs={"content": [dict(token="1", top_logprobs=top)]})]}


class TestDigit(unittest.TestCase):
    def test_digits(self):
        scored = preference(result([("1", -0.5), ("x", -1.5), ("0", -2.0)]))
        self.assertEqual(scored, dict(preference=1.5, censored=False))
        bounded = preference(result([("1", -0.5), ("x", -1.5)]))
        self.assertEqual(bounded, dict(preference=1, censored=True))
        with self.assertRaises(ValueError):
            preference(result([("x", -0.5)]))
