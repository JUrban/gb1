"""Cross-check 8g point matching against the earlier letter locators."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOC = ROOT / "annotations/letter_locate"
sys.path[:0] = [
    str(ROOT / "scripts"),
    str(ROOT / "src"),
    str(HERE.parent / "14-reread"),
    str(HERE.parent / "88-margins"),
]
import geometry  # noqa: E402
import letter_locate as ll  # noqa: E402
import loop_marks as lm  # noqa: E402
import margins88  # noqa: E402
from ink import darkness, ink_mask  # noqa: E402

READERS = ("opus", "sonnet")
PAGES = margins88.inventory()


def camera(page):
    return geometry.from_original(PAGES[page])


def ink(page):
    mask = ink_mask(darkness(camera(page)))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    return labels, stats


def point(x, y):
    return (round(x), round(y)) * 2


def location(answer, marks):
    p = ll.point(answer, marks)
    return None if p is None else point(*p[:2])


def compare(p, q, mask):
    """The stage 8e point tolerance applies only to point pairs."""
    if p is None or q is None:
        return None
    if p[:2] != p[2:] or q[:2] != q[2:]:
        raise ValueError("expected points, not intervals")
    return dict(
        default=lm.same_place(p, q, mask),
        no_mask=lm.same_place(p, q),
        zero_pad=lm.same_place(p, q, mask, pad=0),
        locator=ll.same((*p[:2], None), (*q[:2], None)),
    )


def sites():
    hand = {}
    for t in json.loads((LOC / "truth_p122_p123.json").read_text()):
        hand[t["page"], t["row"], t["blank"]] = point(t["x"], t["y"])
    rows = defaultdict(list)
    tags = set()
    for path in sorted(LOC.glob("*/marks.json")):
        if path.parent.name not in {"p122", "p123"} and not path.parent.name.startswith(
            ("h78_", "h79_", "h80_", "h81_", "h82_")
        ):
            continue
        data = json.loads(path.read_text())
        places = [
            ll.read_places(path.parent / f"places_{reader}.tsv", data)
            for reader in READERS
        ]
        for r in data:
            tag = r["tag"]
            page = int(r["page"][1:])
            if page not in PAGES or tag in tags or len(r["letters"]) != r["blanks"]:
                raise ValueError(tag)
            tags.add(tag)
            usage = [Counter(a for (t, _), a in d.items() if t == tag) for d in places]
            line = []
            for n, symbol in enumerate(r["letters"], 1):
                a, b = [d[tag, n] for d in places]
                pts = [location(ans, r["marks"]) for ans in (a, b)]
                key = r["page"], r["row"], n
                if page in (122, 123):
                    if key not in hand:
                        continue
                    target = hand.pop(key)
                else:
                    if a != b or a[0] != "mark" or any(c[a] != 1 for c in usage):
                        continue
                    target = pts[1]
                line.append((n, symbol, pts, target))
            rows[page].append((tag, line, r["blanks"]))
    if hand:
        raise ValueError("unmatched hand centre")
    return rows


def probes(line, reader, include_self):
    for i, (n, symbol, pts, target) in enumerate(line):
        if include_self:
            yield "own", n, n, pts[reader], target
        if i + 1 == len(line):
            continue
        j, _, _, q = line[i + 1]
        yield "next", n, j, pts[reader], q
        for j, next_symbol, _, q in line[i + 1 :]:
            if next_symbol == symbol:
                yield "repeat", n, j, pts[reader], q
                break


def analyze():
    counts = defaultdict(Counter)
    overview = defaultdict(Counter)
    examples = []
    for page, rows in sorted(sites().items()):
        mask = ink(page)
        hand = page in {122, 123}
        panel = str(page) if hand else "numbered"
        overview[panel]["pages"] += 1
        for tag, line, blanks in rows:
            overview[panel].update(
                rows=1, blanks=blanks, used=len(line), used_rows=int(bool(line))
            )
            for reader in range(2 if hand else 1):
                for kind, i, j, p, q in probes(line, reader, hand):
                    name = f"{panel}/{READERS[reader] if hand else 'pair'}/{kind}"
                    group = counts[name]
                    group["pairs"] += 1
                    hit = compare(p, q, mask)
                    group["missing"] += int(hit is None)
                    if hit is not None:
                        group.update({k: int(v) for k, v in hit.items()})
                        if (kind == "repeat" and hit["default"]) or (
                            kind == "own" and not all(hit.values())
                        ):
                            examples.append(
                                dict(
                                    group=name,
                                    row=tag,
                                    blanks=[i, j],
                                    points=[p[:2], q[:2]],
                                    hits=hit,
                                )
                            )
    return dict(overview=overview, counts=counts, examples=examples)


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
