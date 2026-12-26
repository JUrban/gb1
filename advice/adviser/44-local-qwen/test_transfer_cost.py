from unittest import TestCase
from unittest.mock import patch
import transfer_cost as cost


class Counters(TestCase):
    def test_strict_pairing(self):
        pages = ["A001", "B002"]
        header = "Waiting\nStart time\n"
        rows = ("text/page/A001/0: 1.032 s, 9 output tokens\n"
                "Page B002 2 lines, 0 groups, 0 fallback rows\n"
                "Page A001 3 lines, 1 groups, 0 fallback rows\n")
        last = "Complete read 2 pages in 4.1 s\nVerified time\n"
        got, wall = cost.counters((header+rows+last).splitlines(), "read", pages)
        self.assertEqual((got["A001"], wall), ((3, [(1032,9)]),4.1))
        for bad in (rows+rows, rows.replace("/0:", "/1:"), rows.replace("B002", "B001"),
                    rows.replace("9 output", "? output"), rows.replace("0 fallback", "1 fallback")):
            with self.assertRaises(ValueError):
                cost.counters((header+bad+last).splitlines(), "read", pages)
        with patch.object(cost, "order", return_value=pages):
            with self.assertRaisesRegex(ValueError, "Counter mismatch"):
                cost.compare(header+rows+last, rows.replace("9 output","8 output")+last.replace("read","replay"))

    def test_both_volumes(self):
        a = ("text/page/A001/0: 1.001 s, 9 output tokens\n"
             "Page A001 3 lines, 1 groups, 0 fallback rows\n")
        b = ("text/page/B002/0: 2.062 s, 11 output tokens\n"
             "Page B002 2 lines, 1 groups, 0 fallback rows\n")
        live = "Waiting\nStart time\n"+a+b+"Complete read 2 pages in 4.0 s\nVerified time\n"
        replay = b+a+"Complete replay 2 pages in 0.1 s\n"
        with patch.object(cost, "order", return_value=["A001", "B002"]), \
                patch.object(cost, "PLAN", {"A": (1,1), "B": (1,1)}), \
                patch.object(cost, "ROWS", {"A": 3, "B": 2}):
            got = cost.compare(live, replay)
            self.assertEqual(got["generated_per_wall_second"], 5)
            self.assertEqual(got["volumes"]["B"]["total_request_ms"], 2062)
            for bad in (live+live, live.split("Verified")[0], live.replace("2 lines", "9 lines")):
                with self.assertRaises(ValueError):
                    cost.compare(bad, replay)
