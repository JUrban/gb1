"""Address, ordering, strict replay and published aggregate checks."""

import json
from pathlib import Path

import pytest

import join112 as j
import mark112 as m
import split112 as z


def test_addresses_include_source_leaf_and_ordinal():
    a = dict(pname="p", pg="q", row=2, ord=1)
    assert len(j.index([a, dict(a, pg="p"), dict(a, ord=2)])) == 3
    with pytest.raises(ValueError):
        j.index([a, a])
    assert j.side("A", "B") == j.side("B", "A") == "second"
    assert j.side("-", "B") == "tie"


def test_direction_of_containment():
    assert j.contains("XYZ", "XY")
    assert not j.contains("XY", "XYZ")
    assert not j.contains("XYZ", "XZ")
    assert not j.contains("XYZ", "")


def test_split_excludes_remarks_and_noncontiguous_sequences():
    pieces = z.pieces(
        "r02\tformula\t2\t$A$\t90\t$B$\nr02\tinsert\tafter 2\t$X$ $B$\t90\t$D$\nr03\tformula\t1\t$Y$\t90\t-"
    )
    assert z.chain(pieces[2]) == tuple("AXB")
    assert not z.matches(pieces[2], ("A",), tuple("AB"))
    assert not z.matches(pieces[2], ("B",), tuple("BY"))
    assert z.matches(pieces[2], ("X",), tuple("XB")) == [pieces[2][1:]]
    assert not z.matches(pieces[2], ("A",), tuple("XB"))


def test_repeated_and_missing_candidates():
    row = z.pieces("r01\tformula\t2\t$A$ $A$ $A$\t90\t-")[1]
    long = z.pieces("r01\tformula\t2\t$AA$\t90\t-")[1]
    stats = z.compare(row, long, ("A",), tuple("AA"))
    assert stats["multiple"] and stats["repeated_candidate"] and not stats.get("unique")
    assert z.compare(row, long, ("B",), tuple("AA"))["missing_short"]


def test_single_mark():
    assert m.mark("1:aa 2:¤ 3:b") == 2
    for bad in ["1:aa 2:¤,", "2:¤ 3:¤", "2:¤ 2:x", "3:a¤", "¤"]:
        assert m.mark(bad) is None


def edit(text, **changes):
    return dict(row=2, op="formula", where="3", text=text, cert=80) | changes


def test_guard_wrong_anchor_prose_and_weak_edits():
    one = edit("$X$")
    tail = edit("$Y$", op="insert", where="after 3")
    assert m.render(3, 2, [one, tail])
    for bad in [
        {"where": "after 2"},
        {"row": 3},
        {"op": "move"},
        {"cert": 59},
        {"text": "und $Y$"},
    ]:
        assert m.render(3, 2, [one, tail | bad]) is None
    assert m.render(3, 2, [tail, one]) is None


def test_comparator_sees_difference_despite_identical_signs():
    x = m.render(3, 2, [edit(r"$A \to B \quad C$")])
    y = m.render(3, 2, [edit(r"$A \to B$"), edit("$C$", op="insert", where="after 3")])
    assert m.signs(x) == m.signs(y) != m.signs(y[::-1])
    assert m.signs(x) != m.signs(m.render(3, 2, [edit(r"$A \to B$ $\mathfrak{C}$")]))
    _, extra = m.fc.compare(x, y, "pg")
    assert not x[0]["second"]["same"] and len(extra) == 1
    assert extra[0]["text"] == "$C$"


def test_published_counts():
    data = (
        json.dumps(j.s.p.audit(), sort_keys=True, separators=(",", ":")) + "\n"
    ).encode()
    rows = j.joined(data)
    for name, func in [
        ("join112", j.summary),
        ("split112", z.audit),
        ("mark112", m.audit),
    ]:
        assert func(rows) == json.loads(
            Path(__file__).with_name(name + ".json").read_bytes()
        )


def test_length_is_independent_of_display_side_and_distant_page_count():
    pick = dict(delta=1, arg="first", search="second", distant=["second", "first"])
    other = dict(delta=-1, arg="second", search="tie", distant=["second"])
    assert j.length_votes([pick, other]) == dict(
        arg=[2, 0, 0], search=[0, 1, 1], distant=[1.5, 0.5, 0]
    )
