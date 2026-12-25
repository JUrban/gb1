"""No target or page text reaches the prompt even if present in the source."""
from unittest import TestCase

from h15c import ARMS, ORDERS, present, stratum
from h15c_packet import project


class Blind(TestCase):
    def source(self):
        return dict(toy=[dict(candidates=["U", "V"], examples=[[dict(text="ref-u", image="ref")], []],
                              rows=[dict(text=f"hidden-{i}", places=2, images=[i], page=i) for i in [3, 4]])])

    def test_strip(self):
        packed = project(self.source())
        self.assertNotIn("hidden", str(packed))
        self.assertNotIn("page", str(packed))
        with self.assertRaises(ValueError):
            present(self.source()["toy"][0], 0, "bare", "forward")

    def test_same_context(self):
        q = project(self.source())["toy"][0]
        self.assertEqual(stratum(4, q["rows"][0]), (4, 2, 1))
        for arm in ARMS:
            for order in ORDERS:
                a, left = present(q, 0, arm, order)
                b, right = present(q, 1, arm, order)
                self.assertEqual(a, b)
                self.assertEqual(left[:-1], right[:-1])
                self.assertEqual((left[-1], right[-1]), (3, 4))
                self.assertEqual(left[:-1], ["ref"] if arm == "guide" else [])
                self.assertEqual("ref-u" in a, arm == "guide")
                label = "A" if order == "forward" else "B"
                self.assertIn(label+" = U", a)
                if arm == "guide":
                    self.assertIn("for "+label+"  ref-u", a)

    def test_image_order(self):
        q = project(self.source())["toy"][0]
        q["rows"][0]["images"] = [5, 6]
        self.assertEqual(present(q, 0, "guide", "reverse")[1], ["ref", 5, 6])
        q["rows"][0]["images"].append(7)
        with self.assertRaises(ValueError):
            present(q, 0, "guide", "forward")
