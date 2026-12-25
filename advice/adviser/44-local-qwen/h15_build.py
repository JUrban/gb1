"""Recreate the H15 planted development panels. The reader receives only packet/."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
import io
import mmap
from pathlib import Path
import re
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(Path(__file__).parent / "h2")]
from marked_packet import OBJECT, INDEX
from ms1927 import letters
from qwen_local import decode, save_new
import alignfmt

EXCLUDED = {25, 45, 64, 85, 91, 113}
ALLOWED = set(range(1, 126)) - EXCLUDED
GENERATOR = "ce3a391973a85529a9c2a50b247c8a06060a6f3bd8c7256a92e5303ace1f2411"


def development(data):
    """Frame the block index first. Never decode a block containing a reserved page."""
    blocks = {}
    depth = 0
    for m in OBJECT.finditer(data):
        c = data[m.start()]
        if c == 123:
            if depth == 0:
                start = m.start()
            depth += 1
        elif c == 125:
            if depth <= 0:
                raise ValueError("Block boundary")
            depth -= 1
            if depth:
                continue
            end = m.end()
            hit, = INDEX.finditer(data, start, end)
            pages = decode(hit[1])
            if not ALLOWED.issuperset(pages):
                if ALLOWED.intersection(pages):
                    raise ValueError("Mixed block")
                continue
            block = decode(data[start:end])
            if not pages or pages != block["pages"]:
                raise ValueError("Block index")
            for p in pages:
                if type(p) is not int or p in blocks:
                    raise ValueError("Page index")
                blocks[p] = block
    if depth or set(blocks) != ALLOWED:
        raise ValueError("Development coverage")
    return blocks


def stage(root, data):
    if (letters.TEST != EXCLUDED or
            sha256(Path(letters.__file__).read_bytes()).hexdigest() != GENERATOR):
        raise ValueError("Use the H15 generator at 0e96f49")
    with (data / "transcript/pages.json").open("rb") as f:
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as source:
            blocks = development(source)
    tex = "PB-MathLog27-30.tex"
    with (ROOT / tex).open(encoding="utf-8") as src, (root / tex).open("x", encoding="utf-8") as dst:
        for line in src:
            if r"\begin{document}" in line:
                break
            dst.write(line)
        else:
            raise ValueError("Preamble missing")
    (root / "annotations").mkdir()
    (root / "annotations/row_boxes.json").symlink_to(ROOT / "annotations/row_boxes.json")
    (root / "data/pages").mkdir(parents=True)
    for p in sorted(ALLOWED):
        name = f"p{p:03}.png"
        (root / "data/pages" / name).symlink_to(data.resolve() / "pages" / name)
    return blocks


def image(src, packet):
    raw = src.read_bytes()
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Image format")
    digest = sha256(raw).hexdigest()
    f = packet / (digest + ".png")
    if f.exists():
        if f.read_bytes() != raw:
            raise ValueError("Image mismatch")
    else:
        with f.open("xb") as out:
            out.write(raw)
    return digest


def question(path, packet):
    text = (path / "question.md").read_text(encoding="utf-8")
    refs = (path / "refs.md").read_text(encoding="utf-8")
    a, b = re.findall(r"^\* \*\*[AB]\*\* = \x60([^\x60]+)\x60$", text, flags=re.M)
    if a == b or [a, b] != re.findall(r"^## Candidate [AB] = \x60([^\x60]+)\x60$", refs, flags=re.M):
        raise ValueError("Candidates")
    examples = [[], []]
    for lab, num, row in re.findall(r"^\* \*\*([ab])(\d+)\*\*: (.+)$", refs, flags=re.M):
        ex = examples[int(lab == "b")]
        if int(num) != len(ex)+1 or "⟦" not in row:
            raise ValueError("Example label")
        ex.append(dict(text=row, image=image(path / "refs" / f"{lab}{num}.png", packet)))
    if sum(map(len, examples)) != len(list((path / "refs").glob("*.png"))):
        raise ValueError("Missing example")
    rows = []
    pattern = r"^\* \*\*x(\d+)\*\* \((one image|two halves); (\d+) places?\): (.+)$"
    for num, form, n, row in re.findall(pattern, text, flags=re.M):
        if num != f"{len(rows)+1:02}" or int(n) == 0 or int(n) != row.count("☐"):
            raise ValueError("Row label or blank count")
        suffix = "a" if form == "one image" else "ab"
        images = [image(path / "rows" / f"x{num}_{s}.png", packet) for s in suffix]
        rows.append(dict(text=row, places=int(n), images=images))
    if len(rows) < 2 or sum(len(r["images"]) for r in rows) != len(list((path / "rows").glob("*.png"))):
        raise ValueError("Missing target")
    return dict(candidates=[a, b], examples=examples, rows=rows)


def build(data, out):
    packet, private = out / "packet", out / "private"
    out.mkdir()
    packet.mkdir()
    private.mkdir()
    plans = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        blocks = stage(root, data)
        for plan, size in (("original", 8), ("single", 4)):
            folder = private / plan
            args = [str(folder), str(private / (plan + ".json"))]
            if plan == "single":
                args.append("--one-sided")
            with (patch.object(letters, "HERE", str(root)), patch.object(alignfmt, "block_of", blocks.__getitem__),
                  patch.object(alignfmt, "blocks", side_effect=AssertionError), redirect_stdout(io.StringIO())):
                letters.cmd_planted(args)
            plans[plan] = [question(folder / f"j{i%3+1}" / f"q{i+1}", packet) for i in range(size)]
            print(plan, size, "questions,", sum(len(q["rows"]) for q in plans[plan]), "rows")
    save_new(packet / "questions.json", plans)
    print("Packet", sha256((packet / "questions.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    build(**vars(p.parse_args()))
