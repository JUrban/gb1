from collections import Counter
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import prepare127 as prep
import read127 as reader


class Cards(unittest.TestCase):
    def test_boundary_and_mask(self):
        def row(word):
            return prep.source.Reading(("excluded",), ("alsoexcluded",), (word,))
        rows = {(1, 1): row("target"), (1, 3): row("context"), (2, 1): row("other")}
        card = prep.row_card(rows, (1, 1), [0])
        self.assertEqual(card, {"eligible": [1], "rows": [None, None, ["target"], None, ["context"]]})
        prompt = reader.message(card)
        self.assertIn("1=target", prompt)
        self.assertIn("+2 context", prompt)
        self.assertNotIn("other", prompt)
        self.assertNotIn("excluded", prompt)
        with self.assertRaises(ValueError):
            prep.row_card(rows, (25, 1), [0])

    def test_server_and_resume(self):
        engine = reader.engine
        cards, keys, _ = prep.build()
        self.assertEqual(sum(len(c["eligible"]) for c in cards), 1198)
        self.assertEqual(len(set(keys)), 396)
        self.assertFalse(any(k[0] in prep.source.c.a.RESERVED for k in keys))
        calls = Counter()
        def serve(server, route, body=None):
            if route == "/v1/models":
                return dict(data=[dict(id=engine.ALIAS)])
            self.assertEqual(route, "/v1/chat/completions")
            calls[engine.digest(body)] += 1
            reply = dict(reason="no", evidence="-", position=0, replacement="-", strength=0)
            return dict(choices=[dict(message=dict(content=json.dumps(reply)), finish_reason="stop")],
                        usage=dict(prompt_tokens=500))

        with tempfile.TemporaryDirectory() as work, patch.object(engine.Server, "request", serve), \
                contextlib.redirect_stdout(io.StringIO()):
            dest = Path(work)
            self.assertEqual(engine.lock(dest / "packet.json", cards, True), reader.PACKET)
            with patch.object(engine.Ask, "text_size", lambda self, **job:
                              (engine.digest(self.body(**job)), 500, engine.BUDGET + engine.ANSWER)):
                reader.run(dest, "plan")
            self.assertEqual(engine.digest((dest / "plan.json").read_bytes()),
                             "07474a429b20329f2f7908bbf2f93dee8695b00f70c0ad1e27c35dd37cb4a439")
            live = reader.run(dest, "read")
            self.assertEqual(len(calls), 396)
            self.assertEqual(live, reader.run(dest, "replay"))
            path = next((dest / "calls").glob("*.json"))
            path.unlink()
            self.assertEqual(live, reader.run(dest, "read"))
            self.assertEqual(sum(calls.values()), 397)
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaises(ValueError):
                reader.run(dest, "replay")
