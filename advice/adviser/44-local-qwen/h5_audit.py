"""Synthetic checks of H5 coverage, atomicity and denominators. No manuscript data."""
from pathlib import Path
import json
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
import collate as C


def token(k, text):
    return dict(row=1, k=k, text=text, struck=False)


def move(lo, hi):
    return dict(row=1, op="move", where=f"{lo}-{hi}", text="after r99:1", cert=95)


def check():
    # The target row never exists. A skipped move must preserve the input sequence.
    total = changed = skipped = 0
    for n in range(1, 10):
        source = [token(i, str(i)) for i in range(1, n + 1)]
        for lo in range(1, n + 1):
            for hi in range(lo, n + 1):
                e = move(lo, hi)
                result, rejected = C.apply(source, [e])
                total += 1
                skipped += int(rejected == [e])
                changed += int(result != source)
    with tempfile.TemporaryDirectory() as root, patch.object(C, "a", C.Ctx()):
        C.a.names = ["one"]
        C.a.mapping = {"one": 1}
        d = Path(root) / "page001"
        d.mkdir()
        (d / "edits.tsv").write_text("row\top\twhere\ttext\tcert\tseen\n")
        has_empty = "one" in C.all_edits([root])
    # Even on a fully read block, a formula outside the aligned interval may drop out.
    with patch.object(C, "a", C.Ctx()), patch.object(C, "block_pages", return_value=["one"]):
        C.a.fkey = {"1": [("m", "u"), ("w", "eins"), ("m", "v"), ("w", "zwei"), ("m", "w")]}
        rows = [token(1, "eins"), token(2, "$v$"), token(3, "zwei")]
        counts, _ = C.formulas(1, {"one": rows}, {"one"})
    return dict(no_destination_ranges=total, rejected=skipped, changed_despite_rejection=changed,
                header_only_page_counted=has_empty, full_block_reference_formulas=3,
                aligned_denominator=counts["n"], exact=counts["exact"], unread=counts["unread"])


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
