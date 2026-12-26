from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from local_pass import Client, Cutoff, identity, one, selection

from qwen_text import text_groups


class Pass(unittest.TestCase):
    def setUp(self):
        page = "PAGE 008\n\nrow 01\n  raw   : er\n  first : es\n"
        self.targets,self.req = next(text_groups(page,"German",8))
        self.reader = Client()
        self.pins = identity(self.reader,self.req)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.answer = dict(choices=[dict(finish_reason="stop",message=dict(
            content='{"01":{"strict":"er","best":"er","changes":[]}}'))],usage={"completion_tokens":12})

    def call(self,client):
        return one(client,self.base,"text",8,self.targets,self.req,self.pins,False)

    def test_isolation(self):
        s,t = selection("pilot"),selection("extension")
        self.assertEqual((len(s),len(t),len(set(s+t))),(12,63,75))

    def test_retry_and_replay(self):
        with patch.object(self.reader,"request",side_effect=[Cutoff(),self.answer]):
            answer = self.call(self.reader)
        self.assertTrue(answer[1]["retry"])
        self.assertEqual(answer[0]["01"]["strict"],"er")
        self.assertEqual(self.call(Client(True)),answer)
        (self.base/"requests"/(self.pins[1]+".json")).unlink()
        with patch.object(self.reader,"request",side_effect=AssertionError), self.assertRaises(FileNotFoundError):
            self.call(self.reader)

    def test_failure_retains_first(self):
        with patch.object(self.reader,"request",side_effect=[Cutoff(),Cutoff()]):
            answer = self.call(self.reader)
        self.assertEqual((answer[0],answer[1]["status"]),({},"length"))
        self.assertEqual(self.call(Client(True)),answer)

    def test_mismatch_before_request(self):
        self.req["prompt"] += "!"
        with patch.object(self.reader,"request",side_effect=AssertionError),self.assertRaises(ValueError):
            self.call(self.reader)
