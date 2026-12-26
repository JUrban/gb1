"""Construct a masked reader view without using reference words to select or place slots."""

import argparse
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "55-neither"))
from cases55 import Pair, archive, select


@dataclass(frozen=True)
class Card:
    pair: tuple
    site: Pair
    disputed: bool


def panel(rows):
    groups, stats = select(rows, "a1")
    old = json.loads((HERE.parent / "55-neither" / "selected.json").read_text())["a1"]
    for k, v in stats.items():
        if v != old[k]:
            raise ValueError("selection changed")

    def pair(q):
        return tuple(sorted([rows[q.row]["chain"][q.i], rows[q.row]["a1"][q.j]]))

    freq = Counter(pair(q) for q in groups["dispute"])
    cards = [Card(pair(q), q, True) for q in groups["dispute"] if freq[pair(q)] >= 2]
    taken = {c.site.row for c in cards}
    assert len(taken) == len(cards) == 31
    rng = random.Random(61147)
    pool = list(groups["same"])
    rng.shuffle(pool)
    for options in sorted({c.pair for c in cards}):
        start = rng.randrange(2)
        for j in range(freq[options]):
            side = (start + j) % 2
            for w in (options[side], options[1 - side]):
                q = next(
                    (z for z in pool if z.row not in taken and pair(z) == (w, w)), None
                )
                if q:
                    cards.append(Card(options, q, False))
                    taken.add(q.row)
                    break
    rng.shuffle(cards)
    return cards


def masked(rows, cards):
    slots = {c.site.row: c.site.i for c in cards}
    if len(slots) != len(cards):
        raise ValueError("duplicate row")
    return {
        key: " ".join(
            "___" if i == slots.get(key) else w for i, w in enumerate(row["chain"])
        )
        for key, row in rows.items()
    }


def lines(rows, cards, whole):
    text = masked(rows, cards)
    if not whole:
        for j, c in enumerate(cards, 1):
            yield f"{j:02} {'/'.join(c.pair)}   {text[c.site.row]}"
        return
    for page in sorted({c.site.row[1] for c in cards}):
        yield ""
        ids = {c.site.row: f"{j:02} {'/'.join(c.pair)}" for j, c in enumerate(cards, 1)}
        last = None
        for key in sorted(text):
            if key[1] != page:
                continue
            jump = key[2] - last - 1 if last is not None else 0
            if jump:
                yield f"... [{jump}]"
            yield f"{ids.get(key, '-')}  {text[key]}"
            last = key[2]


def private(path):
    if path.resolve().is_relative_to(HERE.parents[2]):
        raise ValueError("choose a fresh private path outside the repository")
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--page", action="store_true")
    opts = ap.parse_args()
    rows, _ = archive()
    with private(opts.out).open("x", encoding="utf-8") as f:
        for s in lines(rows, panel(rows), opts.page):
            print(s, file=f)
