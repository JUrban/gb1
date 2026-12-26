import itertools
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import three as m


class Three(unittest.TestCase):
    def test_exact_agreement_and_reversion(self):
        picked,_,stats = m.choices(["a","b","c"],["z","b","x"],["z","b","y"],["z","b","c"])
        self.assertEqual(picked,["z","b","c"])
        self.assertEqual(stats,dict(accepted=1,bounded=1,optical=1))
        self.assertEqual(m.choices(["¤"],["x"],["x"],[])[0],["¤"])
        self.assertEqual(m.choices(["a"],["a","a"],["a","x"],[])[0],["a"])

    def test_all_combinations(self):
        seqs = [list(v) for i in range(3) for v in itertools.product("ab",repeat=i)]
        for base,a,b in itertools.product(seqs,repeat=3):
            s,paths,_ = m.choices(base,a,b,[])
            for j,seq in enumerate((base,a,b)):
                self.assertEqual(list(itertools.chain.from_iterable(v[j] for v in paths)),seq)
            outcomes = [list(itertools.chain.from_iterable(v)) for v in itertools.product(*paths)]
            self.assertIn(s,outcomes)
            for ref in seqs:
                expected = min(m.word_edits(" ".join(ref)," ".join(seq))["errors"] for seq in outcomes)
                self.assertEqual(m.bounds(paths,ref),expected)

    def test_isolated_reversions_go_both_ways(self):
        counts = m.Counter()
        item = m.compare_row(["a c b","x c y","x c y","x c y"],"a c y",counts)
        self.assertEqual(counts["span_reversion_better"],1)
        self.assertEqual(counts["span_reversion_worse"],1)
        self.assertEqual(item["measures"]["span"]["errors"],1)

    def test_stops_before_reading_without_receipts(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m,"archive") as archive:
            root = Path(td)
            with self.assertRaises((FileNotFoundError,ValueError)):
                m.evaluate(root,root,root,"pilot")
            archive.assert_not_called()
