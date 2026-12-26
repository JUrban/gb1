"""One artificial packet without any external data, sockets or image keys."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PIL import Image, ImageDraw

import h19_read as reader
from h19_images import check, flip


def picture(image):
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


class Stub(reader.Client):
    def __init__(self, value):
        super().__init__()
        self.value = value

    def request(self, route, body):
        if self.value == "length":
            raise reader.Failed("length", {})
        return dict(choices=[dict(finish_reason="stop", message=dict(content=self.value))])


class Trial(TestCase):
    def test_flip(self):
        image = Image.new("L", (200, 201), 255)
        draw = ImageDraw.Draw(image)
        draw.rectangle((7, 17, 15, 21), fill=0)
        draw.rectangle((8, 94, 12, 100), fill=0)
        draw.rectangle((45, 54, 60, 67), fill=60)
        draw.rectangle((47, 126, 67, 151), fill=98)
        ink = Image.new("L", (200, 30))
        sheet = Image.new("L", (200, 231))
        sheet.paste(image, (0, 30))
        result = Image.open(BytesIO(check(*map(picture, (sheet, ink, image)))))
        self.assertEqual(result.getpixel((47, 54)), 98)
        self.assertEqual(result.getpixel((7, 17)), 0)
        self.assertEqual(flip(result).tobytes(), image.tobytes())
        with self.assertRaises(ValueError):
            check(*map(picture, (sheet, ink, result)))

    def test_reader(self):
        req = dict(system="compare", prompt="word", images=[picture(Image.new("L", (50, 50)))],
                   schema=reader.SCHEMA, max_tokens=48, tag="trial")
        job = "gallery/reverse/001", req
        for response, decision in (('{"pick":"A"}', "A"), ("{}", "invalid"), ("length", "length")):
            with TemporaryDirectory() as d, redirect_stdout(StringIO()):
                out = Path(d)
                rec = reader.read(out, Stub(response), job)
                self.assertEqual(rec["pick"], decision)
                self.assertEqual(rec, reader.read(out, reader.Client(True), job))
                with self.assertRaises(ValueError):
                    reader.read(out, reader.Client(True), (job[0], dict(req, prompt="different")))

    def test_replay_never_probes_server(self):
        req = dict(system="compare", prompt="word", images=[picture(Image.new("L", (50, 50)))],
                   schema=reader.SCHEMA, max_tokens=48, tag="trial")
        jobs = [("gallery/reverse/001", req)]
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            out = Path(d)
            stub = Stub('{"pick":"A"}')
            with patch.object(reader, "Client", return_value=stub), patch.object(stub, "check") as check:
                live = reader.execute(jobs, out, "read", "packet")
                check.assert_called_once_with()
            with patch.object(reader.Client, "request", side_effect=AssertionError):
                self.assertEqual(live, reader.execute(jobs, out, "replay", "packet"))
                with self.assertRaises(ValueError):
                    reader.execute(jobs, out, "replay", "different")

    def test_blind_roster(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            raw = picture(Image.new("L", (10, 10)))
            key = reader.digest(raw)
            (root/(key+".png")).write_bytes(raw)
            data = reader.encoded({f"{n:03}": dict(words=["eins", "zwei"], forward=key, reverse=key, target=key)
                                   for n in range(1, 133)})
            (root/"questions.json").write_bytes(data)
            with patch.object(reader, "PACKET", reader.digest(data)):
                tasks = dict(reader.cases(root))
                self.assertEqual(len(tasks), 528)
                self.assertEqual(tasks["target/forward/003"]["prompt"], tasks["gallery/forward/003"]["prompt"])
                self.assertIn("A = zwei", tasks["target/reverse/003"]["prompt"])
                self.assertEqual(len(tasks["gallery/reverse/003"]["images"]), 1)
                self.assertEqual(len(tasks["target/reverse/003"]["images"]), 2)
