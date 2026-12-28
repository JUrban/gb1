"""Mask one short predicate argument. Import only 113's permitted packets."""

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "113-styles"))
import examples113 as src

HEAD = re.compile("(?:FR)?[A-DF-Z]")
LOWER = re.compile("[a-z]")


class Slot(NamedTuple):
    pos: int
    head: str


def slots(seq):
    """Detect Hx or H(x), excluding indexed, primed and multi-letter bare x."""
    found = []
    for i, head in enumerate(seq[:-1]):
        if not HEAD.fullmatch(head):
            continue
        x = seq[i + 1]
        if LOWER.fullmatch(x):
            if i + 2 < len(seq):
                nxt = seq[i + 2]
                if nxt in ("_", "^", "'") or re.fullmatch("(?:FR|SC)?[a-z]", nxt):
                    continue
            found.append(Slot(i + 1, head))
        elif (
            x == "("
            and i + 3 < len(seq)
            and LOWER.fullmatch(seq[i + 2])
            and seq[i + 3] == ")"
        ):
            found.append(Slot(i + 2, head))
    return tuple(found)


@dataclass(frozen=True)
class Item:
    leaf: str
    row: int
    word: int
    seq: tuple
    args: tuple

    @property
    def photo(self):
        if self.leaf.isdigit():
            return int(self.leaf) // 2
        return self.leaf.rsplit("_", 1)[0]

    @property
    def address(self):
        return self.leaf, self.row, self.word


def sample(book):
    if book not in ("27", "29"):
        raise ValueError("unknown notebook")
    files = src.files27() if book == "27" else src.files29()
    blocked = {
        (r["pg"], r["row"])
        for r in json.loads((src.p.H92 / "outcome.json").read_bytes())["places"]
    }
    # Recover 113's exact agreed pool, using full styled signs for the tests.
    expected, letters = src.agreed(book, files, blocked)
    refs = {(e.leaf, e.row, e.word): e.plain for e in letters}
    records = []
    for leaf, (first, second) in sorted(files.items()):
        a, b = src.edits(first), src.edits(second)
        for row, word in sorted(a.keys() & b.keys()):
            key = leaf, row, word
            if key not in refs:
                continue
            ((x, cx),) = a[row, word]
            ((y, cy),) = b[row, word]
            signs = tuple(src.fnorm(x))
            if (
                min(cx, cy) < 80
                or signs != tuple(src.fnorm(y))
                or tuple(src.plain_letters(signs)) != refs[key]
                or (leaf, row) in blocked
            ):
                raise ValueError("wrong donor")
            if args := slots(signs):
                records.append(Item(leaf, row, word, signs, args))
    if expected["agreed"] != {"27": 528, "29": 984}[book]:
        raise ValueError("113 inventory changed")
    return records


def mode(chars):
    most = Counter(chars).most_common(2)
    if not most or (len(most) == 2 and most[0][1] == most[1][1]):
        return None
    return most[0][0]


def unanimous(xs, need=2):
    return xs[0] if len(xs) >= need and len(set(xs)) == 1 else None


def decisions(item, at=0):
    """Use only unmasked letters. Addresses, capitalization and slot count are supplied."""
    chosen = item.args[at]
    rest = item.args[:at] + item.args[at + 1 :]
    visible = [item.seq[s.pos] for s in rest]
    right = [t for t in item.seq[chosen.pos + 1 :] if LOWER.fullmatch(t)]
    left = [t for t in item.seq[: chosen.pos] if LOWER.fullmatch(t)]
    double = unanimous(visible)
    return {
        "two": double,
        "diverse": double if len({s.head for s in rest}) >= 2 else None,
        "one": unanimous(visible, 1),
        "first_other": visible[0] if visible else None,
        "left_mode": mode(left),
        "right_mode": mode(right),
        "right_two": unanimous(right),
    }


def dedup(items):
    distinct = {}
    for item in items:
        distinct.setdefault(item.seq, item)
    return list(distinct.values())


def freeze():
    result = {}
    for book in ("27", "29"):
        items = sample(book)
        if len({t.address for t in items}) != len(items):
            raise ValueError("duplicate address")
        result[book] = [
            (t.address, [decisions(t, k) for k in range(len(t.args))]) for t in items
        ]
    return json.dumps(result, sort_keys=True, separators=(",", ":"))


if __name__ == "__main__":
    print(freeze())
