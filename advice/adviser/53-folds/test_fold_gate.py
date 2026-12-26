import unittest
from fold_gate import assess


class Gate(unittest.TestCase):
    def setUp(self):
        self.logs = [dict(ep=1, t=30, loss=1, loss_synth=1), dict(ep=2,t=45,loss=1,loss_line=1),
                     dict(ep=3,t=59,loss=1)]
        self.receipt = dict(kind="timing", fold=3, epochs=3, peak_reserved=15*2**30-1,
                            training_clock=[30,45,59], wall=80)

    def test_limit(self):
        self.assertTrue(assess(self.logs, self.receipt)["qualified"])
        self.assertFalse(assess(self.logs, dict(self.receipt,peak_reserved=15*2**30))["qualified"])
        self.logs[2]["t"] = 61
        self.assertFalse(assess(self.logs, dict(self.receipt,training_clock=[30,45,61]))["qualified"])

    def test_losses(self):
        self.logs[0]["loss_synth"] = float("nan")
        self.assertFalse(assess(self.logs, self.receipt)["qualified"])
        del self.logs[0]["loss_synth"]
        self.assertFalse(assess(self.logs, self.receipt)["qualified"])

    def test_reject_other_run(self):
        for key, value in (("kind","cpu"),("fold",4),("training_clock",[1,2,3]),("wall",30)):
            with self.assertRaises(ValueError):
                assess(self.logs,dict(self.receipt, **{key:value}))


if __name__ == "__main__":
    unittest.main()
