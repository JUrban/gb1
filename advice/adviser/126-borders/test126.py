"""Invariants for the photo inventory, packet joins and overlap review."""

import json
import re

import pytest

import score126 as s

b = s.b


def test_inventory():
    frames = json.loads((b.HERE / "bands.json").read_text())
    expected = {n: (p, leaf, line) for n, p, leaf, line in b.locations()}
    assert len(expected) == len(frames) == 15
    assert expected[2] == (50, "IMG_1117_R", 28)
    anchor = b.bounds()
    for item in frames:
        n = item["n"]
        assert expected[n] == (item["page"], item["leaf"], item["row"])
        assert b.eligible(item["page"], item["leaf"])
        assert anchor[n] == (
            item["row"],
            *item["focus"],
            item["box"][1],
            item["box"][3],
        )
        assert re.fullmatch("[0-9a-f]{64}", item["pixels"])
    assert {r["n"] for r in frames} == set(expected)
    assert not b.eligible(17, expected[2][1])
    assert not b.eligible(50, next(iter(b.pool106.SKIP)) + "_L")
    with pytest.raises(ValueError, match="outside Git"):
        b.build(b.HERE / "forbidden")


def test_whole_neighbor():
    first = r"$A \to B0$"
    second = r"$B0 \to (Ea) Ba$"
    run = s.fnorm(second)
    assert s.cover(run, "right", "", first, f"⟨…⟩ [{second} ?]") == "same row with gap"
    assert s.cover(run, "right", "", first, "⟨…⟩ ⟨…⟩ " + second) is None
    assert s.cover(run, "right", "", first, "also " + second) is None
    # A legitimate repeated middle term alone cannot cover the next step.
    assert s.cover(run, "right", "", first, "$B0$") is None
    assert s.cover(run, "right", "", first, second.replace("Ba", "Bb")) is None
    assert s.cover(s.fnorm("$B0$"), "left", "", first, "") is None


def test_multiple():
    assert (
        s.cover(["a", "b"], "right", "", "", r"$a$ ⟨…⟩ $\underline{\underline{b}}$")
        == "same row with gap"
    )
    assert s.cover(["a", "b"], "left", "", "$a$ $b$", "") == "same row"
    assert s.cover(["a", "b"], "left", "", "$b$ $a$", "") is None
    assert s.cover(["a", "b", "c"], "left", "", "$a$ $b$ $c$", "") is None


def test_label_and_up():
    assert s.cover(["a", ")"], "left", "", "text: a)", "") == "label"
    assert s.cover(["a", ")"], "left", "", "text: b)", "") is None
    assert s.cover(["a", ")"], "left", "", "text: a", "") is None
    assert s.cover(["A"], "left", "text [$A$ ?]", "", "") == "above"
    assert s.cover(["A"], "left", "text [$A$ ?]", "und", "") is None
    assert s.cover(["A"], "right", "text [$A$ ?]", "", "") is None


def test_visible_punctuation():
    # The actual H100 prompt preserved a point from a null delimiter.
    outcome = json.loads((b.H100 / "outcome.json").read_text())["places"]
    (row,) = (x for x in outcome if x["id"] == 20)
    assert row["pg"] == "IMG_1138_S" and row["row"] == 24
    (packet,) = (x for x in s.tsv(b.H100 / "places.tsv") if x["number"] == "20")
    assert row["second"].endswith(r"\right.$")
    assert packet["A"].endswith(".$")
    assert s.fnorm(packet["A"]) == s.fnorm(row["second"])

    # Suggested prepass on this form of TeX, before arbiter.signs.
    def visible(tex):
        return re.sub(r"\\(?:right|left)\s*\.", " ", tex)

    assert visible(row["second"]).rstrip("$ ").endswith("}")
    assert visible(r"\left. x\right).") == r"  x\right)."
    assert visible(r"\right..") == " ."


def test_frozen_outcome():
    result = s.result()
    assert result == json.loads((b.HERE / "results.json").read_text())
    assert len(result["real"]) == 10
    assert sum(c["right"] for c in result["controls"]) == 5
    assert {r["n"] for r in result["real"] if r["h103"]} == {6, 8, 12, 16, 19}
    ext = {r["n"]: r["extensions"][0] for r in result["real"] if r["extensions"]}
    assert {n for n, e in ext.items() if e["adjacent"] == "same formula"} == {13}
    assert {n for n, e in ext.items() if e["whole"]} == {12, 13, 16, 19}
    assert result["double_prints"] == {
        str(n): {"page": 1, "running": 1} for n in (12, 19)
    }
