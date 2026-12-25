"""Public reproduction and synthetic reading fixtures. Use a clean checkout at 8281809."""

import json
import sys
import tempfile
from itertools import product
from pathlib import Path

from audit_readings import align, audit
from source27 import run


def brute(ref, hyp):
    if not ref or not hyp:
        return len(ref) + len(hyp), 0
    a, b = brute(ref[1:], hyp[1:])
    c, d = brute(ref[1:], hyp)
    e, f = brute(ref, hyp[1:])
    return min((a + (ref[0] != hyp[0]), b - (ref[0] == hyp[0])), (c + 1, d), (e + 1, f))


def test(repo):
    seq = [x for n in range(4) for x in product("ab", repeat=n)]
    for x, y in product(seq, repeat=2):
        cost, hits = align(x, y)
        assert (cost, -len(hits)) == brute(x, y)
    print(
        "225 small alignments match exhaustive minimum edit and maximum match counts."
    )
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        res = run(repo, folder)
        assert res["lm_whitespace_tokens"] == 4644
        assert (res["blocks"], res["blocks_with_letters"], res["gap_markers"]) == (
            32,
            31,
            15,
        )
        assert res["source_groups"]["all"]["five"]["newly_covered"] == 192
        assert res["source_groups"]["prose_pilot"]["markers"] == [1, 2, 3, 4, 20]
        print("Source inventory and two-fold frequency bins match.")
        from alignfmt import line_text, load
        from htr.charset import normalize
        from texparse import parse

        cfg = json.loads((repo / "config/folds.json").read_text())
        blocks = {
            p: b for b in parse(str(repo / "PB-MathLog27-30.tex")) for p in b["pages"]
        }
        for name in ("before", "after"):
            dst = folder / name
            dst.mkdir()
            for f in cfg["folds"]:
                for p in f["pages"]:
                    lines = []
                    for i, row in load(p).items():
                        if not isinstance(row["spec"], list):
                            continue
                        t = normalize(line_text(blocks[p], row["spec"]))
                        h = "" if name == "before" else t
                        lines.append(
                            {
                                "line": i,
                                "approx": row["approx"],
                                "text": t,
                                "lm_text": h,
                                "greedy": t,
                                "nbest": [{"text": h}],
                            }
                        )
                    page = f"p{p:03d}"
                    data = {
                        "page": page,
                        "lines": lines,
                        "blind": True,
                        "heldout": f["pages"] + cfg["test_pages_excluded"],
                    }
                    (dst / f"{page}.json").write_text(json.dumps(data))
        for n, tok, letters, covered, pil in [
            (2, 2154, 1880, 95, 46),
            (5, 5425, 4674, 192, 86),
        ]:
            data = audit(repo, folder / "before", list(range(n)), folder / "after")
            assert (
                data["totals"]["reference_tokens"]
                == data["totals"]["word_errors"]
                == tok
            )
            assert data["totals"]["second_errors"] == 0
            c = data["groups"]["all"]
            assert (
                c["miss_all_20"]
                == c["miss_all_20_greedy_hit"]
                == c["second_fixes"]
                == c["second_new_top20_hits"]
                == letters
            )
            assert c["second_spoils"] == 0
            assert data["groups"]["zero_with_1927"]["reference_letters_only"] == covered
            assert data["groups"]["zero_with_pilot"]["reference_letters_only"] == pil
            print(
                f"{n} folds, synthetic blank and perfect readings: {tok} official tokens, {letters} letter tokens, {covered} unseen with 1927 support."
            )
        page = next((folder / "before").glob("*.json"))
        obj = json.loads(page.read_text())
        obj["blind"] = False
        page.write_text(json.dumps(obj))
        try:
            audit(repo, folder / "before", list(range(5)))
        except ValueError as ex:
            assert "unverified" in str(ex)
        else:
            raise AssertionError("accepted non-blind page")
        print("Non-blind fixture rejected.")


if __name__ == "__main__":
    test(Path(sys.argv[1]))
