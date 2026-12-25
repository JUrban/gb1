"""Boundary conditions, matched switches, failure and resumption."""
from unittest import TestCase
from forward2_gpu_eval import agreement, endpoints, CPU_NS


class Paired(TestCase):
    def test_decision(self):
        wall = dict(elapsed_ns=CPU_NS//3, resumed=False, slots=2)
        self.assertTrue(endpoints(318,334,302,0,wall))
        self.assertFalse(endpoints(317,334,302,0,wall))
        self.assertFalse(endpoints(318,334,303,0,wall))
        self.assertFalse(endpoints(318,334,302,1,wall))
        self.assertFalse(endpoints(318,334,302,0,dict(wall, resumed=True)))
        self.assertFalse(endpoints(318,334,302,0,dict(wall, elapsed_ns=CPU_NS//3+1)))
        with self.assertRaises(ValueError):
            endpoints(318,334,302,0,dict(wall, elapsed_ns=0))

    def test_same(self):
        a, b, c = [dict(enumerate(x)) for x in ("aaaaa", "ababb", "aabbc")]
        self.assertEqual(agreement(a, b, c), dict(targets=5, same=2, cpu_only=1, gpu_only=1, different_switches=1))
        with self.assertRaises(ValueError):
            agreement(a, b, {})
