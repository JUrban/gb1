"""Replay the two archived rows in isolation and inspect the question actually asked."""

import json
import sys

import gaps119 as g

sys.path.insert(0, str(g.HERE.parent / "112-boundaries"))
import mark112 as m

fc = m.fc
LEAF = "IMG_1115_L"


def render(path, threshold):
    words, edits = m.load(path)
    tokens = []
    instructions = []
    for row in (20, 21):
        if words[row] != "1:¤" or len(edits[row]) != 1:
            raise ValueError("not an isolated two-mark example")
        tokens.append({"pg": LEAF, "row": row, "k": 1, "text": "¤", "struck": False})
        e = edits[row][0]
        if e["where"] != "1" or e["op"] not in {"formula", "delete"}:
            raise ValueError("unexpected edit")
        if int(e["cert"]) >= threshold:
            instructions.append({**e, "cert": int(e["cert"])})
    result, skipped = fc.C.apply(
        tokens, instructions, rows=(20, 21), page=LEAF, moves=("order", "source")
    )
    if skipped:
        raise ValueError("missing edit")
    return result


def replay():
    first, second = g.src.files27()[LEAF]
    left = render(first, 60)
    right = render(second, 0)
    ((main,), (base, addition)) = left, right
    if [t["row"] for t in (main, base, addition)] != [20, 20, 21]:
        raise ValueError("addresses changed")
    long, short, extra = [fc.symbols(t["text"]) for t in (main, base, addition)]
    (candidate,) = [
        r
        for r in json.loads((g.src.p.H92 / "outcome.json").read_bytes())["places"]
        if r["id"] == 15
    ]
    if (
        candidate["pg"],
        candidate["row"],
        fc.symbols(candidate["first"]),
        fc.symbols(candidate["second"]),
    ) != (LEAF, 20, long, short):
        raise ValueError("not the H92 comparison")
    raw = (g.src.p.H92 / "opus_1/pages.md").read_text()
    (home,) = [p for p in g.src.p.parse(raw) if p.page == 50]
    if set(home.pairs[15]) != {long, short}:
        raise ValueError("changed choices")
    body = raw.split("## Page 50\n")[1].split("Candidates on page 50:")[0]
    info = {
        "prompt_has_row_21": "    l21:" in body,
        "prompt_has_extra_as_standalone_formula": extra in home.context,
        "possible_starts": list(g.cuts(long, short)),
        "extra_length": len(extra),
        "fragment_starts": [
            i for i in range(1, len(short)) if short[:i] + extra + short[i:] == long
        ],
        "reverse_starts": [
            i
            for i in range(1, len(short))
            if short[:i] + extra[::-1] + short[i:] == long
        ],
        "compare": {},
    }
    for enabled in (False, True):
        a = [t.copy() for t in left]
        counts, unpaired = fc.compare(a, right, LEAF, neighbours=enabled)
        if a[0]["second"]["text"] != base["text"] or [t["text"] for t in unpaired] != [
            addition["text"]
        ]:
            raise ValueError("comparator now handles or pairs these differently")
        info["compare"][str(enabled)] = {
            "same": a[0]["second"]["same"],
            "different": sum(
                counts[size, "different"] for size in ("1-3", "4-10", "11+")
            ),
            "extra": counts["only the second reader"],
        }
    info["unresolved_marks_if_first_cutoff_80"] = sum(
        t["text"] == "¤" for t in render(first, 80)
    )
    return info


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
