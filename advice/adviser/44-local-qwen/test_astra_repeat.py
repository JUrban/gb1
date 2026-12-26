from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import astra_repeat as repeat


class Repeat(unittest.TestCase):
    def test_population_and_selection(self):
        plan = repeat.plan()
        self.assertEqual(repeat.digest(plan),"a2fb51befba39d9c9d01cd3c5a88097e62de2daf0153077a017946fca696f9a9")
        fixed = {"A005","A036","A052","B021","B038","B062"}
        self.assertEqual(Counter(p for pages in plan[0].values() for p in pages),Counter({p:2 for p in fixed}))
        for v,n in (("A",13),("B",7)):
            def h(p):
                return hashlib.sha256(f"astra-repeat-v1/{p}".encode()).digest()
            ordered = sorted((p for p in repeat.order() if p[0]==v and p not in fixed),key=h)
            for i,group in enumerate(plan[1:]):
                here = [p for pages in group.values() for p in pages if p[0]==v]
                self.assertCountEqual(here, ordered[n*i:n*i+n])
                self.assertLessEqual(max(map(len,group.values())),5)

    def test_disjoint(self):
        schedule = repeat.plan()
        for team in repeat.TEAMS:
            pages = [p for group in schedule for p in group[team]]
            self.assertEqual(len(set(pages)),len(pages))
            seen = set(repeat.MAPS.get(team,set())) | set(repeat.FIRST[team].split())
            for g, (_,visible) in repeat.groups().items():
                if repeat.REVIEW[g]==team:
                    seen.update(visible)
            self.assertFalse(seen.intersection(pages))
            for sheet in repeat.SHEETS:
                hits = set(pages).intersection(sheet.split())
                self.assertLessEqual(len(hits),1)
                if hits:
                    self.assertFalse(seen.intersection(sheet.split()))

    def test_slot_feasibility_against_enumeration(self):
        teams = "xy"
        for sets in product(("","x","y","xy"),repeat=4):
            allowed = dict(zip("abcd",sets))
            possible = [s for s in product(teams,repeat=4)
                        if s.count("x")==2 and all(t in can for t,can in zip(s,sets))]
            if possible:
                solution = repeat.match("abcd",allowed,2)
                self.assertIn(tuple(solution[k] for k in "abcd"),possible)
            else:
                with self.assertRaises(ValueError):
                    repeat.match("abcd",allowed,2)

    def test_unexpected_visible_neighbour(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            for t,ids in repeat.FIRST.items():
                target = base/"astra-reader"/"teams"/t
                target.mkdir(parents=True)
                (target/"queue.txt").write_text(ids)
            (base/"astra-private").mkdir()
            for group,(pages,visible) in repeat.groups().items():
                target = base/"astra-reader"/"review"/group
                target.mkdir(parents=True)
                plan = dict(reader_team=repeat.REVIEW[group],pages=pages,first=visible,group=group)
                paths = [target/"assignment.json",base/"astra-private"/f"issued-{group}.json"]
                for path in paths:
                    path.write_text(json.dumps(plan))
            repeat.check_issued(base)
            for path in paths:
                path.write_text(json.dumps(dict(plan,first=visible+["A001"])))
            with self.assertRaisesRegex(ValueError,"exposure"):
                repeat.check_issued(base)
