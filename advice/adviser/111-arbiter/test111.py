"""Synthetic display changes and aggregate checks. No question-level outputs."""

import json
from fractions import Fraction
from pathlib import Path

import pytest

import letter111 as l
import predict111 as p
import score111 as s
import script_score111 as f

HERE = Path(__file__).resolve().parent
TEXT = """# The pages

## Page 4

(the end of page 3, for the context)

    l11: [$R$ ?]
    +l02: ⟦1⟧ $P$ ⟦2⟧
    l03: ~~$Q$~~ $◌$

Candidates on page 4:

    ⟦1⟧  A: $R$   B: $Q$
    ⟦2⟧  A: $Z$   B: $P$
"""


def encode(z):
    return (json.dumps(z, sort_keys=True, separators=(",", ":")) + "\n").encode()


def test_visibility_and_order():
    (page,) = p.parse(TEXT)
    assert page.gaps == {1: 1, 2: 2}
    assert page.context == (("R",), ("P",), ("Q",))
    near = p.Section(6, (("P",),), {}, {})
    far = p.Section(9, (("Q",),), {}, {})
    a, b = list(p.predict(1, [page, near, far]))
    assert a["earlier"] == ("A", "A") and a["later"] == ("B", "B")
    assert a["both"] == ("-", "-") and a["distant"] == [("B", "B")]
    assert b["earlier"] == ("B", "B") and b["later"] == ("-", "-")
    (changed,) = p.parse(TEXT.replace("A: $Z$", "A: $R$"))
    assert a == next(p.predict(1, [changed, near, far]))


def test_display_checks():
    for bad in [
        TEXT.replace("⟦1⟧ $P$", "$P$"),
        TEXT.replace("$R$ ?", "$R ?"),
        TEXT + TEXT,
    ]:
        with pytest.raises(ValueError):
            p.parse(bad)


def test_whole_matches_and_rational_ties():
    assert p.cost("abc", "abcd") == Fraction(1, 4)
    assert p.decide(("ab", "abc"), ["abcd"]) == ("-", "B")
    assert p.decide(("a", "ab"), ["ac", "abcd"]) == ("-", "-")
    assert p.decide(("a", "b"), []) == ("-", "-")
    for xs in (["a"], ["abc"], ["a", "b"], ["bb", "a"]):
        direct = p.decide(("a", "b"), xs)
        swapped = p.decide(("b", "a"), xs)
        assert swapped == tuple({"A": "B", "B": "A", "-": "-"}[k] for k in direct)


def test_negative_context_equal_weights_and_movements():
    x = dict(key="A", distant=[["A"]], earlier=["-"], both=["A"])
    y = dict(key="B", distant=[["A"], ["B"], ["-"]], earlier=["B"], both=["A"])
    assert s.triple([x, y], "key", 0, "distant") == [1.333, 0.333, 0.333]
    assert s.movement([x, y], "key", 0) == [[0, 1, 0], [0, 0, 0], [1, 0, 0]]
    assert s.outcome("-", "neither") == 2
    assert s.outcome("B", "neither") == 1


def test_letters_case_and_scope():
    pair = (("FRa",), ("a",))
    assert l.vote(pair, [("FRa", "X", "Z")]) == ("A", "A", "B")
    assert l.vote(pair, [("FRA",)]) == ("-", "-", "A")
    assert l.vote(pair, [("a", "a", "FRa")]) == ("B", "-", "B")
    assert f.fraktur(pair) == "A" and f.fraktur(pair[::-1]) == "B"
    assert f.fraktur((("FRa", "b"), ("a", "FRb"))) == "-"
    assert not l.alignment((("FRa",), ("A",)))
    assert not l.alignment((("FRa",), ("a", "a")))
    page = p.Section(4, (("a",), ("FRa", "X")), {1: 1}, {1: pair})
    (got,) = l.predict([page])
    assert got["both"][0] == "-" and got["excluded"][0] == "A"


def test_second_tokenizer_on_raw_sources():
    # Verify a paired difference on the raw readings, including their original TeX.
    direct = set()
    for item in json.loads((p.H92 / "outcome.json").read_text())["places"]:
        a, b = (s.arbiter.signs(item[k]) for k in ("first", "second"))
        if len(a) != len(b):
            continue
        changes = [(x, y) for x, y in zip(a, b, strict=True) if x != y]
        if changes and all(
            x == r"\mathfrak " + y and len(y) == 1 and y.isalpha() for x, y in changes
        ):
            direct.add(item["id"])
    real = {t["number"] for t in s.join(encode(p.audit())) if "collator" in t}
    assert direct == {t["number"] for t in l.audit()} & real
    assert len(direct) == 30


def test_outputs_and_seals():
    pred, script = encode(p.audit()), encode(l.audit())
    assert s.audit(pred) == json.loads((HERE / "counts.json").read_text())
    assert f.audit(pred, script) == json.loads((HERE / "scripts.json").read_text())
    with pytest.raises(ValueError):
        s.audit(pred + b" ")
    with pytest.raises(ValueError):
        f.audit(pred, script + b" ")


def test_h93_gate_allows_zero_decisions_on_real_disagreements(tmp_path):
    """Document a boundary case of the rule at 77724c20. No H93 answers used."""
    from argparse import Namespace

    import arbiter2930

    places = [
        dict(
            id=i,
            page=10,
            row=i,
            mark=1,
            group="made" if i <= 15 else "readers",
            A="$a$",
            B="$b$",
            transcription_is="A" if i % 2 else "B",
        )
        for i in range(1, 31)
    ]
    (tmp_path / "host-only.json").write_text(json.dumps(dict(places=places)))
    rows = []
    for t in places:
        answer = t["transcription_is"] if t["group"] == "made" else "either"
        rows.append(f"{t['id']}\t{answer}\t80\t-\t-\n")
    (tmp_path / "opus").mkdir()
    (tmp_path / "opus/pages.md").write_text(
        "## Page 10\n    r01: blind synthetic example\n"
    )
    (tmp_path / "opus/answers.tsv").write_text("".join(rows))
    arbiter2930.cmd_score(
        Namespace(dest=str(tmp_path), min_decided=15, share=0.85, max_wrong=3)
    )
    result = json.loads((tmp_path / "score.json").read_text())
    assert result["rule_met"] and result["decided"] == result["right"] == 15
    assert all(
        t["result"] == "no choice" for t in result["rows"] if t["group"] == "readers"
    )


def test_h93_context_repeats_no_target_copy():
    import transfer111 as t

    sample = """## Page 40
(the last rows of page 39, for the context)

    r21: ⟦1⟧ $x$
    m01: ⟦2⟧ $y$

Candidates:
* ⟦2⟧  A: `$z$`   B: `$x$`
"""
    (page,) = t.adapt(sample)
    assert page.gaps == {2: 1}
    assert page.context == (("x",), ("y",))
    with pytest.raises(ValueError):
        t.adapt(sample.replace("page 39", "page 45"))
    with pytest.raises(ValueError):
        t.adapt(sample.replace("Page 40", "Page 45"))


def test_h93_transfer():
    import transfer111 as t

    actual = t.audit()
    assert actual == json.loads((HERE / "transfer.json").read_text())
    assert actual["all"]["opus"] == [27, 1, 2]
    for group in actual.values():
        table = group["nearest_by_opus"]
        assert list(map(sum, table)) == group["nearest"]["both"]
        assert list(map(sum, zip(*table, strict=True))) == group["opus"]
