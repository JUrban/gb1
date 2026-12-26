"""Check small, identified passages in the published layout. No edition writes."""

import json
import re

import moves72 as m

# Photograph position -> ordered layout lines, with the contributing physical
# addresses in each line. An integer takes a whole row. A triple takes a closed span.
LAYOUT = {
    29: {19: [(19, 1, 3), 22, (19, 4, 13)], 22: []},
    54: {17: [], 18: [], 19: [19, 18, 17]},
    75: {
        14: [(14, 1, 4)],
        15: [15],
        16: [16],
        17: [17],
        18: [18],
        19: [19],
        20: [20],
        21: [21, (23, 4, 5)],
        22: [22, (23, 1, 3)],
        23: [(14, 5, 8)],
    },
    91: {15: [], 16: [16], 17: [(17, 1, 7), 15, (17, 8, 8)]},
    95: {23: [23], 24: [24], 25: [25]},
    101: {6: [6], 8: [(7, 7, 11), 8], 5: [], 7: [5, (7, 1, 6)], 9: [9]},
}


def page(n):
    return (m.lab.ROOT / f"edition/ms1927/p{n:03d}.md").read_text()


def packet(n):
    data = m.screen.DATA
    selection = json.loads((data / "edition_map.json").read_text())
    (name,) = [k for k, v in selection.items() if int(v) == n]
    paths = []
    for path in m.screen.published():
        folder = path.parents[1]
        items = json.loads(folder.with_name(folder.name + "_index.json").read_text())
        if any(x["pid"] == path.parent.name and x["name"] == name for x in items):
            paths.append(path)
    (path,) = paths
    return path


def layout(n):
    path = packet(n)
    spec = LAYOUT[n]
    words = [t for t in m.terms(path)[0] if t["row"] in spec]
    ops = [e for e in m.edits(path) if e["row"] in spec]
    section = page(n).split("## The page as written (layout step)")[1].split("\n## ")[0]
    lines = {
        int(r): s.strip()
        for r, s in re.findall(r"^- \*\*l(\d+)\*\* (.+)$", section, re.MULTILINE)
        if int(r) in spec
    }
    assert list(lines) == list(spec)
    out = []
    for line, spans in spec.items():
        group = []
        for span in spans:
            row, first, last = (span, 1, len(words)) if isinstance(span, int) else span
            block = [t for t in words if t["row"] == row and first <= t["k"] <= last]
            assert block
            group.extend(block)
        if not group:
            assert lines[line] == "*(read elsewhere or empty)*"
        else:
            expected = [
                (w, bool(i % 2))
                for i, s in enumerate(lines[line].split("~~"))
                for w in s.split()
            ]
            assert m.visible(group) == expected, (n, line, expected, m.visible(group))
        out.extend(group)
    assert sorted(map(id, words)) == sorted(map(id, out))
    return out, ops


def chain75(ops):
    """Counterfactual based on n79_19/notes.md, not new readings or certainties."""
    result = []
    for e in ops:
        if e["op"] == "move" and e["row"] == 15:
            assert e["text"] == "after r23:5"
            result.append(dict(e, row=14, where="5-8"))
            e = dict(e, text="after r14:8")
        if e["op"] == "move" and e["row"] == 16:
            assert e["text"] == "after r23:5"
            e = dict(e, text="after r15:5")
        result.append(e)
    return result


def run(n, base, ops, switches):
    result, skipped = m.C.apply(
        base, ops, rows=set(LAYOUT[n]), page="P", moves=switches
    )
    assert not skipped
    return result


def chain101(ops):
    """r07:6 is separated from r07:7-11 in the earlier layout. Link them explicitly."""
    result = []
    for e in ops:
        if e["op"] == "move" and e["row"] == 7:
            assert e["where"] == "6-11"
            result.append(dict(e, where="6"))
            e = dict(e, where="7-11", text="after r07:6")
        if e["op"] == "move" and e["row"] == 8:
            e = dict(e, text="after r07:11")
        result.append(e)
    return result


def later(ops):
    """Swap only these adjacent pairs as a control, not a general rewrite."""
    copy = list(ops)
    (i,) = [i for i, e in enumerate(copy) if e["op"] == "move"]
    assert i and copy[i - 1]["op"] in {"formula", "replace"}
    assert copy[i]["row"] == copy[i - 1]["row"]
    copy[i - 1], copy[i] = copy[i], copy[i - 1]
    return copy


def evidence(n, out):
    """Local, post hoc constraints, not estimates of handwriting accuracy."""
    words = [t["text"] for t in out]
    sentence = " ".join(words)
    if n == 29:
        i = words.index("für")
        return {
            "struck_phrase": words[i : i + 3] == ["für", "ein", "system"]
            and all(t["struck"] for t in out[i : i + 3])
        }
    if n == 54:
        return {
            "exclamation_attached": words[-2:] == [r"$\mathfrak{V}(\mathfrak{M})$", "!"]
        }
    if n == 91:
        phrase = " ".join(words[words.index("übergang") :]).replace(
            "übergang", "Übergang"
        )
        printed = page(n).split("## Running German text")[1]
        return {
            "same_as_struck": any(
                "beim " + phrase in part for part in printed.split("~~")[1::2]
            )
        }
    if n == 95:
        return {
            "right_block": words[-4:]
            == [
                "?",
                r"$(Ec)\mathfrak{A}c$",
                "also",
                r"$(Ec)(\mathfrak{A}c \& (\mathfrak{B}c \to (a)\mathfrak{C}c, a))$",
            ]
        }
    if n == 101:
        return {
            "boxed_note": "beziehung $<$ wir können dann wie bei den zahlen das axiom der"
            in sentence,
            "end_of_note": "entbehren entbehrlichkeit des rekursionsschemas:"
            in sentence,
            "main_line": r"einführung einer funktion $\varphi(a, b, u, v)$" in sentence,
        }
    assert n == 75
    # Test the first formula pair across this join, before inferring any missing words.
    lhs = words.index(r"$\overline{A \to B}$")
    rhs = next(w for w in words[lhs + 1 :] if w.startswith("$"))
    predicates = {
        r"$A \& \overline{B}$": lambda a, b: a and not b,
        r"$A \& A$": lambda a, b: a and a,
    }
    bad = [
        [a, b]
        for a in (0, 1)
        for b in (0, 1)
        if (not ((not a) or b)) != predicates[rhs](a, b)
    ]
    return {
        "failed_valuations_AB": bad,
        "heading": r"$\circledast$ ferner die beiden distributiven gesetze:"
        in sentence,
        "both_laws": r'gesetze: $A \vee (B \& C)$ ersetzbar durch $(A \vee B) \& (A \vee C)$ $A \& (B \vee C)$ " " $(A \& B) \vee (A \& C)$'
        in sentence,
        "right_column": r'$A \& \overline{B}$ " $A \& A$ durch $A$ $A \vee A$ " $A$ kommutative und assoziative rechnung! $\circledast$'
        in sentence,
    }


def inversions():
    result = {}
    for n in LAYOUT:
        base, ops = layout(n)
        for i, sequence in m.inverted(base, ops, "P").items():
            result[f"{n}:r{ops[i]['row']:02d}"] = sequence
    return result


def passages():
    cases = {}
    for n in LAYOUT:
        base, ops = layout(n)
        baseline = run(n, base, ops, ())
        variants = [
            ("+".join(s) or "default", ops, s) for s in m.OPTIONS if "source" not in s
        ]
        if n in (75, 101):
            variants.append(("chain", (chain75 if n == 75 else chain101)(ops), ()))
        if n in (29, 54):
            variants.append(("expand_later+stay", later(ops), ("stay",)))
        cases[n] = {}
        for label, edits, s in variants:
            out = run(n, base, edits, s)
            assert m.Counter(m.signature(out)) == m.Counter(m.signature(baseline))
            cases[n][label] = {"change": m.compare(baseline, out), **evidence(n, out)}
    return cases


def rehearsal():
    tokens, ops = m.lab.packet()
    base, skipped = m.lab.apply(tokens, ops)
    assert not skipped
    result = {}
    ref = m.lab.selections()["all"]
    for switches in m.OPTIONS:
        out, left = m.C.apply(
            tokens,
            [o for o in ops if o["cert"] >= 60],
            rows=set(m.lab.POSITIONS),
            page=m.lab.NAME,
            moves=switches,
        )
        expected = m.lab.arrange(base, ops, **dict.fromkeys(switches, True))
        assert not left and m.signature(expected) == m.signature(out)
        score = m.lab.score(out, ref)
        result["+".join(switches) or "default"] = {
            k: score[k] for k in ("n", "exact", "word_edits")
        }
    return result


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "layout_1927": passages(),
                "inverted_spans": inversions(),
                "rehearsal119_all_rows": rehearsal(),
            },
            indent=2,
            sort_keys=True,
        )
    )
