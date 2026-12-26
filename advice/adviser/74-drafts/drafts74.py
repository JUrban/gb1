"""Masked cloze over numbered first-pass words. Does not read collation edits or any reference."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby
from math import prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "51-columns"))
import destinations51 as packets

# Edition sequence from public page metadata, including the loose leaves and
# two unused positions. No page texts are needed for the mapping.
ORDER = (
    *range(28, 48),
    *range(50, 56),
    108,
    *range(56, 60),
    109,
    60,
    61,
    110,
    *range(62, 73),
)
POS = {n: i for i, n in enumerate(ORDER)}
USE = set(POS) - {31, 32}
SHEETS = {29, 30}
METHODS = {
    "both3": [(1, 2), (2, 1)],
    "both2": [(1, 1)],
    "left": [(3, 0)],
    "right": [(0, 3)],
}
Addr = tuple[int, int, int]


def files():
    selection = json.loads((packets.DATA / "edition_map.json").read_text())
    paths = {}
    for path in packets.published():
        folder = path.parents[1]
        index = json.loads(folder.with_name(folder.name + "_index.json").read_text())
        (entry,) = [e for e in index if e["pid"] == path.parent.name]
        n = selection[entry["name"]]
        if n in USE:
            assert n not in paths and entry["number"] == n
            paths[n] = path
    assert set(paths) == USE
    return {n: paths[n] for n in ORDER if n in USE}


def norm(raw):
    return raw.strip(".,;:!()„“”\"'«»–—").casefold()


@dataclass(frozen=True)
class Window:
    addr: Addr
    segment: int
    offset: int
    left: tuple[str, ...]  # nearest first
    right: tuple[str, ...]
    struck: bool

    @property
    def page(self):
        return self.addr[0]

    def keys(self, method):
        for l, r in METHODS[method]:
            if len(self.left) >= l and len(self.right) >= r:
                yield self.left[:l], self.right[:r]


def segments(lines, n):
    """A punctuation-only token is transparent. A gap or non-word breaks the run."""
    run = []
    status = None
    for line in lines:
        label, text, *_ = line.rstrip("\n").split("\t", 2)
        r = int(label[1:])
        if text == "(nothing read)":
            if run:
                yield status, run
            run = []
            continue
        for k, field in enumerate(text.split(), 1):
            i, raw = field.split(":", 1)
            assert int(i) == k
            struck = raw.startswith("~~")
            assert struck == raw.endswith("~~")
            w = norm(raw.strip("~"))
            if run and (status != struck or (w and not re.fullmatch("[a-zäöü]+", w))):
                yield status, run
                run = []
            status = struck
            if re.fullmatch("[a-zäöü]+", w):
                run.append(((n, r, k), w))
    if run:
        yield status, run


def windows(groups, n):
    for j, (status, run) in enumerate(groups):
        words = [word for _, word in run]
        for i, (addr, w) in enumerate(run):
            assert addr[0] == n
            if len(w) >= 3:
                yield (
                    Window(
                        addr,
                        j,
                        i,
                        tuple(words[max(0, i - 3) : i][::-1]),
                        tuple(words[i + 1 : i + 4]),
                        status,
                    ),
                    w,
                )


def read():
    table = {}
    for n, path in files().items():
        with path.with_name("rows.tsv").open() as f:
            next(f)
            for slot, word in windows(segments(f, n), n):
                assert slot not in table
                table[slot] = word
    assert len({x.addr for x in table}) == len(table)
    return table


def match(a, b):
    return sum(1 for _ in take_equal(a, b))


def take_equal(a, b):
    for x, y in zip(a, b, strict=False):
        if x != y:
            break
        yield x


def overlaps(a, b):
    return a.page == b.page and a.segment == b.segment and abs(a.offset - b.offset) <= 6


def candidates(targets, donors, method):
    """Index only flanking words. No middle spellings or scores are available here."""
    index = defaultdict(list)
    for d in donors:
        for key in d.keys(method):
            index[key].append(d)
    edges = {}
    for q in targets:
        pool = dict.fromkeys(d for k in q.keys(method) for d in index.get(k, ()))
        eligible = {}
        for d in pool:
            if overlaps(q, d):
                continue
            length = 0
            if method != "right":
                length += match(q.left, d.left)
            if method != "left":
                length += match(q.right, d.right)
            eligible[d] = length
        if eligible:
            edges[q] = eligible
    return edges


def local(edges, shift=0, omit=()):
    """All equally strong donors in range, before checking agreement between their answers."""
    result = {}
    for q, pool in edges.items():
        if q.page in omit:
            continue
        near = {
            d: s
            for d, s in pool.items()
            if d.page not in omit
            and abs(POS[q.page] - (POS[d.page] + shift) % len(ORDER)) <= 6
        }
        if near:
            best = max(near.values())
            result[q] = [d for d, v in near.items() if v == best]
    return result


def predict(groups, donor_words):
    out = {}
    for q, slots in groups.items():
        choices = {donor_words[d] for d in slots}
        if len(choices) == 1:
            out[q] = next(iter(choices))
    return out


def exact(answers, truth):
    return {q for q, v in answers.items() if v == truth[q]}


def rotation(groups, donors, truth):
    """Expected exact count, over independent nonzero cyclic shifts within donor pages.

    A tie is correct only if every top donor supplies the masked word. For
    a given page the tied donors must all rotate by the same amount.
    """
    by_page = defaultdict(list)
    for d in donors:
        by_page[d.page].append(d)
    total = 0.0
    for q, slots in groups.items():
        parts = []
        for page, tied in groupby(
            sorted(slots, key=lambda d: d.page), key=lambda d: d.page
        ):
            seq = by_page[page]
            at = [seq.index(d) for d in tied]
            good = sum(
                all(donors[seq[(i + s) % len(seq)]] == truth[q] for i in at)
                for s in range(1, len(seq))
            )
            assert len(seq) > 1
            parts.append(good / (len(seq) - 1))
        total += prod(parts)
    return round(total, 3)


def counts(pred, truth):
    hits = exact(pred, truth)
    return {
        "answers": len(pred),
        "exact": len(hits),
        "exact_pages": len({q.page for q in hits}),
        "exact_segments": len({(q.page, q.segment) for q in hits}),
    }


def analyse(method, live, drafts):
    edges = candidates(live, drafts, method)
    picks = local(edges)
    pred = predict(picks, drafts)
    hits = exact(pred, live)
    baseline = predict(local(candidates(live, live, method)), live)
    without = predict(local(edges, omit=SHEETS), drafts)
    displaced = []
    for i in range(1, len(ORDER)):
        replay = predict(local(edges, shift=i), drafts)
        displaced.append([len(replay), len(exact(replay, live))])
    return {
        "draft": counts(pred, live),
        "ambiguous": len(picks) - len(pred),
        "live": counts(baseline, live),
        "beyond_exact_live": counts(
            {q: v for q, v in pred.items() if baseline.get(q) != live[q]}, live
        ),
        "when_live_abstains": counts(
            {q: v for q, v in pred.items() if q not in baseline}, live
        ),
        "draft_overrides_right_live": len(
            exact(baseline, live).intersection(pred) - hits
        ),
        "without_29_30": counts(without, live),
        "expected_exact_rotated_centres": rotation(picks, drafts, live),
        "page_shifts_answers_exact": [f"{a}/{h}" for a, h in displaced],
        "exact_per_page": dict(sorted(Counter(q.page for q in hits).items())),
        "exact_per_donor_segment": dict(
            sorted(
                Counter(f"{d.page}.{d.segment}" for q in hits for d in picks[q]).items()
            )
        ),
    }


def split(table):
    return [
        {q: w for q, w in table.items() if q.struck == status}
        for status in (False, True)
    ]


def run():
    live, drafts = split(read())
    return {
        "targets": len(live),
        "donors": len(drafts),
        "pages": len(USE),
        "target_pages": len({q.page for q in live}),
        "donor_pages": len({q.page for q in drafts}),
        "methods": {m: analyse(m, live, drafts) for m in METHODS},
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, sort_keys=True, indent=2))
