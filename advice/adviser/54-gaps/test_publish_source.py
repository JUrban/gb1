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
        put("p014.json", dict(collated=True, tokens=[dict(text=tok, k=1, row=7, struck=False)]))
        def load(page, sub):
            words = {"readings":[dict(tok=older, cls="H")],
                     "readings_a1c":[dict(tok=newer, cls="L")]}
            return {7:words[sub]}, "synthetic"
        args = SimpleNamespace(out=d, applied=d, dest=str(folder/"render"))
        with patch.object(gaps2930,"HERE",d), patch.object(build,"page_data",return_value={}), \
             patch.object(build,"image_formulas",return_value={}), patch.object(build,"line_kinds",return_value={7:"U"}), \
             patch.object(machine,"load_page",side_effect=load) as called, patch.object(machine,"truecase",return_value={}), \
             patch.object(machine,"words_of",side_effect=lambda row,*a,**kw:row), redirect_stdout(StringIO()):
            gaps2930.cmd_publish(args)
        obj = json.loads((folder/"render/p014.json").read_bytes())
        return called.call_args.args[1], obj["rows"]["07"]["text"]


class Publication(unittest.TestCase):
    def test_same_spelling_different_confidence(self):
        self.assertEqual(publication("readings_a1c"), ("readings_a1c","[ist?]"))

    def test_different_spelling_keeps_doubt(self):
        self.assertEqual(publication("readings_a1c",older="und"), ("readings_a1c","[ist?]"))

    def test_original_and_legacy(self):
        for source in (None, "readings"):
            self.assertEqual(publication(source), ("readings","ist"))


if __name__ == "__main__":
    unittest.main()
