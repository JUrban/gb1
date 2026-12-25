import unittest

from audit53 import from_qwen, tally


class Audit(unittest.TestCase):
    @staticmethod
    def data():
        return [[str(i), "control", "X", "0", "3", "X", "R"] for i in range(16)] + [
            [str(i + 16), "dispute", "RXTU"[i % 4], "4", "4", "N", "U"]
            for i in range(50)
        ]

    def test_tables(self):
        rows = self.data()
        rows[-1][-4:] = ["12", "3", "U", "X"]
        d = tally(rows)
        self.assertEqual(d["control"]["off_x_on"][1][0], 16)
        self.assertEqual(d["control"]["fewer_x_off"][0][1], 16)
        self.assertEqual(d["dispute_X"]["fewer_x_on"][1][1], 1)
        self.assertEqual(d["dispute"]["fewer_x_off"][2][2], 49)
        self.assertEqual(d["dispute"]["off_x_on"][2][3], 49)
        self.assertEqual(sum(d["dispute_" + x]["locations"] for x in "RXTU"), 50)

    def test_reject(self):
        with self.assertRaises(ValueError):
            tally(self.data()[1:])
        for i, x in enumerate(["1", "extra", "T", "?", "-1", "RA", ""]):
            rows = self.data()
            rows[0][i] = x
            with self.assertRaises(ValueError):
                tally(rows)

    def test_reader_join(self):
        meta = {}
        judgments = {}
        for i, kind, first, x, y, _, _ in self.data():
            label = "AB"[int(i) % 2]
            alt = "B" if label == "A" else "A"
            meta[i] = (kind, label, first, x, y)
            judgments[i] = {
                "gallery": {"forward": label, "reverse": alt},
                "target": {"forward": alt, "reverse": label},
            }
        judgments["0"]["gallery"]["reverse"] = "length"
        judgments["17"]["target"] = {"forward": "other", "reverse": "other"}
        d = from_qwen(meta, judgments)
        self.assertEqual(d["control"]["off_x_on"][0][1], 15)
        self.assertEqual(d["control"]["off_x_on"][3][1], 1)
        self.assertEqual(d["dispute"]["off_x_on"][1][0], 49)
        self.assertEqual(d["dispute"]["off_x_on"][1][2], 1)
        del judgments["1"]
        with self.assertRaises(ValueError):
            from_qwen(meta, judgments)
