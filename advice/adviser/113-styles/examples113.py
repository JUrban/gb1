"""Find possible letter exemplars in independent formula edits. No reference texts."""

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "111-arbiter"))
sys.path.insert(0, str(HERE.parent / "112-boundaries"))
import predict111 as p  # noqa: E402
from formulas import fnorm, plain_letters  # noqa: E402
from split112 import packets  # noqa: E402

A = ROOT / "annotations"
RESERVED = set((A / "ms1927/collation/n79_v1_names.txt").read_text().strip().split(","))
SKIP27 = {name.rsplit("_", 1)[0] for name in RESERVED}
SKIP29 = {25, 45, 64, 85, 91, 113}
GUIDE_PAGES = {11, 18, 40, 54, 67, 90}
LETTER = re.compile(r"(?:FR)?[A-Za-z]")


def excluded(name):
    if not re.fullmatch(r"IMG_\d+_[LRS]", name) or len(RESERVED) != 10:
        raise ValueError("invalid 1927 leaf or exclusion list")
    return name.rsplit("_", 1)[0] in SKIP27


@dataclass(frozen=True)
class Query:
    leaf: str
    # distinct (case-sensitive letter, immediate notation) combinations
    needs: frozenset


@dataclass(frozen=True)
class Example:
    book: str
    leaf: str
    row: int
    word: int
    pos: int
    base: str
    role: str
    fraktur: bool
    plain: tuple

    @property
    def address(self):
        return self.book, self.leaf, self.row


def role(plain, i):
    following = plain[i + 1 : i + 3]
    if (
        plain[i] == "E"
        and i
        and plain[i - 1] == "("
        and len(following) == 2
        and re.fullmatch("[a-z]", following[0])
        and following[1] == ")"
    ):
        return "binder"
    if following and following[0] == "(":
        return "head"
    if following and following[0] == "_":
        return "index"
    return "other"


def contrast(pair):
    a, b = pair
    if len(a) != len(b) or a == b:
        return frozenset()
    plain = tuple(plain_letters(a))
    if len(plain) != len(a) or plain != tuple(plain_letters(b)):
        return frozenset()
    needs = set()
    for i, (x, y) in enumerate(zip(a, b, strict=True)):
        if x != y:
            if not (LETTER.fullmatch(x) and LETTER.fullmatch(y) and x[-1] == y[-1]):
                return frozenset()
            needs.add((plain[i], role(plain, i)))
    return frozenset(needs)


def questions():
    display = {
        k: pair
        for n in (1, 2)
        for page in p.parse((p.H92 / f"opus_{n}/pages.md").read_text())
        for k, pair in page.pairs.items()
    }
    # Only the question number and the physical row of each real dispute.
    real = {
        x["id"]: (x["pg"], x["row"])
        for x in json.loads((p.H92 / "outcome.json").read_bytes())["places"]
    }
    targets = [
        Query(leaf, needs)
        for k, (leaf, _) in real.items()
        if (needs := contrast(display[k]))
    ]
    if (len(display), len(real), len(targets)) != (167, 127, 30):
        raise ValueError("H92 inventory changed")
    return targets, set(real.values())


def files27():
    first, second = packets("collation", 92), packets("formulas_second", 54)
    return {
        name: (first[name], file) for name, file in second.items() if not excluded(name)
    }


def files29():
    root = A / "gaps2930/answers"
    manifest = json.loads((root / "pages_of_readers.json").read_text())
    paths = defaultdict(dict)
    for folder, pages in manifest.items():
        kind = folder.split("/")[1][0]
        for n in pages:
            if n in SKIP29 | GUIDE_PAGES:
                continue
            if kind in paths[n]:
                raise ValueError("two packets for one reader")
            paths[n][kind] = root / folder / f"page{n:03d}.edits.tsv"
    return {str(n): (d["c"], d["f"]) for n, d in paths.items()}


def edits(file):
    marks = defaultdict(list)
    for line in file.read_text().splitlines():
        row, op, word, text, cert, _ = (v.strip() for v in line.split("\t"))
        if op == "formula" and re.fullmatch(r"r\d+", row) and word.isdigit():
            marks[int(row[1:]), int(word)].append((text, int(cert)))
    return marks


def usable(text):
    return re.fullmatch(r"\$[^$?¤◌⟨⟩]+\$", text) and not re.search(
        r"\\(?:text|mbox|rm|it|mathrm|mathit|operatorname)\b", text
    )


def examples(book, leaf, row, word, seq):
    plain = tuple(plain_letters(seq))
    if len(plain) != len(seq):
        return
    for i, t in enumerate(seq):
        if LETTER.fullmatch(t):
            yield Example(
                book,
                leaf,
                row,
                word,
                i,
                t[-1],
                role(plain, i),
                t.startswith("FR"),
                plain,
            )


def agreed(book, files, blocked, minimum=80):
    tally = Counter(leaves=len(files))
    pool = []
    for leaf, (f, g) in sorted(files.items()):
        if (book == "27" and excluded(leaf)) or (
            book == "29" and int(leaf) in SKIP29 | GUIDE_PAGES
        ):
            raise ValueError("ineligible donor")
        xs, ys = edits(f), edits(g)
        for row, word in sorted(xs.keys() & ys.keys()):
            if book == "27" and (leaf, row) in blocked:
                continue
            tally["common_marks"] += 1
            a, b = xs[row, word], ys[row, word]
            if len(a) != 1 or len(b) != 1:
                continue
            (x, c), (y, d) = a[0], b[0]
            if min(c, d) < minimum or not usable(x) or not usable(y):
                continue
            seq = fnorm(x)
            if not seq or seq != fnorm(y):
                continue
            tally["agreed"] += 1
            pool.extend(examples(book, leaf, row, word, seq))
    tally["rows_with_letters"] = len({z.address for z in pool})
    return tally, pool


def guide():
    rows = re.findall(
        r"^\* \*\*N(\d+)\*\*: (.+)$",
        (ROOT / "config/notation/notation.md").read_text(),
        re.M,
    )
    if len(rows) != 10:
        raise ValueError("notation guide changed")
    return [
        e
        for k, text in rows
        for j, raw in enumerate(re.findall(r"\$[^$]+\$", text), 1)
        if usable(raw)
        for e in examples("guide", "sheet", int(k), j, fnorm(raw))
    ]
