"""Boundary conditions and an independent exhaustive scorer on small examples."""

import json
import math
import random

import pytest

import controls121 as c
import passages121 as s


def test_prose():
    assert s.words(
        "1:Größen 2:~~Zahlen~~ $R(x)$ und {Ed.: read $R$} vier<sup>?</sup>"
    ) == ("grössen", "und", "vier")
    assert not s.words("⟨…⟩ formula, not transcribed")
    assert not s.words(r"\cancel{geheim}")
    with pytest.raises(ValueError):
        s.words("~~unclosed")


def fixture(secret="missing"):
    rows = {(p, i): () for p in [1, 5, 6, 16] for i in range(10)}
    rows[1, 4] = ("start",)
    rows[1, 5] = (secret,)
    rows[5, 3] = ("start", "missing")
    rows[6, 1] = ("start",)
    rows[6, 8] = ("missing",)
    rows[16, 9] = ("start", "missing")
    return s.Pages(rows)


def test_hidden_row_cannot_change_search():
    a, b = fixture(), fixture("start")
    for width in (1, 5):
        idx = s.Index(a, width)
        alt = s.Index(b, width)
        assert idx.idf(1) == alt.idf(1)
        assert "missing" not in a.context((1, 5), s.OFFSETS["wide"])
        for span in s.OFFSETS.values():
            assert idx.search((1, 5), span) == alt.search((1, 5), span)
    with pytest.raises(ValueError):
        a.context((1, 5), [0])


def test_page_is_not_span():
    book = fixture()
    target = next(t for t in book.targets() if t.key == (1, 5))
    assert target.pages == {6, 16}
    results = s.Index(book, 1).search((1, 5), (-1,))
    assert results == [(6, 0), (16, 5)]
    assert s.rank(book, target, results) == (2, 1)
    assert s.rank(book, target, results[:1]) == (9, 1)
    assert s.rank(book, target, []) == (9, 9)
    assert book.shift((16, 5)) == (16, 2)
    assert c.joint_windows(book, 1, ["START", "missing"]) == [(16, 5)]
    with pytest.raises(ValueError):
        c.joint_windows(book, 1, ["word", "WORD"])


def test_word_criteria():
    rows = fixture().rows.copy()
    rows[1, 4] = ("grenze", "repeat")
    rows[1, 5] = ("grenzen", "grenzen", "repeat", "short")
    rows[1, 6] = ("repeat",)
    book = s.Pages(rows)
    only = [t for t in book.targets() if t.key == (1, 5)]
    assert len(only) == 1 and only[0].word == "grenzen" and not only[0].unseen_stem
    assert not only[0].pages


@pytest.mark.parametrize("width", [1, 5])
def test_exhaustive(width):
    # A direct scan of all eligible rows, including page edges and gaps.
    rng = random.Random(1121)
    terms = ("lemma", "proof", "axiom", "first", "last", "total")
    rows = {
        (p, i): tuple(rng.sample(terms, rng.randrange(4)))
        for p in range(1, 21)
        for i in range(12)
        if i != 7
    }
    book = s.Pages(rows)
    idx = s.Index(book, width)
    for query in [(7, 0), (15, 5), (1, 8), (20, 11)]:
        page, r = query
        keys = [k for k in rows if abs(k[0] - page) > 4]
        for offsets in s.OFFSETS.values():
            words = {w for j in offsets for w in book.stems.get((page, r + j), ())}
            weights = {
                w: math.log(
                    (1 + len(keys)) / (1 + sum(w in book.stems[k] for k in keys))
                )
                for w in words
            }
            scores = []
            for p, i in keys:
                start = min(7, max(i - 2, 0))
                indices = range(start, start + 5) if width == 5 else (i,)
                seen = {w for j in indices for w in book.stems.get((p, j), ())}
                score = math.fsum(weights[w] for w in seen & words)
                if score > 0:
                    scores.append((-score, p, i, start))
            chosen = {}
            for _, p, _, start in sorted(scores):
                chosen.setdefault(p, start)
            assert idx.search(query, offsets) == list(chosen.items())[:8]


def test_matched_length_and_splits():
    loc = {"a": c.location(("a", "b", "c", "a")), "b": c.location(("c", "b"))}
    lengths = {"a": 4, "b": 2}
    assert c.compare(loc, lengths, "c", "a", "b", None) == (0, 1, 2)
    assert c.compare(loc, lengths, "b", "a", "b", 1) == (0, 0, 1)
    assert c.boundary("kalkül", ("logikkalkül",)) == "inside"
    assert c.boundary("logikkalkül", ("text", "logik", "kalkül")) == "joined"
    assert c.boundary("erfüllbar", ("erfüllt",)) == "other"


def test_saved_counts():
    base = json.loads((s.HERE / "results.json").read_text())
    control = json.loads((s.HERE / "controls.json").read_text())
    for label, results in base.items():
        for name, info in results["eligible"].items():
            assert info["total"] == sum(
                info.get(tag, 0) for tag in ("nowhere", "common", "rare")
            )
            assert info["rare"] == results["panels"][name]["n"]
        main = results["panels"]["all"]
        for k, stats in main["paired8"].items():
            a, b = k.split("-")
            counts = main["visible_at_1_3_8_page_at_8"]
            assert counts[a][2] == stats["both"] + stats["left_only"]
            assert counts[b][2] == stats["both"] + stats["right_only"]
            assert sum(stats["pages_win_tie_loss"]) == main["pages"]
        for k, v in control[label]["length_all"].items():
            names, cap = k.split("@")
            for method, field in zip(
                names.split("-"), ("left_only", "right_only"), strict=True
            ):
                assert (
                    v[field] + v["both"]
                    <= main["visible_at_1_3_8_page_at_8"][method][2]
                )
            if cap == "160":
                assert v["words"] <= 160 * main["n"]
    for m in control["29"]["final"]["hits"].values():
        assert m["machine"] - m["original"] == m["gained"] - m["lost"]


def test_archive_and_sources():
    for label in ("27", "29"):
        rows, stops, archive = s.inputs(label)
        assert not ({p for p, _ in rows} & ({18, 50} if label == "27" else s.EXCLUDE))
        book = s.Pages(rows)
        eligible = [t for t in book.targets() if 1 <= len(t.pages) <= 5]
        assert [len(rows), len(eligible)] == (
            [1816, 1452] if label == "27" else [2497, 1250]
        )
        if label == "29":
            assert len(stops) == 556 and len(archive) == 540
            assert c.joint_windows(book, 87, ("erfüllt", "erfüllbar")) == [
                (100, 7),
                (100, 8),
            ]
            assert (
                sum("final_miss" in s.tags(t, stops, archive) for t in eligible) == 53
            )
