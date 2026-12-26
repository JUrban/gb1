from unittest import TestCase
from full2_eval import full_choices, verdict


class Compare(TestCase):
    def test_precision(self):
        cost = dict(failed=0, generated=4)
        slow = dict(failed=0, generated=40)
        a = dict(elapsed_ns=10**9, resumed=False, slots=2)
        b = dict(a, elapsed_ns=4*10**9)
        def test(first=306, second=301, small=cost, big=slow, t=a, u=b):
            return verdict(first, second, small, big, t, u)
        self.assertTrue(test()["qualified"])
        self.assertFalse(test(first=307, second=302)["qualified"])
        self.assertFalse(test(second=300)["qualified"])
        self.assertFalse(test(big=dict(slow, failed=1))["qualified"])
        self.assertFalse(test(big=dict(slow, generated=39))["qualified"])
        self.assertIsNone(test(t=dict(a, resumed=True))["speed_ratio"])
        almost = test(u=dict(b, elapsed_ns=4*10**9-1))
        self.assertEqual(almost["speed_ratio"], 4.0)
        self.assertFalse(almost["qualified"])

    def test_mapping(self):
        attempt = dict(usage=dict(prompt_tokens=5, completion_tokens=7))
        page = dict(rows={"02": {"strict": "b"}}, calls=[
            dict(status="read", targets=[1, 2], attempts=[attempt]),
            dict(status="length", targets=[3], attempts=[attempt, attempt])])
        first = {(1, i): "a" for i in range(1, 4)}
        choice, cost = full_choices({1: page}, first)
        self.assertEqual(choice, {**first, (1, 2): "b"})
        self.assertEqual(cost, dict(requests=3, failed=1, retries=1, prompt=15, generated=21))
        page["rows"]["03"] = {"strict": "c"}
        with self.assertRaises(ValueError):
            full_choices({1: page}, first)
