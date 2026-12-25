"""Synthetic timing and hardware snapshots only."""
from unittest import TestCase
from sustained import FIELDS, hardware


class Hardware(TestCase):
    def series(self, times=(10,15,20,25)):
        return [dict(zip(FIELDS,(t,40+i,1000+i*10,1024))) for i,t in enumerate(times)]

    def test_partial(self):
        rows = self.series()
        rows[0]["gpu_busy"] = "-1"
        self.assertEqual(hardware(rows,11,26),dict(samples=3,elapsed=10,busy_median=42,busy_range=[41,43],
                                                   held_kib_range=[1024,1024],attributed_read_bytes=20))

    def test_errors(self):
        for times in ((10,25),(10,15,14,20,25),(13,),(17,22,25)):
            with self.assertRaises(ValueError):
                hardware(self.series(times),10,25)
        for k,v in zip(FIELDS[1:],(101,1,-1)):
            rows = self.series()
            rows[1][k] = v
            with self.assertRaises(ValueError):
                hardware(rows,10,25)
