"""One three-level cue per printed gallery heading. No query outline or reference answers."""
from argparse import ArgumentParser
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from h19_packet import REV, SHEETS, digest, git, require, resources

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CATEGORIES = ("absent", "related", "exact")


def label(side, word, kind):
    require(kind in CATEGORIES and side in ("A", "B"), "Invalid heading")
    if kind == "absent":
        end = "(no labelled outline of this word or of words like it)"
    else:
        how = "same word" if kind == "exact" else "words that begin or end alike"
        end = f"outlines of this hand from other pages ({how}):"
    return f'{side}: "{word}"   {end}'


def classify(band, side, word):
    differences = []
    for kind in CATEGORIES:
        expected = Image.new("L", band.size, 255)
        ImageDraw.Draw(expected).text((6, 0), label(side, word, kind), fill=0, font=ImageFont.truetype(FONT, 22))
        differences.append(sum(abs(x-y) for x, y in zip(expected.tobytes(), band.tobytes(), strict=True)))
    best, second = sorted(differences)[:2]
    require(second > 0 and best == 0, "Ambiguous heading pixels")
    return CATEGORIES[differences.index(best)], best, second


def cue(a, b):
    x, y = CATEGORIES.index(a), CATEGORIES.index(b)
    return "A" if x > y else "B" if x < y else "tie"


def headings(image, words):
    w, h = image.size
    margin = image.crop((0, 0, 20, h)).tobytes()
    active = [y for y in range(h) if min(margin[20*y:20*y+20]) < 255]
    require(active and 12 <= active[0] < 26, "First header")
    after = [y for y in active if y >= 46]
    require(after, "Second header")
    b = 12 + after[0]-active[0]
    require(84 <= b <= h-92 and after[-1] < b+34, "Header bounds")
    return [classify(image.crop((0, y, w, y+34)), side, word)
            for y, side, word in zip((12, b), "AB", words, strict=True)]


def prepare(out):
    rows = {}
    diagnostics = []
    for name, pair in resources().items():
        path = name.replace("/items/", "/gallery/")
        raw = git("show", REV+":"+SHEETS+"/"+path)
        with Image.open(BytesIO(raw)) as image:
            left, right = headings(image, pair)
        diagnostics.extend((left, right))
        rows[name] = dict(A=left[0], B=right[0], pick=cue(left[0], right[0]), gallery=digest(raw))
    result = (json.dumps(rows, indent=2, sort_keys=True)+"\n").encode()
    with out.open("xb") as f:
        f.write(result)
    print("Items", len(rows), "heading types", dict(Counter(x[0] for x in diagnostics)))
    print("Exact pixel matches", sum(x[1] == 0 for x in diagnostics), "largest distance ratio",
          max(x[1]/x[2] for x in diagnostics))
    print("Roster", digest(result))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    prepare(p.parse_args().out)
