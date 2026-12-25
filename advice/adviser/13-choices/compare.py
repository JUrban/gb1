"""Evaluator only. Never put this module or its output in a reader folder."""

import argparse
import json
import sys
import tarfile
from collections import Counter
from itertools import chain
from pathlib import Path

from choices import bridge, spans

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import ref1927 as refs
import score1927 as score

refs.ROOT = str(ROOT)


def oracle(ref, slots, infix=True):
    """Minimum word edit cost over paths choosing one token sequence per slot.

    Each entry in col is the minimum cost to cover a prefix of the reference
    at the current vertex. At a join, the minimum is taken separately for
    each prefix. With free boundaries the match can end inside any arc.
    """
    col = list(range(len(ref) + 1))
    best = col[-1]
    for alternatives in slots:
        joined = []
        for tokens in alternatives:
            prev = col
            for w in tokens:
                now = [0 if infix else prev[0] + 1]
                for i, r in enumerate(ref, 1):
                    now.append(min(prev[i - 1] + (r != w), now[-1] + 1, prev[i] + 1))
                prev = now
                best = min(best, prev[-1])
            joined.append(prev)
        if not joined:
            raise ValueError("slot without a reading")
        col = list(map(min, zip(*joined)))
    return best if infix else col[-1]


def analyse(ref, rows, infix=True):
    opts, smaller = [], []
    filled = []
    measurements = Counter(n=len(ref), rows=len(rows), fills=0, gaps=0)
    for left, right in rows:
        a, b = score.words(left), score.words(right)
        opts.append((a, b))
        smaller.extend(spans(a, b))
        f, k, g = bridge(left, right, score.words)
        filled.extend(f)
        measurements.update(fills=k, gaps=g)

    def cost(hyp):
        return score.infix(ref, hyp)[0] if infix else oracle(ref, [(hyp,)], False)

    l, r = (cost(list(chain.from_iterable(pair[i] for pair in opts))) for i in [0, 1])
    whole = oracle(ref, opts, infix)
    parts = oracle(ref, smaller, infix)
    if not 0 <= parts <= whole <= min(l, r):
        raise AssertionError("lost a complete path")
    measurements.update(
        primary=l, donor=r, bridged=cost(filled), row_min=whole, span_min=parts
    )
    return measurements


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def manifest(path):
    pages = [m["name"] for m in load(path / "pages.json")]
    if len(set(pages)) != len(pages):
        raise ValueError(f"{path}: duplicate page name")
    return set(pages)


def read(path, sub, name):
    lines = load(path / sub / (name + ".json"))["lines"]
    ids = [int(x["line"]) for x in lines]
    if ids != sorted(set(ids)) or not ids:
        raise ValueError(f"{path}: empty, duplicate or unordered rows on {name}")
    return {i: score.row_text(x) for i, x in zip(ids, lines)}


def live(left, right, lo, hi, sub, other):
    # This mode is for complete shared windows only. No imputed missing pages.
    mapping = load(ROOT / "annotations/ms1927/mapping.json")["pages"]
    by = {}
    for name, p in mapping.items():
        if p is not None:
            by.setdefault(p, []).append(name)
    m1, m2 = manifest(left), manifest(right)
    blocks = refs.pages()
    for i, b in enumerate(blocks):
        p = b["page"]
        ref = score.words(b["text"])
        if not lo <= p <= hi or len(ref) < 30:
            continue
        end = blocks[i + 1]["page"] if i + 1 < len(blocks) else p + 2
        rows = []
        for page in range(p, end):
            names = by.get(page, [])
            if len(names) != 1 or names[0] not in m1 or names[0] not in m2:
                raise ValueError(
                    f"need exactly one common mapped image of page {page} for block {p}"
                )
            name = names[0]
            a, brows = read(left, sub, name), read(right, other, name)
            if a.keys() != brows.keys():
                raise ValueError(
                    f"{name} unpaired rows {sorted(a.keys() ^ brows.keys())}"
                )
            rows.extend((s, brows[i]) for i, s in a.items())
        yield p, analyse(ref, rows)


def folds_data():
    """Global row costs on archived 1929/30 development data only."""
    reserved = set(load(ROOT / "config/folds.json")["test_pages_excluded"])
    with (
        tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as arc,
        tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as look,
    ):
        for i in range(3):
            records = json.load(arc.extractfile(f"a1_lmb/score_opus_f{i}.json"))["rows"]
            after = json.load(look.extractfile(f"score_look_opus_f{i}.json"))["rows"]
            if i < 2:
                second = json.load(arc.extractfile(f"a1_lmb/score_sonnet_f{i}.json"))[
                    "rows"
                ]
            else:
                second = records
            rows = []
            for r, l, s in zip(records, after, second, strict=True):
                if r["key"][0] in reserved or any(
                    r[k] != l[k] or r[k] != s[k] for k in ("key", "ref", "first")
                ):
                    raise ValueError("unpaired or reserved test row")
                rows.append((r, l, s))
            yield i, rows


def archive():
    for i, rows in folds_data():
        measures = {}
        for r, l, s in rows:
            pairs = {
                "text_vs_first": (r["strict"], r["first"]),
                "text_vs_best": (r["strict"], r["best"]),
                "look_vs_text": (l["strict"], r["strict"]),
                "look_vs_best": (l["strict"], l["best"]),
            }
            if i < 2:
                pairs["text_vs_sonnet"] = (r["strict"], s["strict"])
            ref = score.words(r["ref"])
            for key, pair in pairs.items():
                measures.setdefault(key, Counter()).update(
                    analyse(ref, [pair], infix=False)
                )
        yield i, measures


def archive_summary():
    folds = dict(archive())
    total = {}
    for m in folds.values():
        for key, v in m.items():
            total.setdefault(key, Counter()).update(v)
    return {"total": total, "folds": folds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--archive", action="store_true")
    source.add_argument("--live", nargs=2, type=Path, metavar=("PRIMARY", "DONOR"))
    parser.add_argument("--blocks", default="1-4")
    parser.add_argument("--sub", default="readings")
    parser.add_argument("--donor-sub", default="readings")
    args = parser.parse_args()
    if args.archive:
        print(json.dumps(archive_summary(), indent=2))
        return
    else:
        lo, hi = map(int, args.blocks.split("-"))
        results = dict(live(*args.live, lo, hi, args.sub, args.donor_sub))
    if not results:
        parser.error("no complete eligible blocks")
    total = Counter()
    for result in results.values():
        total.update(result)
    print(json.dumps({**results, "total": total}, indent=2))


if __name__ == "__main__":
    main()
