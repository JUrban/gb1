"""Small evaluator fixtures. No manuscript reference or reader files needed."""
import importlib.util
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "error_kinds", Path(__file__).resolve().parents[1] / "scripts/ms1927/error_kinds.py"
)
ek = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ek)


def evaluate(reference, rows):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)

        def put(path, data):
            p = root / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(data))

        put("annotations/ms1927/mapping.json", {"pages": {"demo": 1}})
        put("reference.json", [{"page": 1, "text": reference}])
        put("arm/pages.json", [{"name": "demo"}])
        put("arm/sub/demo.json", {"lines": [dict(line=i, lm_text=t) for i, t in enumerate(rows)]})
        out = io.StringIO()
        with patch.object(ek, "ROOT", d), patch.object(ek, "P", d), patch.object(
            ek.sys, "argv", ["error_kinds.py", "arm", "sub", "--missing"]
        ), redirect_stdout(out):
            ek.main()
        return out.getvalue()


def test_no_overlap_uses_empty_window():
    out = evaluate("alpha " * 30, ["beta gamma"])
    assert "'outside the window': 2" in out
    assert "after the start: 30 words missing" in out


def test_matched_row_before_gap():
    out = evaluate("alpha " * 15 + "eins zwei drei " + "beta " * 15, ["prefix", "alpha " * 15, "beta " * 15, "suffix"])
    assert "'outside the window': 2" in out
    assert "after demo row 1: 3 words missing: eins zwei drei" in out


def test_leading_gap_then_substitution():
    out = evaluate("eins zwei drei vier " + "beta " * 26, ["other", "beta " * 26])
    assert "after the start: 3 words missing" in out
