"""Generate one alternative per eligible machine agreement. No key for ranking."""

import hashlib
import json
import sys
import tarfile
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "122-contrasts"))
import cards122 as c

Spot = tuple[int, int, int]  # page, physical row, normalized token index
Line = tuple[str, ...]
Window = tuple[int, int]


@dataclass(frozen=True)
class Reading:
    first: Line
    text: Line
    final: Line


def inputs():
    """Project only the machine readings, checking the two archives share A1."""
    pairs = c.machines()
    rows = {}
    with tarfile.open(c.a.ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as arc:
        for fold in range(3):
            with arc.extractfile(f"a1_lmb/score_opus_f{fold}.json") as f:
                for item in json.load(f)["rows"]:
                    k = tuple(item["key"])
                    first, final = pairs[k]
                    if k in rows or first != c.a.tokens(item["first"]):
                        raise ValueError("unpaired machine outputs")
                    rows[k] = Reading(first, c.a.tokens(item["strict"]), final)
    if rows.keys() != pairs.keys():
        raise ValueError("missing machine output")
    return rows


def agreements(rows):
    for (p, r), x in sorted(rows.items()):
        a = c.a.singles(x.final, x.first)
        b = c.a.singles(x.final, x.text)
        for i, w in enumerate(x.final):
            if (
                len(w) >= 5
                and w.isalpha()
                and i in a
                and i in b
                and (x.first[a[i]] == w == x.text[b[i]])
            ):
                yield p, r, i


def compatible(word, rival):
    return (
        rival != word
        and len(rival) >= 5
        and rival.isalpha()
        and c.a.sl.pair_kind(word, rival) == "same stem, other ending"
    )


def query(rows, spot):
    p, r, i = spot
    line = rows[p, r].final
    masked = line[:i] + ("[?]",) + line[i + 1 :]
    terms = set()
    for j in range(r - 5, r + 6):
        if (p, j) in rows:
            terms.update(c.s.stemset(masked if j == r else rows[p, j].final))
    return masked, terms


def extent(masked, i, words, j, pair):
    length = 0
    for d in (-1, 1):
        for step in (d, 2 * d):
            if not (0 <= i + step < len(masked) and 0 <= j + step < len(words)):
                break
            v = masked[i + step]
            if not v.isalpha() or v in pair or v != words[j + step]:
                break
            length += 1
    return length


def tie(spot):
    return hashlib.sha256(f"125:{spot[0]}.{spot[1]}.{spot[2]}".encode()).digest()


@dataclass(frozen=True)
class Offer:
    word: str
    at: Spot
    window: Window
    length: int
    current: int
    overlap: int
    pages: int

    @property
    def advantage(self):
        return self.length - self.current

    def rank(self):
        return -self.advantage, -self.length, -self.overlap, -self.pages

    def choice(self):
        return self.rank(), self.word, self.at, self.window


@dataclass(frozen=True)
class Slate:
    spot: Spot
    current: str
    joint: Offer | None
    wide: Offer | None
    frequent: Offer | None
    together: tuple[str, ...]
    anywhere: tuple[str, ...]


def best(v, current, locs, by_context=True):
    pages = len({k[0] for _, _, k, _ in locs})
    if by_context:
        length, count, k, win = min(locs, key=lambda h: (-h[0], -h[1], h[2], h[3]))
    else:
        length, count, k, win = min(locs, key=lambda h: (h[2], h[3]))
    return Offer(v, k, win, length, current, count, pages)


class Evidence:
    def __init__(self, book):
        self.book = book
        self.by_prefix = defaultdict(set)
        self.positions = defaultdict(list)
        self.windows = defaultdict(set)
        for (p, r), words in sorted(book.rows.items()):
            possible = sorted(c.starts(book, (p, r)))
            for j, w in enumerate(words):
                if len(w) >= 5 and w.isalpha():
                    self.by_prefix[w[:3]].add(w)
                    self.positions[w].append(((p, r, j), possible))
                    self.windows[w].update(possible)

    def distant(self, word, page):
        return [
            (k, windows)
            for k, windows in self.positions.get(word, ())
            if c.s.distant(k[0], page)
        ]

    def propose(self, rows, spot):
        p, r, i = spot
        w = rows[p, r].final[i]
        masked, terms = query(rows, spot)
        here = self.distant(w, p)
        joint = []
        wide = []
        frequent = []
        for v in sorted(self.by_prefix.get(w[:3], ())):
            if not compatible(w, v):
                continue
            pair = w, v
            other = self.distant(v, p)
            if not other:
                continue
            terms_v = terms - {c.s.search.stem(u) for u in pair}

            def match(loc, pair=pair):
                return extent(masked, i, self.book.rows[loc[:2]], loc[2], pair)

            current = max((match(k) for k, _ in here), default=0)
            hits = [
                (match(k), len(terms_v & self.book.windows[win]), k, win)
                for k, wins in other
                for win in wins
            ]
            common = [h for h in hits if h[3] in self.windows.get(w, ())]

            wide.append(best(v, current, hits))
            if common:
                joint.append(best(v, current, common))
                frequent.append(best(v, current, common, False))
        return Slate(
            spot,
            w,
            min(joint, key=Offer.choice, default=None),
            min(wide, key=Offer.choice, default=None),
            min(frequent, key=lambda x: (-x.pages, x.word), default=None),
            tuple(t.word for t in joint),
            tuple(t.word for t in wide),
        )


def order(slates, mode):
    pairs = [(x.spot, getattr(x, mode)) for x in slates if getattr(x, mode)]

    def rank(x):
        spot, offer = x
        key = (-offer.pages,) if mode == "frequent" else offer.rank()
        return key, tie(spot)

    return sorted(pairs, key=rank)


def build(rows, book, remove=False):
    if remove:
        pages = {p for p, _ in rows}
        book = c.s.Pages({k: v for k, v in book.rows.items() if k[0] not in pages})
    idx = Evidence(book)
    return [idx.propose(rows, spot) for spot in agreements(rows)]


def signature(slates):
    data = [[asdict(x) for x in slates]]
    for mode in ("joint", "wide", "frequent"):
        data.append([k for k, _ in order(slates, mode)])
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "sites": len(slates),
        "joint": sum(bool(x.joint) for x in slates),
        "wide": sum(bool(x.wide) for x in slates),
    }


def freeze():
    rows, book = inputs(), c.index()
    return {
        name: signature(build(rows, book, remove))
        for name, remove in (("all", False), ("disjoint", True))
    }


if __name__ == "__main__":
    print(json.dumps(freeze(), sort_keys=True, indent=2))
