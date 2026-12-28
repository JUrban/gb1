"""Build the unlabelled study 122 cards and their length controls. No vote or key reads."""
from argparse import ArgumentParser
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("122-contrasts", "110-qwen-argument")]
import cards122 as source  # noqa: E402
from read110 import ROOT, check, lock  # noqa: E402


def lines(book, key):
    p, start = key
    return tuple(book.rows.get((p, i), ()) for i in range(start, start + 5))


def show(rows, choices):
    return " | ".join(" ".join(w.upper() if w in choices else w for w in row)
                      or "…" for row in rows)


def control(book, windows, excluded, query, evidence):
    n = sum(map(len, windows[evidence]))
    terms = source.s.stemset(query.masked)
    def score(key):
        rows = windows[key]
        return (abs(sum(map(len, rows)) - n),
                len(terms & book.windows[key]),
                abs(book.occupied[key] - book.occupied[evidence]), key)
    eligible = (k for k, rows in windows.items()
                if k[0] not in excluded and source.s.distant(k[0], query.page)
                and all(w not in query.pair for row in rows for w in row))
    return min(eligible, key=score)


def build():
    book, _, cards = source.build()
    targets = {q.page for q, _, _ in cards}
    support = {k[0] for _, _, k in cards}
    check(len(cards) == len(targets) == 16 and len(support) == 14 and not targets & support)
    windows = {key: lines(book, key) for key in book.windows}
    packet, counts, keys = [], [], []
    for q, words, key in cards:
        selected = control(book, windows, targets | support, q, key)
        keys.append(selected)
        a, b = windows[key], windows[selected]
        counts.append([sum(map(len, a)), sum(map(len, b))])
        check(all(any(w in row for row in a) for w in words))
        check(all(w not in row for row in b for w in words))
        packet.append(dict(row=" ".join(q.masked), words=list(words),
                           contrast=show(a, words), unrelated=show(b, words), alone=""))
    check(len({q.address for q, _, _ in cards}) == 16)
    stats = dict(cases=len(cards), equal_length=sum(a == b for a, b in counts),
                 maximum_difference=max(abs(a - b) for a, b in counts),
                 words=[sum(v) for v in zip(*counts)], distinct_windows=len(set(keys)),
                 control_pages=len({p for p, _ in keys}))
    return packet, cards, stats


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    dest = opt.dest.resolve()
    check(not dest.is_relative_to(ROOT))
    packet, _, stats = build()
    print(stats)
    print("Packet", lock(dest / "packet.json", packet, True))
