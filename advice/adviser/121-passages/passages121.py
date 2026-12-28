"""Frozen retrieval replay. The index sees only words on eligible distant pages."""

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / d) for d in ("120-domain", "75-parallels", "79-scope")
]
import cues79
import find120
import prepare75

search = find120.worker
EXCLUDE = {25, 45, 64, 85, 91, 113}
OFFSETS = {
    "before": tuple(range(-5, 0)),
    "after": tuple(range(1, 6)),
    "both": (-2, -1, 1, 2),
    "wide": (*range(-5, 0), *range(1, 6)),
    "short": (-1, 1),
}
MAIN = "before5"
ROW = "before1"
CUTS = (1, 3, 8)


def words(text):
    if "not transcribed" in text or text == "(nothing read)":
        return ()
    text = re.sub(r"~~.*?~~|\$[^$]*\$|<sup>.*?</sup>", " ", text)
    text = re.sub(r"\{Ed\.:[^}]*\}|\\cancel\{[^}]*\}", " ", text)
    if re.search(r"[$\\{}<>]|~~", text):
        raise ValueError("unhandled notation")
    return tuple(re.findall("[a-zäöü]+", text.casefold()))


def inputs(book):
    if book == "27":
        rows, _ = find120.read()
        return {k: words(t) for k, t in rows.items() if k[0] not in (18, 50)}, set(), {}
    if book != "29" or set(prepare75.PAGES) != set(range(1, 126)) - EXCLUDE:
        raise ValueError("check notebook exclusions")
    pages = prepare75.rows()
    rows = {(p, r): words(t) for p, leaf in pages.items() for r, (_, t) in leaf.items()}
    stops = set()
    count = 0
    for q, cols in prepare75.logs(pages):
        count += 1
        m = re.search(r"r(\d+)", cols[1])
        if m:
            stops.add((q.exclude[0], int(m[1])))
    if count != 641:
        raise ValueError("question inventory changed")
    return rows, stops, cues79.dataset()


def stemset(tokens):
    return set(search.split_row(" ".join(tokens))[0])


def distant(a, b):
    return abs(a - b) > search.NEAR


@dataclass(frozen=True)
class Target:
    key: tuple
    word: str
    pages: frozenset
    unseen_stem: bool


class Pages:
    def __init__(self, rows):
        self.rows = rows
        self.stems = {k: stemset(t) for k, t in rows.items()}
        self.locations = defaultdict(set)
        self.keys = defaultdict(list)
        for (p, r), tokens in sorted(rows.items()):
            self.keys[p].append(r)
            for w in set(tokens):
                self.locations[w].add((p, r))
        self.starts = {}
        self.visible = {}
        self.windows = {}
        self.occupied = {}
        for p, keys in self.keys.items():
            for start in range(keys[0], keys[-1] - 3):
                k = p, start
                positions = [(p, i) for i in range(start, start + 5)]
                self.visible[k] = tuple(w for j in positions for w in rows.get(j, ()))
                self.windows[k] = set().union(
                    *(self.stems.get(j, ()) for j in positions)
                )
                self.occupied[k] = sum(bool(rows.get(j)) for j in positions)
            for r in keys:
                self.starts[p, r] = self.start(p, r)

    def start(self, p, r):
        lo, hi = self.keys[p][0], self.keys[p][-1]
        if hi - lo < 4:
            raise ValueError("need five positions")
        return p, min(hi - 4, max(lo, r - 2))

    def shift(self, where):
        p, s = where
        lo = self.keys[p][0]
        length = self.keys[p][-1] - lo - 3
        return p, lo + (s - lo + length // 2) % length

    def nearby(self, key):
        p, r = key

        def bounds(q):
            return self.keys[q][0], self.keys[q][-1]

        lo, hi = bounds(p)
        height = (r - lo) / (hi - lo)
        pages = sorted(
            (q for q in self.keys if distant(q, p)), key=lambda q: (abs(q - p), q)
        )
        return [
            self.start(q, round(a + (b - a) * height))
            for q in pages[:8]
            for a, b in [bounds(q)]
        ]

    def targets(self):
        for k, tokens in sorted(self.rows.items()):
            p, r = k
            others = {
                search.stem(w) for i in self.keys[p] if i != r for w in self.rows[p, i]
            }
            for w in sorted(set(tokens)):
                if len(w) < 6:
                    continue
                addresses = self.locations[w]
                if any(a == p and i != r for a, i in addresses):
                    continue
                pages = frozenset(a for a, _ in addresses if distant(a, p))
                yield Target(k, w, pages, search.stem(w) not in others)

    def context(self, key, span):
        p, r = key
        if 0 in span:
            raise ValueError("hidden row")
        return set().union(*(self.stems.get((p, r + i), ()) for i in span))


class Index:
    def __init__(self, book, width):
        self.book = book
        self.postings = defaultdict(list)
        for k in sorted(book.rows):
            tokens = book.stems[k] if width == 1 else book.windows[book.starts[k]]
            for w in tokens:
                self.postings[w].append(k)
        self.weights = {}

    def idf(self, p):
        if p not in self.weights:
            keys = [k for k in self.book.rows if distant(k[0], p)]
            freq = Counter(w for k in keys for w in self.book.stems[k])
            self.weights[p] = {
                w: math.log((1 + len(keys)) / (1 + n)) for w, n in freq.items()
            }
        return self.weights[p]

    def search(self, key, span):
        return self.lookup(key[0], self.book.context(key, span))

    def lookup(self, p, query):
        weights = self.idf(p)
        scores = defaultdict(list)
        for w in sorted(query):
            if weights.get(w, 0) > 0:
                for k in self.postings[w]:
                    if distant(p, k[0]):
                        scores[k].append(weights[w])
        best = {}
        for (a, i), parts in scores.items():
            best[a] = min(best.get(a, (0, 0)), (-math.fsum(parts), i))
        order = sorted(best, key=lambda a: (best[a][0], a))
        return [self.book.starts[a, best[a][1]] for a in order[:8]]


def displays(book, indices, key):
    choices = {
        name + str(n): index.search(key, span)
        for name, span in OFFSETS.items()
        for n, index in indices.items()
        if name != "short" or n == 1
    }
    choices["shift"] = [book.shift(where) for where in choices[MAIN]]
    choices["near"] = book.nearby(key)
    return choices


def rank(book, target, views):
    first = page = 9
    for i, where in enumerate(views, 1):
        if where[0] in target.pages:
            page = min(page, i)
            if target.word in book.visible[where]:
                first = i
                break
    return first, page


def paired(rows, left=MAIN, right=ROW):
    totals = Counter()
    effects = defaultdict(lambda: [0, 0])
    for target, ranks in rows:
        a, b = (ranks[k][0] <= 8 for k in (left, right))
        totals[a, b] += 1
        x = effects[target.key[0]]
        x[0] += int(a) - int(b)
        x[1] += 1
    # Ratio of summed differences to summed queries, resampling whole source pages.
    units = [effects[p] for p in sorted(effects)]
    result = {
        "both": totals[True, True],
        "left_only": totals[True, False],
        "right_only": totals[False, True],
        "neither": totals[False, False],
        "pages_win_tie_loss": [
            sum((d > 0) - (d < 0) == v for d, _ in units) for v in (1, 0, -1)
        ],
    }
    if len(units) >= 10:
        rng = random.Random(121)
        values = []
        for _ in range(4000):
            sample = rng.choices(units, k=len(units))
            values.append(100 * sum(d for d, _ in sample) / sum(n for _, n in sample))
        values.sort()
        result["page_bootstrap_pp"] = [round(values[i], 2) for i in (99, 3899)]
    return result


def summarize(records, full=False):
    names = sorted(records[0][1]) if records else []
    res = {
        "n": len(records),
        "rows": len({t.key for t, _ in records}),
        "types": len({t.word for t, _ in records}),
        "pages": len({t.key[0] for t, _ in records}),
    }
    if full:
        res["visible_at_1_3_8_page_at_8"] = {
            k: [sum(r[k][0] <= n for _, r in records) for n in CUTS]
            + [sum(r[k][1] <= 8 for _, r in records)]
            for k in names
        }
        res["paired8"] = {
            f"{a}-{b}": paired(records, a, b)
            for a, b in [
                (MAIN, ROW),
                (MAIN, "shift"),
                ("wide5", MAIN),
                ("wide5", "wide1"),
            ]
        }
    else:
        res["visible8"] = {k: sum(r[k][0] <= 8 for _, r in records) for k in names}
        res["paired8"] = paired(records)
    return res


def tags(t, stops, archive):
    yield "all"
    if t.unseen_stem:
        yield "new_stem"
    if t.key in stops:
        yield "stop"
    if t.key in archive:
        item = archive[t.key]
        if t.word in words(item.ref):
            yield "archived"
            for n, label in [(0, "optical_miss"), (2, "final_miss")]:
                if t.word not in words(item.machine[n]):
                    yield label


def evaluate(book, stops, archive):
    indices = {n: Index(book, n) for n in (1, 5)}
    groups = defaultdict(list)
    views = {}
    eligibility = defaultdict(Counter)
    for t in book.targets():
        labels = list(tags(t, stops, archive))
        for label in labels:
            eligibility[label]["total"] += 1
            eligibility[label][
                "nowhere" if not t.pages else "common" if len(t.pages) > 5 else "rare"
            ] += 1
        if not 1 <= len(t.pages) <= 5:
            continue
        if t.key not in views:
            views[t.key] = displays(book, indices, t.key)
        ranks = {k: rank(book, t, seq) for k, seq in views[t.key].items()}
        for label in labels:
            groups[label].append((t, ranks))
    budget = {}
    for name in next(iter(views.values())):
        hits = [w for d in views.values() for w in d[name]]
        budget[name] = [
            len(hits),
            sum(book.occupied[k] for k in hits),
            sum(len(book.visible[k]) for k in hits),
        ]
    report = {
        "pages": len(book.keys),
        "input_rows": len(book.rows),
        "addressed_stops": [len(stops), len(stops & book.rows.keys())],
        "eligible": eligibility,
        "budgets": budget,
        "panels": {k: summarize(groups[k], k == "all") for k in eligibility},
    }
    return report, groups, views


def run(label):
    rows, stops, archive = inputs(label)
    return evaluate(Pages(rows), stops, archive)[0]


if __name__ == "__main__":
    print(json.dumps({b: run(b) for b in ("27", "29")}, sort_keys=True, indent=2))
