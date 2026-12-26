"""Third-doubts must attach each image finding to one formula address."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from extra_agreement import alignfmt, gaps2930 as G
from test_third import filled, WORD


def run(judgments, two=True, three=False):
    with TemporaryDirectory() as d:
        path = Path(d)
        def put(name,obj):
            (path/name).write_text(json.dumps(obj),encoding="utf-8")
        (path/"PB-MathLog27-30.tex").write_text("",encoding="utf-8")
        raw = "¤ und ¤" if two else "¤"
        tokens,edits = filled(raw)
        marks = [1,3] if two else [1]
        key = "a+b=d"
        row = dict(name="p014",page=14,row=7,kind="transcribed",given=raw)
        put("third.json",[row])
        formulas = [dict(mark=k, transcription=key, third="$a+b=e$" if three else WORD) for k in marks]
        put("differing.json",[dict(row,formulas=formulas)])
        put("judged.json",judgments)
        args = SimpleNamespace(out=d,src=d,dirs="synthetic",judged=str(path/"judged.json"),dest=None)
        with patch.object(G,"HERE",d),patch.object(alignfmt,"load",return_value={7:dict(spec=list(range(len(marks))))}), \
             patch.object(alignfmt,"block_of",return_value=dict(tokens=[dict(k="m",t=key) for _ in marks])), \
             patch.object(G,"third_lists",return_value=({"p014":tokens},{"p014":edits})),redirect_stdout(StringIO()):
            G.cmd_third_doubts(args)
        return json.loads((path/("three_readings.json" if three else "doubts.json")).read_bytes())


def note(kind,**extra):
    return dict(page=14,row=7,kind=kind,seen=kind,looked_at=True,**extra)


class Judged(unittest.TestCase):
    def test_equal_spellings_different_marks(self):
        rows = run([note("open",mark=3),note("verified",mark=1)])
        self.assertEqual([r["kind"] for r in rows],["verified","open"])
        self.assertEqual([r["mark"] for r in rows],[1,3])

    def test_missing_second_judgment_stays_open(self):
        rows = run([note("verified",mark=1)])
        self.assertEqual([r["looked_at"] for r in rows],[True,False])
        self.assertEqual(rows[1]["kind"],"not sorted")

    def test_ambiguous_or_duplicate_judgment(self):
        for notes in ([note("open")],[note("open",mark=1),note("verified",mark=1)]):
            with self.assertRaises(ValueError):
                run(notes)

    def test_legacy_unique_row_unchanged(self):
        rows = run([note("open")],two=False)
        self.assertEqual(rows,[dict(note("open"),transcription="a+b=d",first=WORD,second=WORD)])

    def test_multiple_three_way_entries_keep_their_marks(self):
        self.assertEqual([r.get("mark") for r in run([],three=True)],[1,3])

    def test_require_unique_targets(self):
        x = dict(page=14,row=7,mark=1)
        with self.assertRaises(ValueError):
            G.judge_places([x],[x],[])
        for mark in (True,0,9):
            with self.assertRaises(ValueError):
                G.judge_places([dict(x)],[],[note("open",mark=mark)])
