"""Checks on paired alignments, held-out queries, alternatives and scoring."""

import json
from dataclasses import replace

import pytest

import endings125 as e

s = e.s
r = s.r


def same(*words):
    return r.Reading(words, words, words)


def test_each_stage_must_land():
    a = same("zahlen", "wahr", "vier", "¤", "1term")
    rows = {
        (1, 1): a,
        (1, 2): replace(a, text=("zählen",) + a.text[1:]),
        (2, 1): replace(a, first=("andere",) + a.first[1:]),
        (2, 2): r.Reading(("zahlen", "zahlen"), ("zahlen",), ("zahlen",)),
    }
    assert list(r.agreements(rows)) == [(1, 1, 0)]


def test_context():
    rows = {
        (2, 2): same("sieben"),
        (2, 3): same("achsen"),
        (2, 8): same("wort", "beweise"),
        (2, 13): same("glied"),
        (2, 14): same("zwanzig"),
        (3, 9): same("anders"),
    }
    masked, terms = r.query(rows, (2, 8, 1))
    assert masked == ("wort", "[?]")
    assert terms == r.c.s.stemset(("achsen", "wort", "glied"))


def test_extension_stops():
    template = ("auch", "die", "[?]", "für", "zwei")
    example = ("auch", "die", "formel", "für", "zwei")
    pair = ("formel", "formeln")
    assert r.extent(template, 2, example, 2, pair) == 4
    assert r.extent(template, 2, ("auch", "eine") + example[2:], 2, pair) == 2
    assert r.extent(("¤", "[?]"), 1, ("¤", "formel"), 1, pair) == 0
    assert r.extent(("formel", "[?]"), 1, ("formel", "formel"), 1, pair) == 0
    assert r.extent(("[?]", "weiter"), 0, ("formel",), 0, pair) == 0


def small():
    rows = {(1, 3): same("die", "formel", "ist")}
    b = {(p, i): () for p in [1, 5, 6, 7] for i in [1, 8]}
    b[1, 2] = b[5, 2] = ("formel", "formeln", "formelsammlung")
    b[6, 2] = ("formel",)
    b[6, 6] = ("die", "formeln")
    b[7, 1] = ("die", "formelzeichen", "ist")
    b[7, 6] = ("formel",)
    return rows, r.c.s.Pages(b)


def test_joint_and_wide():
    rows, b = small()
    x = r.Evidence(b).propose(rows, (1, 3, 1))
    assert x.anywhere == ("formeln", "formelzeichen")
    assert x.together == ("formeln",)
    assert x.joint.word == "formeln" and x.joint.window == (6, 2)
    assert x.wide.word == "formelzeichen" and x.wide.advantage == 2
    assert x.frequent.pages == 1
    # Inject a perfect match on the target page and at distance four.
    changed = r.c.s.Pages(
        {**b.rows, (1, 3): ("die", "formelzeichen", "ist"), (5, 1): ("formelzeichen",)}
    )
    assert x == r.Evidence(changed).propose(rows, (1, 3, 1))
    assert next(e.choices([x], b, set()))[3:] == ("formeln", ("formeln",))


def test_pins_and_keys():
    rows, b = small()
    xs = r.build(rows, b)
    assert r.signature(xs) != r.signature([replace(xs[0], wide=None)])
    k = xs[0].spot
    assert [
        s.gain(rows, k, "formeln", {(1, 3): ("die", w, "ist")})
        for w in ("formel", "formeln", "zahlen")
    ] == [-1, 1, 0]
    with pytest.raises(ValueError):
        s.check_keys(rows, [], {})


@pytest.fixture(scope="module")
def real():
    return s.data()


def test_all_candidates_by_window_scan(real):
    rows, book, panels, _, _ = real

    def allowed(w, v):
        n = max(3, min(len(w), len(v)) - 3)
        return v != w and len(v) >= 5 and v.isalpha() and w[:n] == v[:n]

    scored = {p for p, _ in rows}
    assert not set(book.keys) & r.c.s.EXCLUDE
    # Enumerate co-occurrences directly from the 121 window text, without
    # using 125's row-to-window, prefix, or occurrence indexes.
    for name, slates in panels.items():
        all_words = {}
        together = {}
        for (p, _), line in book.visible.items():
            if name == "disjoint" and p in scored:
                continue
            for w in set(line):
                if len(w) < 5:
                    continue
                all_words.setdefault(w, set()).add(p)
                for v in set(line):
                    if allowed(w, v):
                        together.setdefault(w, {}).setdefault(v, set()).add(p)
        cache = {}
        for x in slates:
            key = x.spot[0], x.current
            if key not in cache:
                p, w = key
                cache[key] = tuple(
                    sorted(
                        u
                        for u, pp in all_words.items()
                        if allowed(w, u) and any(abs(p - q) > 4 for q in pp)
                    )
                )
            assert x.anywhere == cache[key]
            assert set(x.together) == {
                v
                for v, pp in together.get(x.current, {}).items()
                if any(abs(x.spot[0] - q) > 4 for q in pp)
            }
            for mode in s.MODES:
                v = getattr(x, mode)
                if v is None:
                    continue
                assert book.rows[v.at[:2]][v.at[2]] == v.word
                assert v.word in book.visible[v.window]
                assert abs(v.at[0] - x.spot[0]) > 4
                if name == "disjoint":
                    assert v.at[0] not in scored
                if mode != "wide":
                    assert x.current in book.visible[v.window]


def test_count_replay(real):
    letters, _, panels, refs, inherited = real
    stored = json.loads((r.HERE / "results.json").read_text())
    for label, slates in panels.items():
        report = s.assess(slates, letters, refs, inherited)
        assert report == stored[label]
        for mode in s.MODES:
            out = report[mode]
            assert out["missing"] + out["all"]["n"] == len(slates)
            assert (
                out["ties_at_25"]["min_fix"]
                <= out["25"]["fix"]
                <= out["ties_at_25"]["max_fix"]
            )


def test_endings_replay():
    assert e.report() == json.loads((r.HERE / "endings.json").read_text())
