"""Construct paired 1929/30 development controls and optionally restore local crops."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / d) for d in ("13-choices", "45-retrieval", "49-agreement")]
import restore45
from compare import folds_data, score
from search49 import ROOT, keep, metadata


def costs(ref, hyp):
    table = [list(range(len(hyp) + 1))]
    for i, a in enumerate(ref):
        row = [i + 1]
        for j, b in enumerate(hyp):
            row.append(min(table[i][j] + (a != b), table[i][j + 1] + 1, row[-1] + 1))
        table.append(row)
    return table


def forced(ref, hyp):
    """Only a single diagonal edge and no deletion on any shortest path."""
    d = costs(ref, hyp)
    back = costs(ref[::-1], hyp[::-1])
    best = d[-1][-1]
    for i, a in enumerate(ref):
        suffix = back[-i - 2][::-1]
        if any(x + 1 + y == best for x, y in zip(d[i], suffix, strict=True)):
            yield None
            continue
        js = [
            j for j, b in enumerate(hyp) if d[i][j] + (a != b) + suffix[j + 1] == best
        ]
        yield js[0] if len(js) == 1 else None


def changes(ref, first, image):
    ix = list(forced(ref, first))
    for i, k in enumerate(forced(ref, image)):
        if k is None or not ref[i].isalpha():
            continue
        j = ix[i]
        if image[k] != ref[i]:
            group, other = "residual", image[k]
        elif j is not None and first[j] != ref[i]:
            group, other = "repair", first[j]
        else:
            continue
        if other.isalpha():
            yield i, group, other


def by_hash(records):
    return sorted(records, key=lambda r: sha256(r["name"].encode()).digest())


def select(left, right, five):
    """Left and right follow lexical order. The original page is already excluded."""
    if not left or not right:
        return ()
    if five and len({t["page"] for t in left + right}) < 4:
        return ()
    for a, b in product(left, right):
        banned = {a["page"], b["page"]}
        if len(banned) != 2:
            continue
        if not five:
            return a, b
        for c, d in product(by_hash(left), by_hash(right)):
            if c["page"] != d["page"] and not banned.intersection(
                (c["page"], d["page"])
            ):
                return a, b, c, d
    return ()


@dataclass(frozen=True)
class Case:
    group: str
    fold: int
    address: tuple
    pair: tuple  # reference first for scoring
    counts: tuple
    index_ok: bool
    target: str | None
    basic: tuple
    five: tuple

    @property
    def large(self):
        return costs(*self.pair)[-1][-1] > 1


def choose(query, pair, fold, bank, allowed, five):
    """Select symmetrically in spelling order. Return filenames in scoring order."""
    if not query:
        return ()
    a, b = sorted(pair)
    chosen = select(bank[fold, a], bank[fold, b], five)
    if not chosen:
        return ()
    if len({r["page"] for r in chosen} | {allowed[query]["page"]}) != len(chosen) + 1:
        raise ValueError("page reuse inside case")
    order = range(len(chosen)) if pair[0] == a else [j ^ 1 for j in range(len(chosen))]
    return tuple(chosen[j]["name"] for j in order)


def assemble():
    pg = metadata()
    records = [r for r in restore45.inventory() if keep((r["page"], r["line"]))]
    named = restore45.gallery_choice(records, restore45.EXPECTED, per_word=len(records))
    bank = defaultdict(list)
    allowed = {}
    for word, rs in named.items():
        for r in rs:
            if score.words(r["tok"]) != [word] or r["name"] in allowed:
                raise ValueError("normalization or duplicate")
            allowed[r["name"]] = r
            for f in range(3):
                if pg[r["page"]] != f:
                    bank[f, word].append(r)
    indexed = defaultdict(list)
    for r in records:
        for w in score.words(r["tok"]):
            indexed[r["page"], r["line"]].append((r["k"], w, r["name"]))
    counts = Counter(rows=0, words=0, eligible_crops=len(allowed), spellings=len(named))
    cases = []
    seen = set()
    for f, rows in folds_data():
        for raw, last, _ in rows:
            key = tuple(raw["key"])
            if not keep(key) or key[0] in restore45.EXPECTED:
                continue
            if pg[key[0]] != f or key in seen:
                raise ValueError("wrong fold or duplicate")
            seen.add(key)
            ref = score.words(raw["ref"])
            counts.update(rows=1, words=len(ref))
            ids = sorted(indexed[key])
            ok = [t[1] for t in ids] == ref
            for i, group, other in changes(
                ref, score.words(raw["first"]), score.words(last["strict"])
            ):
                pair = ref[i], other
                query = ids[i][2] if ok and ids[i][2] in allowed else None
                n = tuple(len(bank[f, w]) for w in pair)
                cases.append(
                    Case(
                        group,
                        f,
                        (*key, i),
                        pair,
                        n,
                        ok,
                        query,
                        choose(query, pair, f, bank, allowed, False),
                        choose(query, pair, f, bank, allowed, True),
                    )
                )
    if (len(seen), len(allowed)) != (518, 4176):
        raise ValueError("archive or word inventory changed")
    return cases, allowed, dict(counts)


def needed(cases):
    return sorted(
        {name for t in cases if t.basic for name in (t.target, *t.basic, *t.five)}
    )


def restore(cases, allowed, out, jobs):
    if out.resolve().is_relative_to(ROOT) or jobs < 1:
        raise ValueError("fresh private directory outside Git required")
    out.mkdir(mode=0o700, exist_ok=False)
    pages = defaultdict(list)
    for name in needed(cases):
        r = allowed[name]
        pages[r["page"]].append(r)
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pins = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    tasks = [
        (m, pins[f"{p:03d}"]["rows"], pages[p], out)
        for m in manifest
        if (p := m["page"]) in pages
    ]
    if len(tasks) != len(pages) or {m["page"] for m, *_ in tasks} != set(pages):
        raise ValueError("manifest")
    total = Counter(pages=len(tasks))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for result in pool.map(restore45.process, tasks):
            total.update(result)
    if sorted(p.name for p in out.iterdir()) != needed(cases):
        raise ValueError("incomplete restoration")
    return dict(total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    cases, allowed, counts = assemble()
    print(
        json.dumps(
            restore(cases, allowed, args.out, args.jobs), sort_keys=True, indent=2
        )
    )
