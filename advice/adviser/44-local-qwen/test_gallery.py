import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

import gallery_match as match
from gallery_score import score


class Left:
    model = "test"
    def check(self):
        pass

    def request(self, route, body):
        content = match.decode(body)["messages"][1]["content"]
        assert len(content) == 2 and content[0]["type"] == "image_url"
        assert content[1]["text"] == match.PROMPT
        return dict(choices=[dict(finish_reason="stop", message={"content": '{"match":"left"}'})],
                    usage=dict(completion_tokens=6))


class Gallery(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.gallery = Path(temporary.name)
        self.dest = self.gallery / "test"
        bank = {}
        for i in range(4):
            name = f"Hs973-212_p{i+1:03d}_l01_w01.png"
            bank.setdefault("eins" if i < 2 else "zwei", []).append(name)
            image = Image.new("L", (64, 96), 0)
            x = 10 if i < 2 else 50
            image.paste(255, (x, 20, x + 7, 70))
            image.save(self.gallery / name)
        match.save_new(self.gallery / "index.json", bank)

    def test_positions(self):
        match.prepare(self.gallery, self.dest, 1)
        match.read(self.dest, Left(), 1)
        result = score(self.gallery, self.dest, 1)
        self.assertEqual(result["correct"], 2)
        self.assertEqual(result["inconsistent"], 2)
        self.assertEqual(result["credit_per_method"], dict(model=1, width=1, pixels=2))
        self.assertFalse(result["qualified"])
        with self.assertRaises(FileExistsError):
            match.read(self.dest, Left(), 1)
        path = self.dest / "frozen.json"
        records = match.decode(path.read_bytes())
        records.reverse()
        path.write_bytes(json.dumps(records).encode())
        with self.assertRaisesRegex(ValueError, "Key mismatch"):
            score(self.gallery, self.dest, 1)

    def test_source_guard(self):
        for p in match.BANNED:
            with self.assertRaises(ValueError):
                match.page(f"Hs973-212_p{p:03d}_l01_w01.png")
        with self.assertRaises(ValueError):
            match.page("../Hs973-212_p051_l01_w01.png")
        with self.assertRaises(ValueError):
            match.pairs(self.gallery, 2)
