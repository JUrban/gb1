from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import score124 as grade
from read124 import engine, jobs, request, run, VIEWS, ORDERS, PACKET


def reply(choice):
    return dict(finish="stop", content=json.dumps(dict(
        governor="g", rival="r", evidence="e", choice=choice)))


class Contrasts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet, cls.cards, cls.stats, cls.refs = grade.inputs()
        cls.plan = [dict(arm=a, number=n) for a, n in jobs()]

    def test_matched_cards(self):
        self.assertEqual(self.stats["equal_length"], 15)
        self.assertEqual(self.stats["maximum_difference"], 1)
        self.assertEqual(self.stats["words"], [491, 490])
        for card in self.packet:
            self.assertEqual(card["row"].count("[?]"), 1)
            for w in card["words"]:
                self.assertIn(w.upper(), card["contrast"].split())
                self.assertNotIn(w, card["unrelated"].lower().split())
            for view in VIEWS:
                a, b = [json.loads(request(card, view, o)["prompt"]) for o in ORDERS]
                self.assertEqual(a, dict(b, A=b["B"], B=b["A"]))
                self.assertEqual(a["passage"], card[view])

    def test_order_and_damage(self):
        replies = [reply("A")] * 96
        fixed = grade.evaluate(self.cards, self.refs, self.plan, replies)
        for view in VIEWS:
            self.assertEqual(fixed["views"][view]["choices"], {"order_differs": 16})
            self.assertEqual(fixed["views"][view]["all"]["net"], 0)
        changes = []
        for arm, n in jobs():
            view, direction = arm.split("_")
            q, pair, _ = self.cards[n - 1]
            word = q.site.pair[0 if view == "contrast" else 1]
            ix = pair.index(word) ^ int(direction == "reverse")
            changes.append(reply("AB"[ix]))
        scored = grade.evaluate(self.cards, self.refs, self.plan, changes)
        self.assertEqual(scored["net_contrast_minus_unrelated"]["all"], -8)
        self.assertEqual(scored["views"]["contrast"]["all"]["fix"], 4)
        self.assertEqual(scored["views"]["contrast"]["all"]["harm"], 12)
        self.assertEqual(scored["changed_from_alone"], 16)

    def test_missing_and_invalid(self):
        self.assertEqual(grade.parse(dict(reply("B"), finish="length"), "forward"), "invalid")
        self.assertEqual(grade.decision("invalid", "B"), "invalid")
        self.assertEqual(grade.decision("pass", "pass"), "pass")
        with self.assertRaises(ValueError):
            grade.evaluate(self.cards, self.refs, self.plan[:-1], [reply("A")] * 95)
        with self.assertRaises(ValueError):
            grade.evaluate(self.cards, self.refs, [self.plan[0]] * 96, [reply("A")] * 96)

    def test_server_and_offline(self):
        calls = Counter()
        def serve(server, route, body=None):
            if route == "/v1/models":
                return dict(data=[dict(id=engine.ALIAS)])
            self.assertEqual(route, "/v1/chat/completions")
            calls[engine.digest(body)] += 1
            return dict(choices=[dict(message=reply("pass"), finish_reason="stop")],
                        usage=dict(prompt_tokens=500))
        with tempfile.TemporaryDirectory() as work, patch.object(engine.Server, "request", serve):
            dest = Path(work)
            self.assertEqual(engine.lock(dest / "packet.json", self.packet, True), PACKET)
            with patch.object(engine.Ask, "text_size", lambda self, **job:
                              (engine.digest(self.body(**job)), 500, engine.BUDGET + engine.ANSWER)):
                run(dest, "plan")
            run(dest, "read")
            self.assertEqual(len(calls), 96)
            with patch.object(grade, "SIZES", engine.digest((dest / "sizes.json").read_bytes())):
                scored = grade.audit(dest)
                self.assertEqual(scored["results"]["changed_from_alone"], 0)
                bad = next((dest / "calls").glob("*.json"))
                bad.write_bytes(bad.read_bytes() + b" ")
                with self.assertRaises(ValueError):
                    grade.audit(dest)
