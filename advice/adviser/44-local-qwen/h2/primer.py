"""Interleaved notation guide experiment. No target annotation access in this reader."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import time

from PIL import Image, ImageDraw

from read import (ALIAS, PORT, PAGES, SCHEMA, SYSTEM, Ask, Reader, Truncated,
                  decode, image, names, presentation, restore, save_new)
from qwen_local import encoded, VerifyCache
from evaluate import references, ROOT
from symbols import tokens

TRAIN = (49, 78)
TARGET = (40, 73, 86, 110, 111)
ARMS = ("text", "illustrated")


def select(bank):
    if any(p not in TRAIN for p, _ in bank):
        raise ValueError("Guide must use only the two training pages")
    keys = []
    for p in TRAIN:
        sizes = [(sum(len(tokens(s)) for s in expr), k)
                 for k, (_, conf, expr, clean) in bank.items()
                 if k[0] == p and conf == "H" and expr and clean]
        if not sizes:
            raise ValueError("No suitable example")
        keys += [min(sizes)[1], min(sizes, key=lambda x: (-x[0], x[1]))[1]]
    negatives = sorted(k for k, (kind, conf, expr, _) in bank.items()
                       if kind == "S" and conf == "H" and not expr)
    keys += negatives[:1]
    return list(dict.fromkeys(keys))


def guide(data):
    bank = references(ROOT / "annotations/formulas", TRAIN)
    keys = select(bank)
    sheet = Image.new("RGB", (1320, len(keys)*210), "white")
    pen = ImageDraw.Draw(sheet)
    labels = []
    for j, k in enumerate(keys):
        raw = image(data, *k)
        with Image.open(BytesIO(raw)) as im:
            ratio = min(2, 1230 / im.width, 200 / im.height)
            display = im.resize((round(im.width*ratio), round(im.height*ratio)), Image.Resampling.BICUBIC)
        y = 210*j + 105
        sheet.paste(display, (74, y - display.height//2))
        pen.text((16, y-18), str(j+1), fill="black", font_size=32)
        values = bank[k][2]
        if any("@" in s for s in values):
            raise ValueError("Ambiguous transport")
        labels.append([s.replace(chr(92), "@") for s in values])
    buf = BytesIO()
    sheet.save(buf, format="PNG")
    return keys, labels, buf.getvalue()


def cases():
    if set(TRAIN) & set(TARGET) or set(TRAIN + TARGET) != set(PAGES):
        raise ValueError("Overlapping split")
    return sorted(((p, i, a) for p, i in names() if p in TARGET for a in ARMS),
                  key=lambda k: sha256(encoded(k)).digest())


def present(raw, labels, sheet, arm):
    if arm not in ARMS:
        raise ValueError("Unknown presentation")
    prompt, target = presentation(raw, "large")
    examples = "\n".join(f"{j}. {encoded(row).decode()}" for j, row in enumerate(labels, 1))
    prompt += ("\nThe LAST image alone is the target. An earlier image, if present, is a numbered "
               "guide to the handwriting of this writer. These are sample outputs for OTHER rows. "
               "Follow their notation, including letter styles. Never transcribe the examples. "
               "If the target contains only shorthand or no mathematical writing, return an empty list.\n"
               + examples + "\nNow transcribe only the last image.")
    return prompt, ([sheet, target] if arm == "illustrated" else [target])


def one(base, case, raw, labels, sheet, client):
    p, i, arm = case
    prompt, images = present(raw, labels, sheet, arm)
    ident = sha256(encoded([case, prompt, [sha256(x).hexdigest() for x in images]])).hexdigest()
    marker = base / f"retries/{ident}.json"
    failure = base / f"failures/{ident}.json"
    record = dict(page=p, row=i, arm=arm, key=ident, digest=sha256(raw).hexdigest())
    ask = Ask(client, base / "requests")
    if marker.is_file() and decode(marker.read_bytes()) != {"retry": ident}:
        raise ValueError("Bad retry record")
    if not failure.exists():
        for ceiling in (1024, 2048):
            if ceiling == 1024 and marker.exists():
                continue
            try:
                ans = ask(system=SYSTEM, prompt=prompt, images=images, schema=SCHEMA,
                          max_tokens=ceiling, tag=f"guide/{arm}/{p:03d}/{i:02d}")
            except Truncated:
                if isinstance(client, VerifyCache):
                    raise
                if ceiling == 1024:
                    save_new(marker, {"retry": ident})
                else:
                    save_new(failure, {"failed": ident})
                continue
            if (not isinstance(ans, dict) or set(ans) != {"expressions"}
                    or not isinstance(ans["expressions"], list)
                    or not all(isinstance(s, str) for s in ans["expressions"])):
                raise ValueError("Malformed guide response")
            return dict(record, call=ask.calls[0], expressions=restore(ans["expressions"], "large"))
    if not marker.is_file() or decode(failure.read_bytes()) != {"failed": ident}:
        raise ValueError("Incomplete failure record")
    return dict(record, call=None, expressions=[], failure="truncated_twice")


def study(data, dest, mode):
    start = time.monotonic()
    keys, labels, sheet = guide(data)
    if mode == "prepare":
        dest.mkdir()
        (dest / "sheet.png").write_bytes(sheet)
        save_new(dest / "examples.json", dict(keys=keys, labels=labels))
        print("Guide examples", keys, "image bytes", len(sheet))
    if ((dest / "sheet.png").read_bytes() != sheet or
            decode((dest / "examples.json").read_bytes()) != dict(keys=[list(k) for k in keys], labels=labels)):
        raise ValueError("Changed guide")
    jobs = cases()
    if len(jobs) != 234 or len(set(jobs)) != 234:
        raise ValueError("Unexpected job list")
    if mode == "prepare":
        for p, i, arm in jobs:
            present(image(data, p, i), labels, sheet, arm)
        print("Preflight", len(jobs))
        return
    client = (VerifyCache if mode == "replay" else Reader)(PORT, ALIAS)
    client.check()

    def run(case):
        return one(dest, case, image(data, *case[:2]), labels, sheet, client)

    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(run, jobs))
    path = dest / "frozen.json"
    if mode == "read" and not path.exists():
        save_new(path, rows)
    if decode(path.read_bytes()) != rows:
        raise ValueError("Different replay")
    print(f"Verified {len(rows)} responses in {time.monotonic()-start:.1f} s")
    return rows


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "read", "replay"))
    for name in ("data", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    opt = parser.parse_args()
    study(opt.data, opt.out, opt.step)
