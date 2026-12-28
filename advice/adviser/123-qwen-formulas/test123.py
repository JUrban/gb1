import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import read123 as r
import score123 as s

old = r.old


def reply(answer):
    return dict(finish="stop", content=json.dumps(dict(
        argument="first", rival="second", answer=answer, certainty=63)))


class OneAnswer(unittest.TestCase):
    def test_request(self):
        packet = ("brief", {1: "A ⟦1⟧ B"})
        before = old.request(packet, 1)
        after = r.request(packet, 1)
        self.assertEqual(set(after["schema"]["required"]), {"argument", "rival", "answer", "certainty"})
        self.assertTrue(after["system"].startswith(packet[0]))
        for field in ("prompt", "images", "max_tokens"):
            self.assertEqual(before[field], after[field])

    def test_strict_answers(self):
        for ans in ("$x$", "nothing", "not determined"):
            self.assertEqual(s.parse(reply(ans)), (ans, 63, "first second", False))
        for ans in ("x", "", "$x$ or $y$", "not determined $x$", "$x$\n$y$", "-", None):
            self.assertTrue(s.parse(reply(ans))[-1])
        self.assertTrue(s.parse(dict(reply("$x$"), finish="length"))[-1])

    def test_read_and_grade(self):
        def serve(server, route, body=None):
            if route == "/v1/models":
                return {"data": [{"id": old.ALIAS}]}
            self.assertEqual(route, "/v1/chat/completions")
            return dict(choices=[dict(message=reply("nothing"), finish_reason="stop")],
                        usage=dict(prompt_tokens=500))
        with tempfile.TemporaryDirectory() as work, patch.object(old.Server, "request", serve):
            dest = Path(work)
            study = s.previous.study
            for name in old.PAGES:
                folder = dest / name
                folder.mkdir()
                text = ((study.m.H91 / "pages.md").read_text() if name == "original"
                        else study.packet.packet()[0])
                (folder / "pages.md").write_text(text)
                (folder / "TASK.md").write_bytes((study.m.H91 / "TASK.md").read_bytes())
            with patch.object(old.Ask, "text_size", lambda self, **job:
                              (old.digest(self.body(**job)), 500, old.BUDGET + old.ANSWER)):
                r.run(dest, "plan")
            self.assertEqual(old.digest((dest / "plan.json").read_bytes()), s.PLAN)
            plan, replies, _ = r.run(dest, "read")
            self.assertEqual(len(replies), 128)
            with patch.object(s, "SIZES", old.digest((dest / "sizes.json").read_bytes())):
                scored = s.audit(dest)["scores"]
                self.assertEqual(scored["invalid"], {"original": 0, "revised": 0})
                self.assertEqual(scored["revised"]["all_formula"], {"false_empty": 28})
                self.assertEqual(scored["revised"]["new_empty"], {"correct": 8})
                self.assertEqual(scored["revised"]["both_correct"], 0)
                bad = next((dest / "calls").glob("*.json"))
                bad.write_bytes(bad.read_bytes() + b" ")
                with self.assertRaises(ValueError):
                    s.audit(dest)
