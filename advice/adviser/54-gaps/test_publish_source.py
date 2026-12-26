"""One artificial untranscribed row. Exercise publication without any edition data."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from extra_agreement import gaps2930
from edition import build, machine


def publication(source, newer="ist", older="ist"):
    with TemporaryDirectory() as d:
        folder = Path(d)
        (folder/"annotations").mkdir()
        def put(name, obj):
            (folder/name).write_text(json.dumps(obj), encoding="utf-8")
        put("annotations/pages_manifest.json", [dict(page=14)])
        put("controls.json", [])
        summary = dict(page=14, name="p014")
        if source is not None:
            summary["starting_text"] = source
        put("summary.json", [summary])
        tok = newer if source == "readings_a1c" else older
        # Include a formula. An unchanged word-only row would remain in the
        # original edition and the publisher would produce no replacement.
        tokens = [dict(text=tok, k=1, row=7, struck=False),
                  dict(text="$x$", k=2, row=7, struck=False, cert=90)]
        put("p014.json", dict(collated=True, tokens=tokens))
        def load(page, sub):
            words = {"readings":[dict(tok=older, cls="H")],
                     "readings_a1c":[dict(tok=newer, cls="L")]}
            return {7:dict(words=words[sub]+[dict(tok="¤",cls="H")])}, "synthetic"
        original, cache = gaps2930.chain_words, {}
        def fresh(page, row):
            return original(page, row, cache)
        args = SimpleNamespace(out=d, applied=d, dest=str(folder/"render"), third=None, english=None)
        with patch.object(gaps2930,"HERE",d), patch.object(build,"page_data",return_value={}), \
             patch.object(build,"image_formulas",return_value={}), patch.object(build,"line_kinds",return_value={7:"U"}), \
             patch.object(machine,"load_page",side_effect=load) as called, patch.object(machine,"truecase",return_value={}), \
             patch.object(machine,"proposal",return_value={}), patch.object(machine,"calibration",return_value={}), \
             patch.object(gaps2930,"chain_words",side_effect=fresh), \
             patch.object(machine,"words_of",side_effect=lambda row,*a,**kw:row["words"]), redirect_stdout(StringIO()):
            gaps2930.cmd_publish(args)
        obj = json.loads((folder/"render/p014.json").read_bytes())
        called.assert_called_once_with(14, "readings_a1c")
        return obj["starting_text"], obj["words_from"], obj["rows"]["07"]["text"]


class Publication(unittest.TestCase):
    def test_same_spelling_different_confidence(self):
        self.assertEqual(publication("readings_a1c"), ("readings_a1c","readings_a1c","[ist?] $x$"))

    def test_different_spelling_keeps_doubt(self):
        self.assertEqual(publication("readings_a1c",older="und"), ("readings_a1c","readings_a1c","[ist?] $x$"))

    def test_original_and_legacy(self):
        for source in (None, "readings"):
            for old in ("ist", "und"):
                with self.subTest(source=source, old=old):
                    self.assertEqual(publication(source,older=old), ("readings","readings_a1c","[ist?] $x$"))


if __name__ == "__main__":
    unittest.main()
