"""Artificial assignments and receipts only."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import context_sources as c


def mock(group="c01"):
    pages, visible = c.groups()[group]
    return dict(model=c.cr.MODEL, reader_team="r1", group=group, pages=pages,
                issued_utc="2026-12-26T02:20:00+00:00", end_utc=c.STOP,
                first={k:"id"+k for k in visible}, ledger="l", tool="t", instruction="i")


class ContextSources(TestCase):
    def test_partition(self):
        groups = c.groups()
        self.assertEqual(len(groups), 16)
        self.assertEqual([k for pages,_ in groups.values() for k in pages], sorted(c.order()))
        self.assertEqual(groups["c05"][1][:4], ["A046","A047","A050","A051"])
        for g,(pages, visible) in groups.items():
            self.assertTrue(all(k[0] == pages[0][0] for k in visible))
            plan = mock(g)
            for team in c.TEAMS:
                fun = lambda: c.check_plan(g, dict(plan,reader_team=team),plan["first"],"l","t","i")
                if c.MAPS.get(team,set()).intersection(visible):
                    with self.assertRaises(ValueError):
                        fun()
                else:
                    fun()

    def test_plan(self):
        plan = mock()
        for patch_fields in (dict(first={}), dict(reader_team="r0"), dict(ledger="x"),
                             dict(issued_utc=c.STOP), dict(group="c02"), dict(pages=plan["pages"][:-1])):
            with self.assertRaises(ValueError):
                c.check_plan("c01",dict(plan,**patch_fields),plan["first"],"l","t","i")

    def test_addendum(self):
        p = mock()
        k = "A001"
        stamp = "2026-12-26T02:22:05+00:00"
        note = dict(model=c.cr.MODEL,stage="contextual",reader_team="r1",review_group="c01",
                    page=k,kind=c.ADDENDUM,revision_sha256="rev",ledger_receipt="rec",assignment="plan",
                    recorded_utc=stamp,added_context={"A003":"idA003"})
        def call(n=note, direct=None):
            return c.source_links(p,k,stamp,"rev","rec","plan",direct or {"A002":"idA002"},
                                  [("c01-A001-A003.json","note",n)])
        self.assertEqual(call(),{"A002":{"first":"idA002","via":"record"},
                                 "A003":{"first":"idA003","via":"addendum","note_sha256":"note"}})
        for key in ("model","stage","reader_team","review_group","page","kind","revision_sha256",
                    "ledger_receipt","assignment","recorded_utc"):
            with self.assertRaises(ValueError):
                call(dict(note,**{key:"bad"}))
        for link in ("A001","A003","B001","A014"):
            with self.assertRaises(ValueError):
                call(direct={link:"id"+link})
        with self.assertRaises(ValueError):
            call(direct={"A002":"stale"})

    def test_gate_first(self):
        with patch.object(c.gate,"prepare",side_effect=ValueError("incomplete")), \
                patch.object(c,"read",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"incomplete"):
                c.scan(Path("."),Path("."),Path("."))
