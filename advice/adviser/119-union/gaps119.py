"""Can apparently missing signs be in the same response, one row away?"""

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("113-styles", "117-signs")]
import examples113 as src
from formulas import fprinted
from macro117 import repair

MODES = ("strict", "printed", "plain", "expanded")


def normalize(raw, mode):
    if mode not in MODES:
        raise ValueError("unknown sign mode")
    if mode == "expanded":
        raw = repair(raw)
    seq = (fprinted if mode == "printed" else src.fnorm)(raw)
    return tuple(src.plain_letters(seq) if mode == "plain" else seq)


def cuts(longer, shorter):
    """All internal starts of a nonempty deletion. An end explanation disqualifies it."""
    d = len(longer) - len(shorter)
    if d <= 0 or not shorter or longer[d:] == shorter or longer[:-d] == shorter:
        return ()
    return tuple(
        j
        for j in range(1, len(shorter))
        if longer[:j] == shorter[:j] and longer[j + d :] == shorter[j:]
    )


def fragments(longer, shorter):
    width = len(longer) - len(shorter)
    return {j: longer[j : j + width] for j in cuts(longer, shorter)}


def alternatives(longer, width):
    """Each eligible position counted once, including positions yielding the same text."""
    for start in range(1, len(longer) - width):
        other = longer[:start] + longer[start + width :]
        spans = cuts(longer, other)
        if spans:
            yield spans


def slide(positions):
    return max(positions) - min(positions)


@dataclass
class Leaf:
    book: str
    name: str
    marks: tuple
    deletes: tuple
    links: tuple
    h92: set

    def panel(self, row):
        if self.book == "29":
            return "1929_30"
        return "1927_H92_rows" if row in self.h92 else "1927_other"


def inventory(path, minimum, mode):
    marks = {}
    deletes = set()
    links = {}
    for key, records in src.edits(path).items():
        if len(records) != 1:
            continue
        ((text, certainty),) = records
        if certainty >= minimum and src.usable(text):
            signs = normalize(text, mode)
            if signs:
                marks[key] = signs
    for line in path.read_text().splitlines():
        row, op, word, _, conf, _ = (v.strip() for v in line.split("\t"))
        if (
            op == "delete"
            and word.isdigit()
            and int(conf) >= minimum
            and re.fullmatch("r[0-9]+", row)
        ):
            deletes.add((int(row[1:]), int(word)))
    if path.name == "edits.tsv":
        for record in path.with_name("rows.tsv").read_text().splitlines():
            row, words, comment, *_ = record.split("\t")
            hit = re.fullmatch(r"word (\d+) taken as an insertion into r(\d+)", comment)
            if hit and words == f"{hit[1]}:¤" and re.fullmatch("r[0-9]+", row):
                links[int(row[1:]), int(hit[1])] = int(hit[2])
    return marks, deletes, links


def corpus(minimum=60, mode="strict"):
    real = defaultdict(set)
    for r in json.loads((src.p.H92 / "outcome.json").read_bytes())["places"]:
        real[r["pg"]].add(r["row"])
    for book, files in (("27", src.files27()), ("29", src.files29())):
        for leaf, paths in sorted(files.items()):
            if (book == "27" and src.excluded(leaf)) or (
                book == "29" and int(leaf) in src.SKIP29 | src.GUIDE_PAGES
            ):
                raise ValueError("reserved leaf")
            cols = zip(*(inventory(path, minimum, mode) for path in paths), strict=True)
            yield Leaf(book, leaf, *cols, real[leaf])


@dataclass
class Gap:
    leaf: Leaf
    target: tuple
    longer_side: int
    longer: tuple
    shorter: tuple

    @property
    def panel(self):
        return self.leaf.panel(self.target[0])

    def sites(self, distance=1, reverse=False):
        matches = []
        for key, signs in sorted(self.leaf.marks[1 - self.longer_side].items()):
            if abs(self.target[0] - key[0]) != distance:
                continue
            for start, lost in fragments(self.longer, self.shorter).items():
                if signs == (lost[::-1] if reverse else lost):
                    matches.append((key, start))
        return matches

    def deleted(self, key):
        return (
            key in self.leaf.deletes[self.longer_side]
            and key not in self.leaf.marks[self.longer_side]
        )

    def linked(self, key):
        return all(flags.get(key) == self.target[0] for flags in self.leaf.links)


def find(leaves):
    counts = defaultdict(Counter)
    gaps = []
    for leaf in leaves:
        a, b = leaf.marks
        for key in sorted(a.keys() & b.keys()):
            row, _ = key
            tally = counts[leaf.panel(row)]
            tally["paired"] += 1
            x, y = a[key], b[key]
            if x == y:
                continue
            tally["disagree"] += 1
            if len(x) == len(y):
                tally["equal_length"] += 1
                continue
            first = int(len(y) > len(x))
            lft, rgt = (y, x) if first else (x, y)
            if lft[: len(rgt)] == rgt or lft[-len(rgt) :] == rgt:
                tally["end_possible"] += 1
            elif cuts(lft, rgt):
                gaps.append(Gap(leaf, key, first, lft, rgt))
                tally["internal"] += 1
            else:
                tally["other_unequal"] += 1
    return counts, gaps


def hints(gaps):
    """Potential review only. Count all borrowers before accepting a unique donor."""
    gaps = tuple(gaps)
    borrowers = Counter()
    for g in gaps:
        for source in {k for k, _ in g.sites()}:
            borrowers[g.leaf.name, g.longer_side, source] += 1
    for g in gaps:
        hits = g.sites()
        if len(hits) != 1:
            continue
        ((key, start),) = hits
        if (
            borrowers[g.leaf.name, g.longer_side, key] == 1
            and g.deleted(key)
            and g.linked(key)
        ):
            yield g, key, start


def describe(panel, gaps):
    eligible = [g for g in gaps if g.panel == panel]
    summary = Counter()
    null = Counter()
    for g in eligible:
        w = len(g.longer) - len(g.shorter)
        at = cuts(g.longer, g.shorter)
        summary["multi_sign"] += int(w > 1)
        summary["several_cuts"] += int(len(at) > 1)
        summary["slide_ge3"] += int(slide(at) >= 3)
        summary["adjacent_match"] += int(bool(g.sites()))
        summary["unique_site_cut"] += int(len(g.sites()) == 1)
        summary["unique_plus_delete"] += int(
            len(g.sites()) == 1 and g.deleted(g.sites()[0][0])
        )
        summary["distance2_match"] += int(bool(g.sites(2)))
        summary["reversed_match"] += int(bool(g.sites(reverse=True)))
        summary["reversed_multisign_match"] += int(
            w > 1 and bool(g.sites(reverse=True))
        )
        places = list(alternatives(g.longer, w))
        if at not in places:
            raise ValueError("observed deletion not in matched baseline")
        for name, pred in [
            ("several_cuts", lambda z: len(z) > 1),
            ("slide_ge3", lambda z: slide(z) >= 3),
        ]:
            null[name] += Fraction(sum(pred(z) for z in places), len(places))
    return {
        "gaps": len(eligible),
        "leaves": len({g.leaf.name for g in eligible}),
        "events": summary,
        "expected_uniform_position": {k: round(float(v), 4) for k, v in null.items()},
        "strict_hints": sum(g.panel == panel for g, _, _ in hints(gaps)),
    }


def report():
    result = {}
    for minimum, mode in [(60, m) for m in MODES] + [(80, "strict")]:
        counts, gaps = find(corpus(minimum, mode))
        result[f"{mode}_{minimum}"] = {
            k: {"panel": v, **describe(k, gaps)} for k, v in counts.items()
        }
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
