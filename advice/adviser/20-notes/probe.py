"""Small test of the notes builder. No manuscript data or pretrained network needed."""

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / p) for p in ("scripts/ms1927", "scripts", "src")]
import notes_sheet


def probe():
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        reads = folder / "C/readings"
        reads.mkdir(parents=True)
        reference = "hier steht eine katze und dort eine katze auch"
        first = "hier steht eine und dort eine auch"
        for path, data in [
            (folder / "lexicon.json", ["katze"]),
            (folder / "reference.json", [{"page": 1, "text": reference}]),
            (reads / "x.json", {"lines": [{"lm_text": first, "greedy": first}]}),
        ]:
            path.write_text(json.dumps(data), encoding="utf-8")
        result = folder / "output.md"
        args = ["notes_sheet.py", "C", str(result), "--lexicon", d]
        with (
            patch.object(notes_sheet, "P", d),
            patch.object(notes_sheet, "BP", {1: ["x"]}),
            patch.object(sys, "argv", args),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            notes_sheet.main()
        return result.read_text(encoding="utf-8")


if __name__ == "__main__":
    print("Both instances of katze are missing. Section 3 of the generated notes:")
    print(probe().split("## 3.")[-1])
