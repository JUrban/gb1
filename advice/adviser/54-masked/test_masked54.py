import unittest
from math import comb

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from cut54 import FONT, extract, target
from ink54 import decide, describe, evidence, fits, rendered
from score54 import rotate
from split54 import locate, trim


def sign(width, rising=True, query=False):
    h = 288 if query else 211
    strip = Image.new("L", (width, h), 255)
    pen = ImageDraw.Draw(strip)
    pen.line(
        (
            6,
            h * 0.25 if rising else h * 0.75,
            width - 10,
            h * 0.75 if rising else h * 0.25,
        ),
        fill=0,
        width=10,
    )
    return strip


def make():
    from h19_gallery import label

    pic = Image.new("L", (1100, 578), 255)
    pen = ImageDraw.Draw(pic)
    sides = [[sign(130), sign(200), sign(120)], [sign(520, False), sign(530, False)]]
    for side, w, y, images in zip(
        "AB", ("test", "genau"), [12, 285], sides, strict=True
    ):
        pen.text(
            (6, y), label(side, w, "exact"), fill=0, font=ImageFont.truetype(FONT, 22)
        )
        x = 20
        for im in images:
            if x + im.width > 1090:
                break
            pic.paste(im, (x, y + 34))
            pen.text((x, y + 247), w, fill=0, font=ImageFont.truetype(FONT, 18))
            x += max(im.width, 12 * len(w)) + 40
    return pic, sides


class Sheets(unittest.TestCase):
    def test_caption_gaps(self):
        from visible54 import captions

        pic, _ = make()
        for gap in (12, 20, 30):
            self.assertEqual(captions(pic, ["exact", "related"], gap), [3, 1])

    def test_frame(self):
        example = sign(222, True, True)
        pic = Image.new("L", (1100, 346), 255)
        pic.paste(example, (30, 40))
        ImageDraw.Draw(pic).rectangle((26, 37, 30 + 222 + 3, 330), outline=0, width=2)
        np.testing.assert_array_equal(target(pic), example)
        pic.putpixel((39, 37), 255)
        with self.assertRaises(ValueError):
            target(pic)

    def test_captions_and_overflow(self):
        pic, sides = make()
        _, cuts = extract(pic, ("test", "genau"))
        self.assertTrue(fits(1100, 560, sign(530)))
        self.assertFalse(fits(1100, 580, sides[1][1]))
        self.assertEqual(list(map(len, cuts)), [3, 1])
        for s, t in zip(sides, cuts, strict=True):
            for direct, seen in zip(s[: len(t)], t, strict=True):
                a, x = describe(direct)
                b, y = describe(seen)
                self.assertEqual(a, b)
                np.testing.assert_array_equal(x, y)
        pic.putpixel((45, 280), 0)
        with self.assertRaises(ValueError):
            extract(pic, ("test", "genau"))

    def test_compare(self):
        big = sign(180, True, True)
        a = [sign(132)]
        b = [sign(132, False)]
        self.assertEqual(
            rendered(big, [a, b]), {"shape": "A", "width": "=", "count": "="}
        )
        self.assertEqual(rendered(big, [b, a])["shape"], "B")
        self.assertEqual(rendered(big, [b, b])["shape"], "=")
        self.assertIsNone(rendered(big, [a, []]))
        with self.assertRaises(ValueError):
            rendered(big, [[big], b])
        with self.assertRaises(ValueError):
            describe(Image.new("L", (10, 211), 255))
        self.assertEqual(trim(big)[1], 1)
        self.assertEqual(trim(sign(72, True, True)), (None, 0))

    def test_rotation_and_mirror(self):
        names = ["c", "b", "a"]
        records = {"c": (None, (40,)), "a": (None, (50,)), "b": (None, (40,))}
        self.assertEqual(rotate(names, records), {1: 0, 0: 2, 2: 1})
        with self.assertRaises(ValueError):
            rotate(["c"], records)
        left = [describe(sign(150)), describe(sign(120))]
        right = [describe(sign(200, False))]
        for queries in (left, right, left + right):
            result = evidence(queries, [left, right])
            np.testing.assert_allclose(result, -evidence(queries, [right, left]))
            self.assertEqual(
                [decide(x) for x in result[:, 1]],
                ["A" if x is not right[0] else "B" for x in queries],
            )

    def test_ambiguous_origin(self):
        self.assertEqual(locate("a", "b", "b", ("a", "b")), "chain")
        self.assertEqual(locate("a", "b", "a", ("a", "b")), "reference")
        self.assertEqual(locate("a", "b", "c", ("a", "b")), "other")
        self.assertEqual(locate("aa", "bb", "ab", ("a", "b")), "no_match")
        self.assertEqual(locate("aa", "ab", "a", ("a", "b")), "first_unaligned")

    def test_tail(self):
        # 4 of 19 opposing votes retained, 16 of 19 in Opus-chain direction.
        w = [comb(16, j) * comb(3, 4 - j) for j in range(1, 5)]
        self.assertAlmostEqual(sum(x for x in w if x <= w[1]) / sum(w), 0.0970072, 7)
