"""Regression tests for the audit, redacted packet formats and exact score changes."""

import itertools
import json
import sys
import tempfile
from pathlib import Path

import desk
import frege
from analyze import canonical, pairs, stats
from audit import distance, load
from composition import frequencies, repeat
from hertz_check import verify


def test(repo):
    seq = [a for n in range(5) for a in itertools.product("ab", repeat=n)]
    for a, b in itertools.product(seq, repeat=2):
        steps = pairs(a, b)
        assert [i for i, j in steps if i is not None] == list(range(len(a)))
        assert [j for i, j in steps if j is not None] == list(range(len(b)))
        assert sum(
            i is None or j is None or a[i] != b[j] for i, j in steps
        ) == distance(a, b)
    print("961 alignments match minimum edits.")
    proof = frege.build()
    frege.validate(proof)
    assert len(proof) == 19
    try:
        frege.validate(proof[:-1] + [("X", "MP", (16, 18))])
    except AssertionError:
        pass
    else:
        raise AssertionError("invalid proof accepted")
    print("19-line derivation accepted and altered conclusion rejected.")
    rows, cfg = load(repo)
    z = stats(rows, cfg)
    assert z == json.loads(Path(__file__).with_name("metrics.json").read_text())
    assert len(rows) == 540 and all(canonical(r["ref"]) == r["ref"] for r in rows)
    f = frequencies(repo, rows, cfg)
    assert f["all"]["never"] == {
        "first": 204,
        "strict": 348,
        "best": 352,
        "absent": 116,
        "n": 475,
    }
    assert sum(t["before"] - t["after"] for t in repeat(rows).values()) == 12
    assert sum(verify(n) for n in range(2, 13)) == 16376
    print("Metrics, unseen counts, ditto example and finite logic checks reproduced.")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        out = root / "study"
        desk.make(repo, out, 10, 1730, False)
        key = desk.load(out / "PRIVATE.json")
        assert len(key) == 60 and len({tuple(r["key"]) for r in key.values()}) == 60
        answers = desk.load(out / "template.json")
        for tag, r in key.items():
            context = desk.load(out / "context" / f"{tag}.json")
            assert context and all(0 < abs(int(q)) <= 3 for q in context)
            previous = desk.load(out / "previous" / f"{tag}.json")
            assert set(previous) == {"first", "strict", "best"}
            assert previous["best"] == r["best"]
            answers[tag]["reading"] = r["best"]
        score = desk.score(key, answers)
        assert (
            score["tables"]["all"]["delta"] == 0
            and score["tables"]["agreement"]["rows"] == 30
        )
        for tag in answers:
            answers[tag].update(
                reading=key[tag]["ref"], support="context", observation="fixture"
            )
        assert desk.score(key, answers)["tables"]["all"]["reader"] == 0
        answers.popitem()
        try:
            desk.score(key, answers)
        except ValueError:
            pass
        else:
            raise AssertionError("missing case accepted")
        desk.save(root / "config/folds.json", cfg)
        for p, lines in desk.FOCUS.items():
            for i in lines:
                path = root / f"data/lines/p{p:03d}/l{i:02d}.png"
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(f"{p}.{i:02d}".encode())
            path = root / f"data/pages/p{p:03d}.png"
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(str(p).encode())
        desk.focus(root, root / "focus", 1730)
        mapping = desk.load(root / "focus/PRIVATE.json")
        for id, loc in mapping.items():
            assert (root / "focus/rows" / f"{id}.png").read_text() == loc
        print(
            "Packet separation, all-case scoring and shuffled focus image paths verified with fixtures."
        )


if __name__ == "__main__":
    test(Path(sys.argv[1]))
