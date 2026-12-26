from itertools import product
from unittest import TestCase
from PIL import Image, ImageDraw, ImageFont
from h19_gallery import FONT, CATEGORIES, cue, headings, label


class Printed(TestCase):
    def test_orders(self):
        for i, j in product(range(3), repeat=2):
            a, b = CATEGORIES[i], CATEGORIES[j]
            self.assertEqual(cue(a, b), "A" if i > j else "B" if i < j else "tie")
            image = Image.new("L", (1100, 256), 255)
            draw = ImageDraw.Draw(image)
            for letter, y, kind in (("A", 12, a), ("B", 108, b)):
                draw.text((6, y), label(letter, "wort", kind), font=ImageFont.truetype(FONT, 22), fill=0)
            self.assertEqual([x[:2] for x in headings(image, ["wort", "wort"])], [(a, 0), (b, 0)])
            image.putpixel((190, 19), 123)
            with self.assertRaises(ValueError):
                headings(image, ["wort", "wort"])
