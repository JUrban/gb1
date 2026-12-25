"""Small fake mappings, plus an opt-in kernel check on eight temporary pages."""
import ctypes as C
from pathlib import Path
import os
import resource
import sys
import tempfile
import unittest
from unittest.mock import patch

import host_weights as h


class HostWeights(unittest.TestCase):
    def test_exact_path_and_offsets(self):
        path = Path("/a directory/weights")
        lines = [f"0-{end-start:x} r--s {start:x} 00:26 444 {path}" for _, start, end in h.REGIONS]
        h.extents(lines[::-1], path, 444)
        for bad in (lines[1:], lines+lines[:1], [s.replace("r--s", "rw-s") for s in lines],
                    [s+" (deleted)" for s in lines], [s.replace("444 ", "555 ") for s in lines]):
            with self.assertRaises(ValueError):
                h.extents(bad, path, 444)

    def test_exact_chunks(self):
        for limit in (h.PAGE, h.MIB*400, h.LIMIT):
            parts = list(h.chunks(limit))
            self.assertEqual(parts[0][0], h.REGIONS[0][1])
            self.assertEqual(sum(n for _, n in parts), limit)
            for start, n in parts:
                self.assertEqual((start%h.PAGE, n%h.PAGE), (0, 0))
                self.assertTrue(0 < n <= 2*h.MIB)
            by_position = sorted(parts)
            self.assertTrue(all(i+n <= j for (i, n), (j, _) in zip(by_position, by_position[1:])))
        for limit in (0, h.PAGE-1, h.LIMIT+h.PAGE):
            with self.assertRaises(ValueError):
                list(h.chunks(limit))

    def test_reserve_and_soft_limit(self):
        with patch.object(resource, "getrlimit", return_value=(0, 0)):
            with self.assertRaisesRegex(ValueError, "memlock"):
                h.hold(None, None, h.PAGE, 0, 1, None)
        with patch.object(resource, "getrlimit", return_value=(h.PAGE, h.PAGE)), \
                patch.object(h, "memory", return_value=(h.PAGE, 0)):
            with self.assertRaisesRegex(ValueError, "reserve"):
                h.hold(None, None, h.PAGE, 1, 1, None)

    @unittest.skipUnless(sys.platform == "linux" and os.getenv("GB_TEST_MLOCK") == "1", "opt-in Linux test")
    def test_private_file_and_release(self):
        def locked():
            lines = Path("/proc/self/status").read_text().splitlines()
            return int(next(line.split()[1] for line in lines if line.startswith("VmLck:")))*1024
        lib = C.CDLL(None, use_errno=True)
        n = h.PAGE*8
        tiny = (("token", 6*h.PAGE, n), ("per_layer", 0, 6*h.PAGE))
        with tempfile.TemporaryFile() as f, patch.object(h, "REGIONS", tiny), \
                patch.object(h, "memory", return_value=(8192*h.MIB, 8192*h.MIB)), \
                patch.object(h, "pressure", return_value=0.), patch("builtins.print"):
            f.write(b"x"*n)
            f.flush()
            initial = locked()
            def stop():
                if locked() > initial:
                    self.assertEqual(locked()-initial, n)
                    counts = h.measure(lib, f)
                    self.assertEqual(n, sum(t["resident"] for t in counts.values()))
                    raise RuntimeError("simulated server exit")
            with self.assertRaisesRegex(RuntimeError, "simulated server exit"):
                h.hold(lib, f, n, 0, 3, stop)
            self.assertEqual(locked(), initial)
            f.seek(0)
            self.assertEqual(f.read(), b"x"*n)


if __name__ == "__main__":
    unittest.main()
