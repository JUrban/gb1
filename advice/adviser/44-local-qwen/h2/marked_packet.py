"""Reconstruct the six-page H6 task. Only marked words and cropped pixels leave this step."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import mmap
import re
import sys

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import alignfmt
from formulas import expand, fnorm, macros_of
from qwen_local import decode, save_new

TARGETS = (65, 23, 30, 41, 63, 17)
OBJECT = re.compile(rb'"(?:\\.|[^"\\])*"|[{}]')
INDEX = re.compile(rb'"pages"\s*:\s*(\[[0-9,\s]+\])')


def selected(data, targets=TARGETS):
    """Frame top-level objects, decoding only singleton blocks in one fixed development set."""
    if tuple(targets) not in (TARGETS, (30, 53, 89, 118)):
        raise ValueError("Unregistered page selection")
    depth = 0
    blocks = {}
    for match in OBJECT.finditer(data):
        char = data[match.start()]
        if char == ord("{"):
            if depth == 0:
                start = match.start()
            depth += 1
        elif char == ord("}"):
            depth -= 1
            if depth < 0:
                raise ValueError("Invalid structure")
            if depth:
                continue
            end = match.end()
            hit, = INDEX.finditer(data, start, end)
            pages = decode(hit[1])
            if not set(pages).intersection(targets):
                continue
            if len(pages) != 1 or pages[0] in blocks:
                raise ValueError("Mixed or duplicate target block")
            block = decode(data[start:end])
            if block["pages"] != pages:
                raise ValueError("Invalid block index")
            blocks[pages[0]] = block["tokens"]
    if depth or set(blocks) != set(targets):
        raise ValueError("Incomplete target selection")
    return blocks


def preamble():
    lines = []
    with (ROOT / "PB-MathLog27-30.tex").open(encoding="utf-8") as book:
        for line in book:
            if r"\begin{document}" in line:
                return macros_of("".join(lines))
            lines.append(line)
    raise ValueError("Missing TeX preamble")


def clean(tex, macros):
    """Match scripts/probe/h6_build.py without loading its unrestricted transcript."""
    s = expand(tex, macros)
    s = re.sub(r"\\(?:textstyle|displaystyle)\b", " ", s)
    s = re.sub(r"\\mbox\s*\{\s*(?:\\scriptsize)?\s*\$([^$]*)\$\s*\}", r" \1 ", s)
    for name in ("mathfrak", "mathcal"):
        s = re.sub(r"\\" + name + r"\s+([A-Za-z])", r"\\" + name + r"{\1}", s)
    s = re.sub(r"\\rightarrow\b", r"\\to", s)
    s = re.sub(r"\\hskip\s*-?[\d.]+\s*pt", " ", s)
    s = re.sub(r"\\[,;!]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def mask(tokens, macros):
    words, keys = [], []
    for t in tokens:
        if t.get("ed") or t["k"] in ("gap", "note"):
            continue
        if t["k"] == "m":
            symbols = fnorm(expand(t["t"], macros))
            if symbols:
                keys.append(clean(t["t"], macros))
                words.append(f"¤{len(keys)}")
        else:
            if "¤" in t["t"] or "$" in t["t"]:
                raise ValueError("Ambiguous surrounding word")
            words.append(t["t"])
    text = re.sub(r"\s+([,.;:!?)“])", r"\1", " ".join(words))
    return re.sub(r"([(„])\s+", r"\1", text), keys


def projection(data):
    macros = preamble()
    with (data / "transcript/pages.json").open("rb") as file:
        with mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as source:
            blocks = selected(source)
    questions, answers = [], {}
    for p in TARGETS:
        tokens = blocks[p]
        for i, record in sorted(alignfmt.load(p).items()):
            spec = record["spec"]
            if not isinstance(spec, list) or record["approx"]:
                continue
            words, keys = mask([tokens[j] for j in spec if 0 <= j < len(tokens)], macros)
            if keys:
                questions.append(dict(page=p, row=i, words=words, n=len(keys)))
                answers[p, i] = keys
    manifest = decode((ROOT / "config/h6/manifest.json").read_bytes())
    counts = {f"p{p:03d}.{i:02d}": len(keys) for (p, i), keys in answers.items()}
    halves = {str(h+1): sorted(counts)[h::2] for h in (0, 1)}
    if (len(questions) != 46 or sum(counts.values()) != 76 or
            counts != manifest["formulas_per_row"] or halves != manifest["halves"]
            or sorted(TARGETS) != manifest["targets"] or set(TARGETS) & set(manifest["guide_pool"])):
        raise ValueError("Selection differs from H6")
    return questions, answers


def crops(page, box):
    x0, y0, x1, y1 = box
    w = x1-x0
    bounds = [(x0, x1)] if w < 760 else [(x0, x0+int(w*.55)), (x0+int(w*.45), x1)]
    for u, v in bounds:
        crop = page.crop((max(0, u-12), max(0, y0-16), min(page.width, v+12), min(page.height, y1+16)))
        scale = min(2.2, 1450 / crop.width)
        shown = crop.resize(tuple(int(x*scale) for x in crop.size), Image.Resampling.LANCZOS)
        yield ImageOps.autocontrast(shown, cutoff=1)


def build(data, out):
    questions, _ = projection(data)
    boxes = decode((ROOT / "annotations/row_boxes.json").read_bytes())["pages"]
    out.mkdir(mode=0o700)
    for p in TARGETS:
        with Image.open(data / f"pages/p{p:03d}.png") as file:
            page = file.convert("L")
        rows = [q for q in questions if q["page"] == p]
        for q in rows:
            i = q["row"]
            q["sha256"] = []
            for part, shown in enumerate(crops(page, boxes[f"{p:03d}"]["rows"][i])):
                path = out / f"p{p:03d}.{i:02d}_{'ab'[part]}.png"
                shown.save(path)
                q["sha256"].append(sha256(path.read_bytes()).hexdigest())
        print(p, "rows", len(rows), "positions", sum(q["n"] for q in rows))
    save_new(out / "packet.json", questions)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--packet", type=Path, required=True)
    args = ap.parse_args()
    build(args.data, args.packet)
