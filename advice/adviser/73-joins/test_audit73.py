"""Synthetic calibration and ruling checks. No manuscript data or answers."""
from argparse import Namespace
from collections import Counter
import contextlib
import io
from itertools import combinations
import json
from pathlib import Path
import sys
import tempfile
import unittest

import audit73 as audit

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
import joins


def synthetic(folder, fault, confidence=70):
    key, places, known = {}, [], []
    readers = [["place\torder\tcertainty\twhy"] for _ in range(2)]
    for i in range(1, 20):
        pid, place = f"q{i:03}.1", f"example{i}"
        letters = {"A": 1, "B": 0} if i % 2 else {"A": 0, "B": 1}
        key[pid] = dict(place=place, letters=letters)
        places.append(dict(id=place, run="example", orders=[dict(rulings={}), dict(rulings={"x": "own"})]))
        if i <= 10:
            known.append(place + ("\tlist" if i <= 7 else "\tx=own") + "\tfixture")
        for r, sheet in enumerate(readers):
            # One open agreement, three known departures. One known error if requested.
            choice = int(8 <= i <= 11)
            c = confidence
            if fault and r == 1 and i == 1:
                choice, c = 1, fault
            letter = next(k for k, v in letters.items() if v == choice)
            sheet.append(f"{pid}\t{letter}\t{c}\tleft")
    keyfile, table, truth, a, b = [folder / x for x in ("key", "places", "known", "a", "b")]
    keyfile.write_text(json.dumps(key))
    table.write_text(json.dumps(places))
    truth.write_text("\n".join(known) + "\n")
    for path, sheet in zip((a, b), readers):
        path.write_text("\n".join(sheet) + "\n")
    return keyfile, [table], truth, [a, b]


def compare(fault=0, confidence=70):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        args = synthetic(d, fault, confidence)
        key, places, known, readers = args
        cli = Namespace(key=key, places=places, known=known, answers=",".join(map(str, readers)),
                        rulings=d/"out", by="synthetic", min=70, need=8, max_wrong=1, sure=80)
        with contextlib.redirect_stdout(io.StringIO()):
            joins.cmd_score(cli)
        proposed = (d/"out").read_text().splitlines()
        result = audit.audit(*args)
        return dict(exported=len(proposed), **result)


class Cases(unittest.TestCase):
    def test_smaller_calibration_list_policy(self):
        gold = {i:int(i==4) for i in range(5)}
        for certainty, passes in ((70,True), (79,True), (80,False)):
            vote = {i:(0,certainty) for i in range(9)}
            report, proposals = audit.classify([vote,vote],gold,need=4)
            self.assertEqual(report["readers"][0]["qualified"],passes)
            self.assertEqual(report["counts"].get("settled_list",0),4 if passes else 0)
            self.assertFalse(proposals)
        for abstain in gold:
            vote = {i:(None if i==abstain else 0,79) for i in gold}
            self.assertTrue(audit.qualify(vote,gold,need=4)["qualified"])
        vote = {i:(None if i in (0,4) else 0,79) for i in gold}
        self.assertFalse(audit.qualify(vote,gold,need=4)["qualified"])

    def test_smaller_panel_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            key, tables, truth, sheets = synthetic(Path(tmp),0)
            table, = tables
            table.write_text(json.dumps(audit.load(table)[:9]))
            key.write_text(json.dumps(dict(list(audit.load(key).items())[:9])))
            lines = truth.read_text().splitlines()
            truth.write_text("\n".join(lines[:4]+lines[7:8]))
            for sheet in sheets:
                sheet.write_text("\n".join(sheet.read_text().splitlines()[:10]))
            self.assertRaises(ValueError,audit.audit,key,tables,truth,sheets)
            result = audit.audit(key,tables,truth,sheets,ms1934=True)
            self.assertEqual(result["counts"],dict(known=5,settled_list=3,proposed=1))

    def test_published_counts(self):
        data = Path(__file__).resolve().parents[3] / "annotations/joins_h61"
        paths = [data/(s+".json") for s in ("n79","n20","reh","g1")]
        sheets = [data/("answers_"+s+".tsv") for s in ("opus","sonnet")]
        result = audit.audit(data/"key.json", paths, data/"known.tsv", sheets)
        self.assertEqual(result["counts"], dict(known=10, proposed=1, settled_list=5, open=3))
        self.assertEqual(result["proposed_lines"],1)
        self.assertEqual([(r["decided"],r["wrong"],r["qualified"]) for r in result["readers"]],
                         [(9,0,True), (10,0,True)])
        key = audit.load(data/"key.json")
        places = {p["id"]:p for f in paths for p in audit.load(f)}
        known = audit.truth(data/"known.tsv",places)
        records = [audit.answers(s,key) for s in sheets]
        counts = Counter()
        for pid,k in key.items():
            p = places[k["place"]]
            if p["kind"]!="edge" or p["run"] not in ("N79","N20"):
                continue
            (x,c),(y,d) = [r[pid] for r in records]
            self.assertTrue(x in (None,0) and y in (None,0))
            status = "undecided" if None in (x,y) else "both70" if min(c,d)>=70 else "below"
            counts[k["place"] in known,status] += 1
        self.assertEqual(counts,{(True,"both70"):3, (True,"undecided"):1,
                                 (False,"both70"):5, (False,"below"):2})

    def test_registered_boundary(self):
        for fault, confidence, expected in ((0,70,1), (79,70,1), (80,70,0), (0,69,0)):
            both = compare(fault, confidence)
            self.assertEqual(both["proposed_lines"], expected)
            self.assertEqual(both["exported"], expected)

    def test_wrong_known_is_only_reported(self):
        known = {i:0 for i in range(10)}
        vote = {i:(int(i == 1),79) for i in known}
        report, decisions = audit.classify([vote, vote], known)
        self.assertEqual(report["counts"], dict(known=10, report_contradiction=1))
        self.assertFalse(decisions)

    def test_decided_minimum_and_abstention_baseline(self):
        gold = {i:int(i > 6) for i in range(10)}
        def accepts(skipped):
            vote = {i:(None if i in skipped else 0,79) for i in gold}
            return audit.qualify(vote, gold)["qualified"]
        self.assertEqual(sum(accepts(x) for x in combinations(gold,2)), 3)
        self.assertFalse(accepts([7,8,9]))
        self.assertFalse(accepts([]))

    def test_invalid_or_duplicate_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = synthetic(Path(tmp), 0)
            path = args[-1][-1]
            text = path.read_text()
            for change in (text.replace("70", "170", 1), text + text, text.rsplit("\n", 2)[0],
                           text.replace("\tA\t","\tA or B\t",1)):
                path.write_text(change)
                self.assertRaises(ValueError, audit.audit, *args)


if __name__ == "__main__":
    for fault, certainty in ((0,70), (79,70), (80,70), (0,69)):
        print(fault, certainty, compare(fault, certainty))
