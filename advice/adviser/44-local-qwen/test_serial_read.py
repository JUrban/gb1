from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import serial_read as serial


def sample():
    jobs = []
    for i in range(170):
        p, row = i % 16, i // 16
        for rev in (True, False):
            record = dict(page=p, row=row, condition="image", reverse=rev, index=2, digest=str(i))
            jobs.append((record, str((i, rev)), [b"\xff\xd8\xff" + bytes([i])]))
    return jobs


class SerialReader(unittest.TestCase):
    def test_orders(self):
        jobs = sample()
        settings, _ = serial.plan(jobs)
        self.assertEqual(settings, serial.plan(jobs[::-1])[0])
        def sortkey(text):
            return sha256(("serial-v1/" + text).encode()).hexdigest()
        keys = {(i%16, i//16) for i in range(170)}
        ordered = sorted(keys, key=lambda x:sortkey("%d/%d" % x))
        locations = {next(k for k in ordered if k[0] == p) for p in range(16)}
        extra = (k for k in ordered if k not in locations)
        while len(locations) < 24:
            locations.add(next(extra))
        for s, order in enumerate(settings["orders"], 1):
            want = sorted([[p,i,r] for p,i in locations for r in (False,True)],
                          key=lambda k: sortkey("%d/%d/%d/%d" % (s,*k)))
            self.assertEqual(want, [item["address"] for item in order])
        self.assertNotEqual(*settings["orders"])

    def test_bad_jobs(self):
        jobs = sample()
        for bad in (jobs[1:], jobs+[jobs[0]], jobs[1:]+[jobs[2]]):
            with self.assertRaises(ValueError):
                serial.plan(bad)
        jobs[0][2][0] = b"x"
        with self.assertRaises(ValueError):
            serial.plan(jobs)

    def test_fail_closed(self):
        row = dict(sample()[0][0], call={"sha256":"123"}, ceiling=64)
        spec = dict(address=[0,0,True], bodies=["123", "456"])
        serial.check(row, spec)
        for arg in (dict(ceiling=256), dict(reverse=False), dict(row=1),
                    dict(call=None, answer="rival")):
            with self.assertRaises(ValueError):
                serial.check(dict(row, **arg), spec)

    def test_isolation_and_replay(self):
        result = dict(choices=[dict(finish_reason="stop", message={"content":'{"pick":"X"}'})])
        with TemporaryDirectory() as d, patch.object(serial.reader,"jobs", return_value=sample()), \
                patch.object(serial.reader.Reader,"check"), redirect_stdout(StringIO()):
            out = Path(d)/"fresh"
            with patch.object(serial.reader.Reader,"request",return_value=result) as request:
                original = serial.study(None,out,"read")
                self.assertEqual(request.call_count,96)
                with self.assertRaises(FileExistsError):
                    serial.study(None,out,"read")
            self.assertEqual(original, serial.study(None,out,"replay"))
            files = [set(p.name for p in (out/s/"requests").iterdir()) for s in ("1","2")]
            self.assertEqual(len(files[0]), 48)
            self.assertEqual(*files)
            next((out/"2"/"requests").iterdir()).write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "seal"):
                serial.study(None,out,"replay")
