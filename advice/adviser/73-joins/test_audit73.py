"""Synthetic calibration and ruling checks. No manuscript data or answers."""
from argparse import Namespace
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
                        rulings=d/"out", by="synthetic", min=70)
        with contextlib.redirect_stdout(io.StringIO()):
            joins.cmd_score(cli)
        proposed = (d/"out").read_text().splitlines()
        result = audit.audit(*args)
        return dict(exported=len(proposed), **result)


class Cases(unittest.TestCase):
    def test_registered_boundary(self):
        for fault, confidence, expected in ((0,70,1), (79,70,1), (80,70,0), (0,69,0)):
            self.assertEqual(compare(fault, confidence)["proposed_lines"], expected)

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
