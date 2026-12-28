import base64
import io
import unittest

import numpy as np
from PIL import Image

import prepare109 as p
from read109 import request


class Inputs(unittest.TestCase):
    def test_reserved_photographs(self):
        for name in p.pool.SKIP:
            for suffix in "_L", "_R", "_S":
                with self.assertRaises(ValueError):
                    p.coordinates(f"{name}{suffix} 1 x 5,6")

    def test_no_class_in_reader(self):
        ch = "x"
        a, b = [request(p.pack(ch, p.printed(ch, True, right)), 1)
                for right in (True, False)]
        self.assertNotEqual(a.pop("images"), b.pop("images"))
        self.assertEqual(a, b)
        self.assertEqual(a["prompt"], "Central letter: x")

    def test_geometry(self):
        rgb = np.arange(184 * 265 * 3, dtype=np.uint8).reshape(184, 265, 3)
        for x, y in ((110, 82), (0, 0), (264, 183)):
            patch = p.crop(rgb, x, y)
            self.assertEqual(patch.shape, (144, 192, 3))
            np.testing.assert_array_equal(rgb[y, x], patch[72, 96])
        with self.assertRaises(ValueError):
            p.crop(rgb, -1, 0)

    def test_same_pixels_before_resizing(self):
        controls = list(p.controls())
        self.assertEqual(len(set(controls)), 16)
        images = set()
        for ch, left, right in controls:
            rgb = p.printed(ch, left, right)
            card = p.pack(ch, rgb)
            data = base64.b64decode(card["png"])
            images.add(data)
            self.assertEqual(request(card, 1)["images"], [data])
            with Image.open(io.BytesIO(data)) as original:
                np.testing.assert_array_equal(np.array(original), rgb)
                with Image.open(io.BytesIO(request(card, 4)["images"][0])) as big:
                    expected = original.resize((768, 576), Image.Resampling.BICUBIC)
                    np.testing.assert_array_equal(np.array(big), np.array(expected))
        self.assertEqual(len(images), 16)

    def test_bad_card(self):
        card = p.pack("x", p.printed("x", False, False))
        for malformed in (dict(card, letter="a)"), dict(card, letter="")):
            with self.assertRaises(ValueError):
                request(malformed, 1)
        with self.assertRaises(ValueError):
            request(card, 2)
