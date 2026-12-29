import base64
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

import numpy as np
from PIL import Image

import prepare129 as prep
import score129 as s
from read129 import engine


def reply(image="seen", answer="not determined"):
    return dict(content=json.dumps(dict(image=image, ink="unclear", answer=answer)), finish="stop")


class WholeRows(unittest.TestCase):
    def test_inventory(self):
        e = ["formula", "2", "$x+y=z$", "80"]
        self.assertTrue(prep.inv.single([e]))
        for row in ([e, e], [e, ["move"]], [e, ["replace", "3", "$q$"]],
                    [e[:3] + ["79"]], [e[:2] + ["no", "80"]]):
            self.assertIsNone(prep.inv.single(row))
        items = list(prep.inv.cases())
        self.assertEqual(len(items), 75)
        self.assertTrue(all(prep.inv.pool.photo(n) not in prep.inv.pool.SKIP for (n, _), _ in items))

    def test_margins_and_prompt(self):
        rgb = np.arange(270 * 220 * 3, dtype=np.uint8).reshape((270, 220, 3))
        data = prep.band(rgb, SimpleNamespace(y0=70, y1=166))
        out = np.asarray(Image.open(io.BytesIO(base64.b64decode(data))))
        np.testing.assert_array_equal(out[:, 32:-32], rgb[15:221])
        cards = [base64.b64encode(bytes([i])).decode() for i in range(75)]
        jobs, request = s.r.jobs(cards)
        self.assertEqual(len(jobs), 76)
        a, b = request((0, 0)), request((37, 1))
        self.assertEqual(a.pop("images"), [])
        self.assertEqual(b.pop("images"), [bytes([37])])
        self.assertEqual(a, b)

    def test_control_and_parse(self):
        self.assertEqual(s.swap([4, 9, 4, 9], ["a", "a", "b", "b"]), [2, 3, 0, 1])
        with self.assertRaises(ValueError):
            s.swap([4, 5], ["a", "a"])
        self.assertEqual(s.parse(reply(answer="$a=b$"))[0], "formula")
        self.assertEqual(s.parse(reply("unavailable", "$a$"))[0], "invalid")
        self.assertEqual(s.parse(reply(answer="$a$ $b$"))[0], "invalid")
        self.assertEqual(s.parse(reply("unavailable"))[0], "unavailable_pass")
        self.assertEqual(s.parse(dict(reply(), finish="length"))[0], "invalid")

    def test_pairing(self):
        g = [tuple("ABC"), tuple("AXZ")]
        whole = s.compare([0, 1], g, g, ["a", "b"], [1, 0], False)
        self.assertEqual((whole["saved"], whole["wins"], whole["win_photos"]), (4, 2, 2))
        part = s.compare([0, 1], g, [g[1], ()], ["a", "b"], [1, 0], False)
        self.assertEqual((part["saved"], part["losses"], part["wins"]), (-2, 1, 1))

    @unittest.skipUnless(os.getenv("ROWS129_HOST"), "use prepared requests for simulated hand-ins")
    def test_seal(self):
        host = Path(os.environ["ROWS129_HOST"])
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work)
            for name in ("packet.json", "plan.json", "sizes.json"):
                (dest / name).write_bytes((host / name).read_bytes())
            plan = engine.decode((dest / "plan.json").read_bytes())["records"]
            lengths = engine.decode((dest / "sizes.json").read_bytes())["sizes"]
            hashes = []
            for j, entry in enumerate(plan):
                pin = entry["pin"]
                path = dest / "calls" / (f"{j:03d}-" + pin + ".json")
                v = reply("seen" if entry["scale"] else "unavailable")
                engine.save_new(path, dict(v, model=engine.ALIAS, request=pin, position=j,
                                usage=dict(prompt_tokens=lengths[pin][0])))
                hashes.append(engine.digest(path.read_bytes()))
            engine.save_new(dest / "sealed.json", dict(plan=s.PLAN, sizes=s.SIZES, replies=hashes))
            result = s.audit(dest)["results"]
            self.assertEqual(result["all"]["signs"], 1218)
            self.assertEqual(result["all"]["strict"]["ties"], 75)
            self.assertEqual(result["no_image"], "unavailable_pass")
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                s.audit(dest)
