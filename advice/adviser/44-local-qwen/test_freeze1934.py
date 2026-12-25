"""Public metadata only. A changed listing must fail before any private file lookup."""
from unittest import TestCase
from freeze1934 import audit, public


class Published(TestCase):
    def test_release(self):
        report, prov, chain, weights = public()
        d = audit(report, prov, chain, weights)
        self.assertEqual([d["credits"][k] for k in ("layout","text","collation","formulas_second")], [63,61,61,58])
        for r, p, w in [(report.replace("  layout_only/p024.md", "  p024.md"), prov, weights),
                        (report, prov+b" ", weights), (report, prov, "unknown"),
                        (report.replace("3,043,076", "3,043,077"), prov, weights)]:
            with self.assertRaises(ValueError):
                audit(r, p, chain, w)
