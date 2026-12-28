"""Archive replay plus completely invented candidates for the draft-side tests."""

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import paired116 as p
import pytest
import selection116 as s


def test_replay(monkeypatch):
    monkeypatch.setenv("GB_SAME_DIVIDED", "0")
    actual = s.report()
    assert os.environ["GB_SAME_DIVIDED"] == "0"
    assert actual == json.loads(Path(__file__).with_name("counts.json").read_bytes())
    assert actual["splits"]["equal"] == 10 and actual["splits"]["reverse_equal"] == 0
    assert actual["lookup_after_H94"]["all"]["lost"]["third_equals"] == {"first": 10}


def invented():
    first, second = r"$\mathfrak{a}+b=c$", "$a+b=c$"
    tokens = [
        dict(
            row=n,
            text=first,
            cert=90,
            k=1,
            struck=False,
            second=dict(same=False, text=second),
            third_typing=dict(clears=n == 1, text=first if n == 1 else second),
        )
        for n in (1, 2)
    ]
    rows = {
        ("leaf", "leaf", n, 1): dict(
            page=73,
            first=first,
            second=second,
            arg="first",
            kind="style",
            cleared=n == 1,
            outcome="first" if n == 1 else "second",
        )
        for n in (1, 2)
    }
    records = [
        ("N79", 73, s.ar.norm(t["third_typing"]["text"]), t, "leaf", i)
        for i, t in enumerate(tokens)
    ]
    published = {"leaf": dict(page=73, run="N79")}
    return records, lambda run, name: tokens, rows, published


def test_sums_only():
    d = p.summary(*invented())
    assert d["paired_style_long"] == dict(places=2, first=1, second=1)
    assert d["paired_style_long_open_H92"] == dict(places=1, second=1)
    assert d["H94_all"] == dict(paired_choices=2, chosen_exact=1, H94_cleared=1)
    assert d["H94_still_asked"] == dict(paired_choices=1, chosen_exact=0, H94_cleared=0)
    assert d["H94_settled"]["chosen_exact"] == 1
    assert all(type(n) is int for row in d.values() for n in row.values())


@pytest.mark.parametrize("change", ["first", "second", "ordinal", "run", "physical"])
def test_address_alone_is_insufficient(change):
    records, load, rows, pages = invented()
    t = records[0][3]
    if change == "first":
        t["text"] = "$x$"
    elif change == "second":
        t["second"]["text"] = "$x$"
    elif change == "ordinal":
        rows[("leaf", "leaf", 1, 2)] = rows.pop(("leaf", "leaf", 1, 1))
    elif change == "run":
        pages["leaf"]["run"] = "N20"
    else:
        t["pg"] = "other"
    d = p.summary(records, load, rows, pages)
    assert d.get("H94_all", {}).get("chosen_exact", 0) == 0
    if change in {"first", "second"}:
        assert d["join"]["address_only_rejected"] == 1


def test_reject_duplicate():
    records, load, rows, pages = invented()
    with pytest.raises(ValueError, match="duplicate"):
        p.summary(records + records, load, rows, pages)


def test_separate_divided_tokens():
    args = invented()
    for i, r in enumerate(args[0]):
        r[3]["second"].update(
            same=True, divided=dict(first=1, second=2) if i == 0 else None
        )
    d = p.summary(*args)
    assert d["divided"] == dict(paired_tokens=1, exact_tokens=1)
    assert d["other_agreed"] == dict(paired_tokens=1, exact_tokens=0)
    assert "H94_all" not in d


def test_synthetic_cli(tmp_path, monkeypatch, capsys):
    records, load, rows, pages = invented()
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"73": {"run": "N79"}}))
    (tmp_path / "leaf.json").write_text(
        json.dumps(dict(page="leaf", tokens=load("N79", "leaf")))
    )
    folder = tmp_path / "edition/ms1927"
    folder.mkdir(parents=True)
    (folder / "pages.json").write_text(
        json.dumps([dict(name=k, **v) for k, v in pages.items()])
    )
    monkeypatch.setattr(s.j, "ROOT", tmp_path)
    monkeypatch.setattr(s, "archive", lambda: rows)
    monkeypatch.setattr(s.ky, "paired", lambda plan, folders: records)
    monkeypatch.setattr(sys, "argv", ["paired116", str(plan), "N79=" + str(tmp_path)])
    p.main()
    assert json.loads(capsys.readouterr().out) == p.summary(records, load, rows, pages)


def test_synthetic_pairing_reaches_both_places():
    # Support both the original evaluator and the archive-based repair.
    result = demo()
    assert result["numeric_page"]["places"] == result["archived"] == 2
    expected = 2 if hasattr(s.ky, "place_names") else 1
    assert result["numeric_page"]["linked"] == expected


def test_all_archive_slots_with_mock_first_answers():
    rows = s.archive()
    lists, before = s.simulate(rows)
    pages = {k: dict(run="mock", page=v["page"]) for k, v in lists.items()}
    records = []

    def load(run, holder):
        return lists[holder]["tokens"]

    for r in before.values():
        holder, i = r["pname"], r["i"]
        t = load("mock", holder)[i]
        records.append(("mock", 0, s.ar.norm(t["text"]), t, holder, i))
    d = p.summary(records, load, rows, pages)
    assert d["join"] == {"paired_H92": 119}
    assert d["H94_all"] == dict(paired_choices=35, chosen_exact=34, H94_cleared=10)
    assert d["H94_still_asked"]["paired_choices"] == 25
    assert d["paired_style_long_open_H92"] == dict(places=6, first=8)


def demo():
    """Run the actual H95b command on two invented pairs, without real answers."""
    from contextlib import redirect_stdout
    from io import StringIO
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    _, load, rows, pages = invented()
    tokens = load("N79", "leaf")
    book = {"73": [("m", t["third_typing"]["text"]) for t in tokens]}
    scores = {
        "asked": [
            dict(
                name=f"p073_l{t['row']:02d}_f1",
                first=t["text"],
                first_is="A",
                argument={"reader": {"answer": "A", "certainty": 90}},
            )
            for t in tokens
        ]
    }
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        plan = tmp / "plan.json"
        plan.write_text(json.dumps({"73": {"run": "N79", "map": "unused"}}))
        score = tmp / "scores.json"
        score.write_text(json.dumps(scores))
        # The repaired lookup reads the published page map and v79/v20 siblings.
        meta = tmp / "edition/ms1927"
        meta.mkdir(parents=True)
        (meta / "pages.json").write_text(
            json.dumps([dict(name="leaf", **pages["leaf"])])
        )
        lists = tmp / "v79"
        lists.mkdir()
        out = tmp / "result.json"
        args = [
            "keyed",
            str(plan),
            "N79=" + str(lists),
            "--verdicts",
            str(score),
            "--out",
            str(out),
        ]
        c = s.ky.C
        with (
            patch.object(c, "a", SimpleNamespace(names=["leaf"], mapping={"leaf": 73})),
            patch.object(s.marks, "HERE", str(tmp)),
            patch.object(c, "setup", return_value=None),
            patch.object(c, "answer_key", return_value=([dict(page=73)], {}, book)),
            patch.object(c, "all_edits", return_value={"leaf": []}),
            patch.object(
                c, "apply_pages", return_value=({"leaf": tokens}, {"leaf": []}, {})
            ),
            patch.object(sys, "argv", args),
            redirect_stdout(StringIO()),
        ):
            c.cmd_apply(
                SimpleNamespace(run="N79", map=None, dirs="", out=str(lists), min=60)
            )
            leaf = lists / "leaf.json"
            doc = json.loads(leaf.read_bytes())
            doc["tokens"] = tokens
            leaf.write_text(json.dumps(doc))
            result = {}
            try:
                s.ky.main()
                result["raw"] = "completed"
            except ValueError as exc:
                if "Unknown format code" not in str(exc):
                    raise
                result["raw"] = str(exc)
            doc["page"] = 73
            leaf.write_text(json.dumps(doc))
            s.ky.main()
            sums = json.loads(out.read_bytes())["together"]["sums"]["all"][
                "differ in: style"
            ]
            result["numeric_page"] = dict(
                places=sums["places"],
                linked=sum(
                    n
                    for k, n in sums.items()
                    if k.startswith("argument required") and ": key =" in k
                ),
            )
            pairs = s.ky.paired(json.loads(plan.read_bytes()), {"N79": str(lists)})
            result["archived"] = p.summary(pairs, load, rows, pages)["H94_all"][
                "paired_choices"
            ]
            return result


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
