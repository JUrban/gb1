from io import StringIO
import unittest

from fit_report import resources


DATA = """utc,fit,epoch,gpu_busy,vram,avail
100,3,0,85,11,101
108,3,1,80,10,102
116,3,1,90,12,100
124,3,100,2,17,99
"""


class Report(unittest.TestCase):
    def test_skip_registration(self):
        self.assertEqual(resources(StringIO(DATA),3),
                         dict(samples=3,first_epoch=0,last_epoch=1,span_s=16,
                              median_gpu_busy_percent=85,max_vram_bytes=12,min_available_kib=100))

    def test_bad_samples(self):
        for a,b in [("108,3","108,4"), ("116,3","108,3"), ("116,3,1","116,3,0"),
                    (",90,",",101,"), (",85,",",-1,"), (",10,",",0,")]:
            with self.subTest(a=a,b=b), self.assertRaises(ValueError):
                resources(StringIO(DATA.replace(a,b)),3)
