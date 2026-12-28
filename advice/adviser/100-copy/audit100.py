"""Aggregate H91 controls and H90 text overlap. Reads no edition or reference answers for prediction."""

import csv
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import visible100 as v

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/ms1927"), str(ROOT / "scripts")]
import loop_marks as lm  # noqa: E402
import marks_argument as ma  # noqa: E402

H90, H91 = [ROOT / f"annotations/ms1927/unread_marks_h{n}" for n in (90, 91)]


def load(d):
    return json.loads((d / "outcome.json").read_text())


def verify(folder):
    files = json.loads((folder / "PROVENANCE.json").read_text())["files"]
    for name, digest in files.items():
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError("archived packet has changed")


@lru_cache(None)
def signs(formula):
    if formula is None:
        return ()
    xs = lm.norm(ma.MK.plain(formula))
    return xs if isinstance(xs, tuple) else ()


def contained(key, formulas):
    return bool(key) and any(lm.within(key, seq) for seq in formulas)


def appearance(key, formulas):
    if not key:
        raise ValueError("need a nonempty key")
    if key in formulas:
        return "whole"
    return "inside" if contained(key, formulas) else "absent"


def side(which, left, right):
    return {
        (True, True): "both",
        (True, False): "left",
        (False, True): "right",
        (False, False): "neither",
    }[which in left, which in right]


def formula_scores(view, key, answer, packet):
    left = tuple(map(signs, view.left))
    right = tuple(map(signs, view.right))
    options = left + right
    nearest = signs(view.closest)
    scores = {
        "previous": left[0] if left else (),
        "next": right[0] if right else (),
        "nearest": nearest,
        "reader": answer,
    }
    hits = {
        label: ("correct" if choice == key else "wrong" if choice else "skip")
        for label, choice in scores.items()
    }
    return dict(
        categories=dict(
            signs="single" if len(key) == 1 else "multiple",
            section=appearance(key, options),
            packet=appearance(key, packet),
            side=side(key, left, right),
        ),
        hits=hits,
        reader_only=answer == key and nearest != key,
        nearest_only=nearest == key and answer != key,
    )


def summarize(rows):
    counts = defaultdict(Counter)
    for x in rows:
        groups = ["all", *(k + "/" + g for k, g in x["categories"].items())]
        for group in groups:
            tally = counts[group]
            tally.update(
                n=1,
                reader_only=int(x["reader_only"]),
                nearest_only=int(x["nearest_only"]),
            )
            for model, h in x["hits"].items():
                tally[model + "_" + h] += 1
    return counts


def overlap(key, blind, section):
    return dict(
        n=1,
        ink_text_whole=int(key in blind),
        argument_text_whole=int(key in section),
        both_whole=int(key in blind and key in section),
        both_contain=int(contained(key, blind) and contained(key, section)),
        neither_contains=int(not contained(key, blind) and not contained(key, section)),
    )


def audit():
    # Freeze all copy predictions and the row-template flag before joining metadata.
    pages = (H91 / "pages.md").read_text()
    views = v.views(pages)
    visible = v.inventory(pages)
    other = v.ink_prompts((H90 / "rows.md").read_text())
    for folder in (H90, H91):
        verify(folder)
    packet = tuple(map(signs, visible))
    with (H91 / "places.tsv").open() as f:
        places = list(csv.DictReader(f, delimiter="\t"))
    answers = ma.read_answers(H91 / "opus/answers.tsv")
    outcome = load(H91)
    marks = {m["id"]: m for m in outcome["marks"]}
    blind = {m["name"]: m for m in load(H90)["marks"]}
    if not (
        set(views)
        == set(answers)
        == {int(x["number"]) for x in places}
        == set(range(1, 65))
        and len(places) == 64
    ):
        raise ValueError("incomplete packet")
    if {m["name"] for m in marks.values()} != set(blind) or len(marks) != 28:
        raise ValueError("unaligned studies")
    rows = []
    shapes = defaultdict(Counter)
    shared = defaultdict(Counter)
    decisions = Counter()
    for x in places:
        i = int(x["number"])
        view = views[i]
        if (view.page, view.row) != (int(x["page"]), int(x["row"])):
            raise ValueError("display address mismatch")
        kind, answer = ma.kind_of(answers[i][0])
        if x["kind"] == "formula taken out":
            group = "formula"
            key = lm.norm(x["key"])
            rows.append(formula_scores(view, key, answer, packet))
        elif x["kind"] == "place between words":
            group = "empty"
        else:
            group = "asked"
            m = marks[i]
            b = blind[m["name"]]
            if (
                x["kind"] != "asked: " + m["name"]
                or m["argument"]["opus"]["answer"] != answers[i][0]
            ):
                raise ValueError("argument mismatch")
            if (b["decision"], b["same_place"], b["answers"]) != (
                m["blind"],
                m["same_place"],
                m["answers"],
            ):
                raise ValueError("blind mismatch")
            decision, printed, _ = ma.decide(m, ["opus"])
            if (decision, printed) != (m["decision"], m["printed"]):
                raise ValueError("decision mismatch")
            decisions[decision] += 1
            if b["decision"] == "printed as doubtful":
                keys = {signs(c["answer"]) for c in b["answers"].values()}
                if len(keys) != 1 or not b["same_place"] or not next(iter(keys)):
                    raise ValueError("expected one common formula")
                key = keys.pop()
                ink = tuple(map(signs, other[m["name"]]))
                section = tuple(map(signs, view.left + view.right))
                for k in ("agreed", "accepted" if printed else "other"):
                    shared[k].update(overlap(key, ink, section))
                if answer and key != answer:
                    shared["different_ink"].update(overlap(key, ink, section))
                    shared["different_argument"].update(overlap(answer, ink, section))
        shapes[group].update(
            n=1,
            shape=int(view.empty_shape),
            said_nothing=int(kind == "nothing"),
            both=int(view.empty_shape and kind == "nothing"),
        )
    scores = summarize(rows)
    reader = outcome["argument_readers"]["opus"]
    s = scores["all"]
    if (
        s["n"],
        s["reader_correct"],
        s["reader_wrong"] + s["reader_correct"],
        shapes["empty"]["said_nothing"],
    ) != (
        reader["formula_controls"],
        reader["committed_right"],
        reader["committed"],
        reader["planted_nothing"],
    ):
        raise ValueError("control score mismatch")
    return dict(
        formulas=scores,
        negative_controls=shapes,
        visible_to_both=shared,
        decisions=decisions,
    )


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
