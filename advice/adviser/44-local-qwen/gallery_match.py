"""Balanced visual matching using only the private four-page pilot's training gallery."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from math import log
from pathlib import Path
import re
import sys
import time

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from qwen_local import ALIAS, PORT, Ask, Server, decode, save_new

BANNED = {25, 30, 45, 53, 64, 85, 89, 91, 113, 118}
N = 128
SYS = "You are comparing Gabelsberger shorthand written by one person."
PROMPT = """The top sign is a query. Two examples are below it. One example is another handwritten
occurrence of the same word as the query. Which one? Compare stroke shapes, direction, turns,
relative lengths, and the placement of small marks. Answer left or right for the lower row."""
SCHEMA = {"type": "object", "required": ["match"], "additionalProperties": False,
          "properties": {"match": {"type": "string", "enum": ["left", "right"]}}}


def page(name):
    m = re.fullmatch(r"Hs973-212_p([0-9]{3})_l[0-9]{2}_w[0-9]{2}\.png", name)
    if not m or int(m[1]) in BANNED:
        raise ValueError("Unexpected or held-out gallery source")
    return int(m[1])


def crop(gallery, name):
    page(name)
    path = gallery / name
    if path.is_symlink() or path.parent != gallery:
        raise ValueError("Unexpected crop path")
    with Image.open(path) as im:
        if im.mode != "L" or im.height != 96:
            raise ValueError("Expected 96-high grayscale gallery crop")
        return im.copy()


def candidates(gallery):
    bank = decode((gallery / "index.json").read_bytes())
    # Reject a mixed index, including any disallowed page outside the selected pairs.
    seen = set()
    for names in bank.values():
        for name in names:
            page(name)
            if name in seen:
                raise ValueError("Duplicated crop")
            seen.add(name)
    words = []
    for word in sorted(bank, key=lambda w: sha256(w.encode()).digest()):
        names = bank[word]
        if not (word.isalpha() and len(word) >= 2 and names):
            continue
        a = names[0]
        b = next((name for name in names if page(name) != page(a)), None)
        if b:
            words.append((a, b, crop(gallery, a).width))
    return words


def pairs(gallery, count=N):
    words = candidates(gallery)
    result = []
    while words and len(result) < count:
        a, b, w = words.pop(0)
        options = [(abs(log(v / w)), i) for i, (c, d, v) in enumerate(words)
                      if 8 * max(v, w) <= 9 * min(v, w) and
                      len({page(a), page(b), page(c), page(d)}) == 4]
        if options:
            _, i = min(options)
            c, d, _ = words.pop(i)
            result.append(((a, b), (c, d)))
    if len(result) != count:
        raise ValueError("Insufficient independent spelling pairs")
    return result


def sheet(query, left, right):
    # Source bank has bright ink on black. Keep scale independent of choice order.
    scale = min(3., 440 / max(query.width, left.width, right.width))
    h = round(96 * scale)
    canvas = Image.new("L", (960, 2 * h + 96), 255)
    for im, x, y in ((query, 480, 24), (left, 240, h + 72), (right, 720, h + 72)):
        shown = ImageOps.invert(im).resize((round(im.width * scale), h), Image.Resampling.BICUBIC)
        canvas.paste(shown, (x - shown.width // 2, y))
    out = BytesIO()
    canvas.save(out, format="PNG")
    return out.getvalue()


def design(gallery, count=N):
    cases = []
    for i, pair in enumerate(pairs(gallery, count)):
        for probe in (0, 1):
            for swap in (0, 1):
                cases.append(dict(pair=i, probe=probe, swap=swap, query=pair[probe][1],
                                  left=pair[swap][0], right=pair[1-swap][0]))
    cases.sort(key=lambda c: sha256((c["query"] + "|" + c["left"]).encode()).digest())
    return cases


def prepare(gallery, dest, count=N):
    cases = design(gallery, count)
    sheets = dest / "sheets"
    sheets.mkdir(parents=True, exist_ok=False)
    for i, case in enumerate(cases):
        imgs = [crop(gallery, case[k]) for k in ("query", "left", "right")]
        data = sheet(*imgs)
        (sheets / f"{i:04d}.png").write_bytes(data)
        case["digest"] = sha256(data).hexdigest()
    save_new(dest / "private-key.json", cases)
    print(f"Prepared {len(cases)} image comparisons")


def read(dest, server, count=N):
    read_sheets(dest, server, count * 4, PROMPT, SCHEMA)


def read_sheets(dest, server, total, prompt, schema):
    """Read numbered sheets only. No access to gallery labels or the key."""
    sheets = dest / "sheets"
    names = [f"{i:04d}.png" for i in range(total)]
    if sorted(p.name for p in sheets.iterdir()) != names:
        raise ValueError("Incomplete or unexpected sheets")

    def decide(name):
        data = (sheets / name).read_bytes()
        ask = Ask(server, dest / "requests")
        response = ask(system=SYS, prompt=prompt, images=[data], schema=schema, max_tokens=48, tag=name)
        if set(response) != {"match"} or response["match"] not in schema["properties"]["match"]["enum"]:
            raise ValueError("Bad choice")
        return dict(digest=sha256(data).hexdigest(), choice=response["match"], call=ask.calls[0])

    server.check()
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        answers = list(pool.map(decide, names))
    save_new(dest / "frozen.json", answers)
    print(f"Froze {len(answers)} decisions in {time.monotonic()-start:.1f} s")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "read"))
    parser.add_argument("--out", type=Path, required=True, help="private pilot directory")
    args = parser.parse_args()
    folder = args.out / "matching"
    if args.step == "prepare":
        prepare(args.out / "gallery", folder)
    else:
        read(folder, Server(PORT, ALIAS))
