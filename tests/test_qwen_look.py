"""Exercise the local image adapter on synthetic prepared material."""

from io import BytesIO
import json
from math import ceil
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import qwen_look


def reading(number, now, first=None, extra=""):
    first = now if first is None else first
    return f"row {number:02d}\n  raw   : {first}\n  first : {first}\n  now   : {now}{extra}"


def check(word, to="", verdict="corrected", sure=96):
    return {"word": word, "verdict": verdict, "to": to, "seen": "two signs, the second is raised", "sure": sure}


def answer(final, *checks):
    return {"final": final, "checks": list(checks)}


class QwenLookTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.page = 3
        for directory in ("pages", "rows/p003", "gallery"):
            (self.folder / directory).mkdir(parents=True, exist_ok=True)

    def prepare(self, rows, images):
        text = "PAGE 003\n\n" + "\n\n".join(rows) + "\n"
        (self.folder / "pages/p003.txt").write_text(text, encoding="utf-8")
        for number in images:
            Image.new("RGB", (2080, 250), (200, 200, 200)).save(self.folder / f"rows/p003/r{number:02d}.jpg")

    def test_batch_and_gallery_budget(self):
        self.prepare([
            reading(0, "mengen bildung", "mengen ordnung", "\n  guess : mengen regelung\n      changed: ordnung -> bildung (alt, 85 %)"),
            reading(1, "¤ ¤"),
            "row 02\n  known : versteckter text",
            reading(3, "formel bewegung"),
            "row 04   [not read by the recogniser]",
            "row 05   [not read by the recogniser]  (no image)",
            reading(6, "folgerungen"),
            reading(7, "grundlage"),
            reading(8, "gliederung"),
        ], images=[0, 1, 2, 3, 4, 6, 7, 8])
        gallery = {
            "ordnung": ["crop_p010_l00_w00.png"],
            "bildung": ["crop_p011_l00_w00.png"],
            "mengen": ["crop_p012_l00_w00.png"],
            "regelung": ["crop_p025_l00_w00.png", "../crop_p013_l00_w00.png"],
            "formel": ["crop_p003_l00_w00.png", "crop_p014_l00_w00.png"],
            "bewegung": ["crop_p017_l00_w00.png"],
            "folg": ["crop_p015_l00_w00.png"],
            "folgerung": ["crop_p016_l00_w00.png"],
            "sonstiges": ["crop_p015_l00_w00.png"],
        }
        (self.folder / "gallery/index.json").write_text(json.dumps(gallery), encoding="utf-8")
        for n in (10, 11, 12, 14, 15, 16, 17):
            Image.new("L", (250, 80), 32).save(self.folder / f"gallery/crop_p{n:03d}_l00_w00.png")
        # A file from an excluded page must never be opened, even when it heads the index list.
        for n in (3, 25):
            (self.folder / f"gallery/crop_p{n:03d}_l00_w00.png").write_text("not an image", encoding="utf-8")

        responses = {
            "00": answer("mengen ordnung", check("bildung", "ordnung", verdict="reverted")),
            "03": answer("formel bewegung", check("formel", verdict="confirmed")),
            "04": answer(""),
            "06": answer("folgerungen"),
            "07": answer("grundlage"),
            "08": answer("gliederung"),
        }
        requests = []

        def ask(**request):
            requests.append(request)
            props = request["schema"]["properties"]
            keys = props["rows"]["required"]
            self.assertEqual(list(props["rows"]["properties"]), keys)
            self.assertFalse(props["rows"]["additionalProperties"])
            self.assertEqual(props["page"]["enum"], [3])
            self.assertLessEqual(len(keys), 3)
            self.assertLessEqual(len(request["images"]), len(keys) + 1)
            self.assertTrue(request["max_tokens"] > 0)
            self.assertIn("Gabelsberger", request["system"])
            self.assertNotIn("versteckter text", request["prompt"])
            token_budget = 0
            for encoded in request["images"]:
                with Image.open(BytesIO(encoded)) as image:
                    self.assertEqual(image.format, "JPEG")
                    token_budget += ceil(image.width / 32) * ceil(image.height / 32) * 4
            self.assertLessEqual(token_budget, 3500)
            return {"page": 3, "rows": {key: responses[key] for key in keys}}

        result = qwen_look.read_page(self.folder, self.page, ask)
        self.assertEqual([r["tag"] for r in requests], ["look-p003-r00-04", "look-p003-r06-08"])
        self.assertIn("Target images in order: row 00, row 03, row 04", requests[0]["prompt"])
        self.assertIn("TARGET row 00\n  raw", requests[0]["prompt"])
        self.assertIn("CONTEXT row 06: folgerungen", requests[0]["prompt"])
        self.assertIn("Labels in order: ordnung, bewegung, bildung", requests[0]["prompt"])
        self.assertIn("Labels in order: folgerung.", requests[1]["prompt"])
        self.assertEqual(result["page"], 3)
        self.assertEqual(list(result["rows"]), ["00", "03", "06", "07", "08"])
        self.assertEqual(result["rows"]["00"], responses["00"])
        self.assertNotIn("to", result["rows"]["03"]["checks"][0])

    def test_noop_preserves_detached_punctuation(self):
        for now in ("wort , wort .", "dann gilt ¤ .", "wort, wort."):
            row = qwen_look.Row("00", "", {"now": [now]})
            kept, reason = qwen_look._validate_row(row, answer(now))
            self.assertIsNone(reason)
            self.assertEqual(kept["final"], now)

    def test_conservative_fallbacks(self):
        self.prepare([
            reading(0, "erstes ¤ wort"),
            reading(1, "zweite zeile"),
            reading(2, "dritte zeile"),
            reading(3, "letzte zeile"),
            reading(4, "füna zeile", "fünfte zeile"),
        ], images=range(5))
        responses = {
            "00": answer("erstes wort", check("¤", "")),
            "01": answer("", check("zweite zeile", "")),
            "02": answer("dritte formel", check("dritte", verdict="confirmed")),
            "03": answer("letzte vertauschung", check("zeile", "vertauschung", sure=85)),
            "04": answer("fünfte zeile", check("füna", "fünfte", verdict="reverted", sure=85)),
        }

        def ask(**request):
            keys = request["schema"]["properties"]["rows"]["required"]
            return {"page": 3, "rows": {key: responses[key] for key in keys}}

        with self.assertLogs("qwen_look", level="WARNING") as logs:
            result = qwen_look.read_page(self.folder, self.page, ask)
        self.assertIn("discarded proposed readings for 4 rows", logs.output[0])
        for reason in ("formula placeholder", "empty an existing row", "edits do not match", "insufficient ink"):
            self.assertIn(reason, logs.output[0])
        self.assertEqual([item["final"] for item in result["rows"].values()],
                         ["erstes ¤ wort", "zweite zeile", "dritte zeile", "letzte zeile", "fünfte zeile"])
        self.assertEqual(result["rows"]["02"]["checks"][0]["verdict"], "confirmed")

    def test_unread_rows_and_insertions(self):
        self.prepare([
            "row 00   [not read by the recogniser]",
            "row 01   [not read by the recogniser]",
            reading(2, "eine zeile", "eine weitere zeile"),
        ], images=range(3))
        responses = {
            "00": answer("ein neuer absatz", check("", "ein neuer absatz", sure=95)),
            "01": answer("fehlende zeile", check("", "fehlende zeile", sure=75)),
            "02": answer("Eine weitere zeile", check("", "weitere", sure=85)),
        }
        with self.assertLogs("qwen_look", level="WARNING"):
            result = qwen_look.read_page(self.folder, self.page, lambda **_: {"page": 3, "rows": responses})
        self.assertEqual(list(result["rows"]), ["00", "02"])
        self.assertEqual(result["rows"]["00"]["final"], "ein neuer absatz")
        self.assertEqual(result["rows"]["02"]["final"], "eine weitere zeile")

    def test_incomplete_or_malformed_batch_fails(self):
        self.prepare([reading(0, "bestätigung"), reading(1, "frage")], images=[0, 1])
        responses = [
            {"page": 3, "rows": {"00": answer("bestätigung")}},
            {"page": 3, "rows": {"00": answer("bestätigung"), "1": answer("frage")}},
            {"page": 4, "rows": {"00": answer("bestätigung"), "01": answer("frage")}},
            {"page": 3, "rows": {"00": answer("bestätigung"), "01": {"final": "frage"}}},
            {"page": 3, "rows": {"00": answer("bestätigung"), "01": answer("frage", check("frage", sure=True))}},
        ]
        for response in responses:
            with self.subTest(response=response), self.assertRaisesRegex(ValueError, "look-p003-r00-01"):
                qwen_look.read_page(self.folder, self.page, lambda **_: response)

    def test_no_gallery_or_eligible_images(self):
        self.prepare([reading(0, "¤"), reading(1, "text")], images=[0])
        with self.assertLogs("qwen_look", level="INFO") as logs:
            result = qwen_look.read_page(self.folder, self.page, lambda **_: self.fail("unexpected model request"))
        self.assertEqual(result, {"page": 3, "rows": {}})
        self.assertIn("1 rows have no prepared strip", logs.output[0])

    def test_prepared_files_cannot_be_symlinks(self):
        self.prepare([reading(0, "text")], images=[])
        (self.folder / "rows/p003/r00.jpg").symlink_to(self.folder / "pages/p003.txt")
        with self.assertRaisesRegex(ValueError, "regular file inside the look folder"):
            qwen_look.read_page(self.folder, self.page, lambda **_: self.fail("unexpected model request"))


if __name__ == "__main__":
    unittest.main()

def test_local_image_adapter():
    """Expose the synthetic unittest cases to scripts/run_tests.py."""
    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromTestCase(QwenLookTests).run(result)
    if not result.wasSuccessful():
        raise AssertionError(result.errors + result.failures)
