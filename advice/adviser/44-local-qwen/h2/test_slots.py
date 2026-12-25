"""No files from a real reader or manuscript are required."""
from pathlib import Path
from io import BytesIO
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from slots import _jpeg, _thumbnail, number, plan, present, render, rotate, ROW_SIZE


class SlotsTest(unittest.TestCase):
    def test_pure_image_rotation(self):
        keys = [(3, 5), (2, 1), (2, 7), (3, 8), (2, 9)]
        self.assertEqual(rotate(keys), {(2, 1): 7, (2, 7): 9, (2, 9): 1, (3, 5): 8, (3, 8): 5})
        with self.assertRaises(ValueError):
            rotate([(1, 0)])

    def test_preserve_adjacent_marks(self):
        q = number("a¤¤2")
        self.assertEqual(q["n"], 2)
        prompt, frames = present(q, [b"raw"], "brief", None)
        self.assertIn("¤1", prompt)
        self.assertIn("¤2 2", prompt)
        self.assertEqual(frames, [b"raw"])

    def test_grid(self):
        for size in [(280, 260), (1600, 120), (120, 1600), (3072, 137)]:
            p = plan(*size, 1024)
            self.assertLessEqual(abs(p.tokens-1024), 51)
            self.assertLessEqual(abs(p.content_width/p.content_height - size[0]/size[1]),
                                 (max(size)/min(size))*.01)
            self.assertLessEqual(p.left+p.content_width, p.width)
            self.assertLessEqual(p.top+p.content_height, p.height)
        with self.assertRaises(ValueError):
            plan(640, 200, 4096)

    def test_look_thumbnail_unchanged(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "temp.png"
            Image.new("RGB", (1440, 160), "gray").save(path)
            small, budget = render(path, False)
            self.assertEqual(small, _jpeg(_thumbnail(path, ROW_SIZE)))
            self.assertEqual(budget, 225)
            big, tokens = render(path, True)
            with Image.open(BytesIO(big)) as im:
                self.assertEqual((im.width % 32, im.height % 32), (0, 0))
                self.assertEqual(tokens, im.width * im.height // 1024)
