"""Post hoc search for an omitted or different word. No edit files, final text or editor suggestions."""

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby

import drafts74 as d


@dataclass(frozen=True)
class Gap:
    before: d.Addr
    after: d.Addr
    inside: str

    @property
    def page(self):
        return self.before[0]


def editor_runs():
    """Use only the earlier text given to the editors, in their running order."""
    directory = d.packets.DATA / "editors"
    pages = json.loads((d.packets.DATA / "edition_map.json").read_text())
    seen = set()
    for i in range(1, 5):
        rows = json.loads((directory / f"editor_n79_{i}_rows.json").read_text())
        for name, lines in groupby(rows, key=lambda x: x["name"]):
            page = pages[name]
            if page not in d.USE:
                continue
            assert page not in seen
            seen.add(page)
            fields = []
            for line in lines:
                text = line["text"]
                assert "~" not in text
                numbered = " ".join(f"{k}:{w}" for k, w in enumerate(text.split(), 1))
                fields.append(f"r{line['line']}\t{numbered}")
            for struck, run in d.segments(fields, page):
                assert not struck
                yield run
    assert seen == {n for n in d.USE if n >= 39}


def queries(run, left, right):
    """Find two visible spans. A different word may be between them."""
    for i in range(left, len(run) - right + 1):
        for skip in (0, 1):
            j = i + skip
            if j + right > len(run):
                continue
            key = (
                tuple(w for _, w in run[i - left : i][::-1]),
                tuple(w for _, w in run[j : j + right]),
            )
            yield Gap(run[i - 1][0], run[j][0], run[i][1] if skip else ""), key


def search(runs, donors, left, right):
    index = defaultdict(list)
    for dnr in donors:
        if len(dnr.left) >= left and len(dnr.right) >= right:
            index[dnr.left[:left], dnr.right[:right]].append(dnr)
    matches = defaultdict(list)
    trials = Counter()
    for run in runs:
        for gap, key in queries(run, left, right):
            trials["one" if gap.inside else "empty"] += 1
            for slot in index.get(key, ()):
                if (
                    1 <= abs(d.POS[slot.page] - d.POS[gap.page]) <= 6
                    and gap.inside != donors[slot]
                ):
                    matches[gap].append(slot)
    return trials, matches


def loc(addr):
    return ".".join(map(str, addr))


def describe(groups, donors, drafts):
    unique = d.predict(groups, donors)
    local = defaultdict(list)
    for slot, word in drafts.items():
        local[slot.page, word].append(slot.addr)
    return {
        "proposals": len(unique),
        "multiple_spellings": len(groups) - len(unique),
        "at_empty_gap": sum(not g.inside for g in unique),
        "also_struck_here": sum(bool(local[g.page, w]) for g, w in unique.items()),
        "locations": [
            {
                "before": loc(g.before),
                "after": loc(g.after),
                "donors": [loc(slot.addr) for slot in groups[g]],
                "also_struck": [loc(x) for x in local[g.page, w]],
            }
            for g, w in unique.items()
        ],
    }


def transfer_pairs():
    """Conservatively exclude a whole source/target pair for any known transfer."""
    pairs = set()
    for n, p in d.files().items():
        for line in p.with_name("rows.tsv").read_text().splitlines()[1:]:
            note = line.split("\t")[2]
            for page in re.findall(r"belonging at a mark on page (\d+)", note):
                pairs.add((n, int(page)))
    return pairs


def without_transfers(groups, pairs):
    return {
        gap: ok
        for gap, slots in groups.items()
        if (ok := [s for s in slots if (s.page, gap.page) not in pairs])
    }


def run():
    runs = list(editor_runs())
    live, drafts = d.split(d.read())
    pairs = transfer_pairs()
    result = {
        "excluded_pairs": sorted(pairs),
        "pages": len({run[0][0][0] for run in runs}),
        "tests": {},
    }
    for left, right in [(2, 2), (3, 2), (2, 3), (3, 3)]:
        trials, links = search(runs, drafts, left, right)
        _, control = search(runs, live, left, right)
        result["tests"][f"{left}+{right}"] = {
            "regions": trials,
            "after_excluding_transfer_pairs": {
                label: len(d.predict(without_transfers(groups, pairs), src))
                for label, groups, src in [
                    ("live", control, live),
                    ("draft", links, drafts),
                ]
            },
            "draft": describe(links, drafts, drafts),
            "live": describe(control, live, drafts),
        }
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
