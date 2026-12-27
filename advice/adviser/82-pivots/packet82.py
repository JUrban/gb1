"""Build two host-side specs from the public scan, then run Alice's letter_check."""

import argparse
import json
import subprocess
import sys
from itertools import combinations
from pathlib import Path

from PIL import Image

from pivots82 import ROOT
from places82 import BINDERS, ORIGINS, TARGETS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "81-cuts"))
from signs81 import ink57  # noqa: E402

WINDOW = [64, 120, 45]
H71 = ROOT / "annotations/letter_check/p122/spec.json"


def to_page(r, u, v):
    return (ORIGINS[r][0] + u, ORIGINS[r][1] + v)


def places():
    old = json.loads(H71.read_text())
    ox, oy = old["origin"]
    for p in old["places"]:
        if p["use"] == "shown":
            yield "AB", dict(p, u=ox + p["u"], v=oy + p["v"])
    for r in TARGETS:
        for i, (u, v, j) in enumerate(TARGETS[r]):
            x, y = to_page(r, u, v)
            yield j, dict(row=r, role=chr(97 + i), u=x, v=y, use="asked")
        for i, (u, v, j, c) in enumerate(BINDERS[r]):
            x, y = to_page(r, u, v)
            yield j, dict(row=r, role=f"binder{i + 1}", u=x, v=y, use="hidden", label=c)


def overlap(group, width):
    return sum(
        abs(a["u"] - b["u"]) < width and abs(a["v"] - b["v"]) < WINDOW[1]
        for a, b in combinations(group, 2)
    )


def page():
    records = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    return ink57.from_original(next(t for t in records if t["page"] == 122))


def audit():
    items = list(places())
    group = [p for j, p in items if j != "AB"]
    print(
        "new signs",
        len(group),
        "overlapping window pairs if pooled at width 90/64",
        overlap(group, 90),
        overlap(group, 64),
    )
    print(
        "closest horizontal centers in overlapping row bands",
        min(
            abs(a["u"] - b["u"])
            for a, b in combinations(group, 2)
            if abs(a["v"] - b["v"]) < WINDOW[1]
        ),
    )
    for j in "AB":
        shown = [p for k, p in items if k == "AB"]
        query = [p for k, p in items if j == k]
        print(
            j,
            "shown",
            len(shown),
            "hidden",
            sum(p["use"] == "hidden" for p in query),
            "asked",
            sum(p["use"] == "asked" for p in query),
            "overlap touching any query",
            overlap(query + shown, 64) - overlap(shown, 64),
        )


def build(dest, judges):
    dest = dest.resolve()
    if dest.is_relative_to(ROOT) or dest.exists():
        raise ValueError("Choose an unused directory outside this checkout")
    dest.mkdir(parents=True, mode=0o700)
    im = dest / "p122.png"
    Image.fromarray(page()).save(im)
    for j in "AB":
        entries = [p for k, p in places() if j in k]
        spec = dict(
            page="p122",
            image=str(im),
            origin=[0, 0],
            classes=["x", "y"],
            window=WINDOW,
            places=entries,
        )
        src = dest / f"{j}.json"
        src.write_text(json.dumps(spec, indent=1) + "\n")
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(ROOT / "scripts/letter_check.py"),
                "build",
                str(src),
                str(dest / j),
                "--judges",
                judges,
                "--seed",
                str(820 + ord(j)),
            ],
            check=True,
        )
        for judge in judges.split(","):
            brief = dest / j / judge / "TASK.md"
            text = brief.read_text()
            start = text.index("Each stands")
            end = text.index("* `exemplars.png`")
            text = (
                text[:start]
                + (
                    "The central letter is x or y. It can be beside a comma, a bracket, an equals sign, or another letter.\n\n"
                )
                + text[end:]
            )
            text = text.replace(
                "in the middle of each picture, between the brackets",
                "in the middle of each picture",
            )
            brief.write_text(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", type=Path)
    parser.add_argument(
        "--judges", choices=("opus,sonnet", "review"), default="opus,sonnet"
    )
    args = parser.parse_args()
    audit()
    if args.build:
        build(args.build, args.judges)
