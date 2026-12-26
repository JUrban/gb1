"""Artificial formula rows through third-score and publish. No edition data."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from extra_agreement import alignfmt, collate, gaps2930 as G
from edition import build, machine
from lmtext import toks_to_text

WORD = "$a+b=c$"


def filled(raw, edit=WORD):
    original = [dict(row=7, k=k, text=w, struck=False) for k,w in enumerate(raw.split(),1)]
    edits = [dict(row=7, where=str(t["k"]), op="formula", text=edit, cert=95)
             for t in original if "¤" in t["text"]]
    result, skipped = collate.apply(original, edits)
    assert not skipped
    return result, edits


def score(raw, original=None, legacy=False):
    """Feed the edited third row to both branches of the production scorer."""
    with TemporaryDirectory() as d:
        folder = Path(d)
        def put(name, obj):
            (folder/name).write_text(json.dumps(obj), encoding="utf-8")
        (folder/"annotations").mkdir()
        (folder/"PB-MathLog27-30.tex").write_text("", encoding="utf-8")
        put("annotations/pages_manifest.json", [dict(page=14)])
        put("controls.json", [])
        put("summary.json", [dict(page=14, name="p014", starting_text="readings_a1c")])
        put("p014.json", dict(collated=True, tokens=original))
        put("third.json", [dict(page=14, name="p014", row=7, given=raw,
                                kind="doubtful" if original else "transcribed")])
        toks, edits = filled(raw)
        args = SimpleNamespace(out=d, applied=d, dirs="synthetic", by="synthetic",
                               third=str(folder/"third_readings.json"), english=None,
                               dest=str(folder/"render"))
        with patch.object(G,"HERE",d), patch.object(build,"page_data",return_value={}), \
             patch.object(build,"image_formulas",return_value={}), patch.object(build,"line_kinds",return_value={7:"F"}), \
             patch.object(alignfmt,"load",return_value={7:dict(spec=[0])}), \
             patch.object(alignfmt,"block_of",return_value=dict(tokens=[dict(k="m",t=WORD[1:-1])])), \
             patch.object(G,"third_lists",return_value=({"p014":toks},{"p014":edits})), \
             patch.object(machine,"truecase",return_value={}), redirect_stdout(StringIO()):
            G.cmd_third_score(args)
            if original is None:
                return json.loads((folder/"differing.json").read_bytes())
            if legacy:
                data = json.loads(Path(args.third).read_bytes())
                for e in data["pages"]["p014"]["07"]:
                    e.pop("token_index", None)
                put("third_readings.json", data)
            G.cmd_publish(args)
            return json.loads((folder/"render/p014.json").read_bytes())["rows"]["07"]


class Third(unittest.TestCase):
    def test_only_doubtful_occurrence_gets_the_vote(self):
        for first in (False, True):
            raw = "¤ und ¤"
            original, _ = filled(raw)
            original[0 if first else 2]["cert"] = 65
            for legacy in (False, True):
                with self.subTest(first=first, legacy=legacy):
                    row = score(raw, original, legacy)
                    self.assertEqual(row["doubtful_formulas"], 0)
                    self.assertNotIn("?", row["text"])

    def test_formula_with_attached_punctuation(self):
        for left,right in (("(",")"),("„","“"),("", "."),("","")):
            raw = toks_to_text([dict(k="p",t=left),dict(k="m",t=WORD[1:-1]),dict(k="p",t=right)])
            with self.subTest(raw=raw):
                self.assertEqual(score(raw), [])

    def test_only_first_piece_gets_the_address_after_round_trip(self):
        toks,_ = filled("„¤“", edit=WORD+" "+WORD)
        for t in (toks,json.loads(json.dumps(toks))):
            self.assertEqual([f[3] for f in G.row_formulas(t)], [1,None])

    def test_insert_after_a_word_does_not_inherit_its_address(self):
        toks = [dict(row=7,k=1,text="und",struck=False),
                dict(row=7,k=None,anchor=(7,1),new=True,text=WORD,struck=False,cert=95)]
        self.assertIsNone(G.row_formulas(toks)[0][3])

    def test_refuse_stale_or_partial_votes_before_clearing_any_mark(self):
        toks,_ = filled("¤ und ¤")
        for i in (0,2):
            toks[i]["cert"] = 65
        vote = dict(text=WORD, cert=65, same_as="collator", second=None, token_index=0)
        for votes in ([vote], [vote,vote], [vote,dict(vote,token_index=2,cert=55)]):
            with self.assertRaisesRegex(ValueError, "third readings"):
                G.apply_third(toks, votes, "p014", 7)
            self.assertTrue(all("third_reading" not in t for t in toks))

    def test_votes_go_in_row_order_even_for_two_equal_doubtful_formulas(self):
        toks,_ = filled("¤ und ¤")
        for i in (0,2):
            toks[i]["cert"] = 65
        vote = dict(text=WORD,cert=65,same_as="collator",second=None)
        G.apply_third(toks, [dict(vote,same_as="neither"),vote], "p014", 7)
        self.assertTrue(G.formula_doubt(toks[0]))
        self.assertFalse(G.formula_doubt(toks[2]))


if __name__ == "__main__":
    unittest.main()
