"""Generate reader prompts from archived outputs. Reference words stay with the evaluator."""

import argparse
import hashlib
import json
import random
import sys
import tarfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "68-witness"))
from panel68 import RESERVED, ROOT, load, singles, tokens

SKIP = {"hat", "haben", "werden", "wird"}


@dataclass(frozen=True)
class Versions:
    text: tuple
    final: tuple
    scored: bool


@dataclass(frozen=True)
class Card:
    key: tuple
    index: int
    direction: int
    reverse: bool

    @property
    def neighbor(self):
        f, p, i = self.key
        return f, p, i + self.direction


def replies(archive, folder, page):
    with archive.extractfile(f"{folder}/p{page:03d}.json") as f:
        data = json.load(f)
    assert int(data["page"]) == page and page not in RESERVED
    out = {int(k): v for k, v in data["rows"].items()}
    assert len(out) == len(data["rows"])
    return out


def context(rows):
    lines = {r.address: Versions(r.text, r.final, True) for r in rows}
    with (
        tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as a,
        tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as b,
    ):
        for fold, page in sorted({(r.fold, r.page) for r in rows}):
            old = replies(a, f"a1_lmb/text_v1_opus/f{fold}", page)
            new = replies(b, f"look_v1_opus/f{fold}", page)
            for i in sorted(old.keys() & new.keys()):
                k = fold, page, i
                x = tokens(old[i].get("strict") or "")
                y = tokens(new[i].get("final") or "")
                if x and y:
                    if k in lines:
                        assert lines[k] == Versions(x, y, True)
                    else:
                        lines[k] = Versions(x, y, False)
    return lines


def edge(line, d):
    return [i for i, t in enumerate(line) if t.isalpha()][::d]


def choose(row, lines):
    links = singles(row.final, row.text)
    for direction in (-1, 1):
        q = lines.get((row.fold, row.page, row.line + direction))
        if not q:
            continue
        old, new = ([v[i] for i in edge(v, direction)[:5]] for v in (q.text, q.final))
        if not old or not new or old == new:
            continue
        for i in edge(row.final, -direction)[:2]:
            w = row.final[i]
            if len(w) >= 3 and w not in SKIP and i in links and w == row.text[links[i]]:
                return i, direction
    return None


def make():
    rows, _ = load()
    rows = [r for r in rows if r.page != 87]
    lines = context(rows)
    rng = random.Random(702612)
    cards = []
    for r in rows:
        pair = choose(r, lines)
        if pair:
            cards.append(Card(r.address, *pair, bool(rng.randrange(2))))
    rng.shuffle(cards)
    assert len(cards) == len({c.key for c in cards}) == 97
    return cards, lines


def masked(lines, cards):
    display = dict(lines)
    for c in cards:
        line = lines[c.key]
        j = singles(line.final, line.text)[c.index]
        assert line.text[j] == line.final[c.index]

        def hide(v, i):
            return v[:i] + (v[i][:2] + "_",) + v[i + 1 :]

        display[c.key] = Versions(
            hide(line.text, j), hide(line.final, c.index), line.scored
        )
    return display


def prompts(cards, lines, paired):
    view = masked(lines, cards)
    for num, c in enumerate(cards, 1):
        current = " ".join(view[c.key].final)
        if paired:
            q = view[c.neighbor]
            x, y = (" ".join(z) for z in (q.text, q.final))
            if c.reverse:
                x, y = y, x
            current = (
                f"{'BEFORE' if c.direction < 0 else 'AFTER'} {current} | A {x} | B {y}"
            )
        yield f"{num} {current}"


def fingerprint(cards, lines):
    return {
        k: hashlib.sha256(
            ("\n".join(prompts(cards, lines, flag)) + "\n").encode()
        ).hexdigest()
        for k, flag in [("row", False), ("pair", True)]
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=["row", "pair", "stats"])
    args = parser.parse_args()
    cards, lines = make()
    if args.view == "stats":
        print(json.dumps(fingerprint(cards, lines), sort_keys=True, indent=2))
        print(Counter((c.direction, lines[c.neighbor].scored) for c in cards))
    else:
        print(*prompts(cards, lines, args.view == "pair"), sep="\n")
