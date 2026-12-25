"""Read only A1's own predicted formula marks. Three presentations, one row per call."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import math
import time

from PIL import Image

from marked import PORT, ALIAS, Reader, VerifyCache, decode, encoded, present, one, save_new
from qwen_look import ROW_SIZE, _thumbnail, _jpeg
from token_canvas import plan

PAGES = {
    30: "0bf281e79fab490360e8b06a915c24b39dd16d29b4e930ae6ccfd927207fb082",
    53: "0f88a97536626ea1e38d235b566560ec02588ee905c8c71db74adfabb85538fe",
    89: "e2c3410d7b64b8ebaec70cb19f585db7fd97f865648c43a27bc7159ab4db03b8",
    118: "9e177a902c3c13417ab3c88ed98c0aa5f49f2bcd88c0a45c097d5a4dc055251d",
}
ARMS = ("thumb", "large", "rotated")


def projection(source):
    out = {}
    for p, expected in PAGES.items():
        raw = (source / f"p{p:03d}.json").read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError("A1 projection changed")
        page = decode(raw)
        if not page["blind"] or p not in page["heldout"]:
            raise ValueError("Expected blind development rows")
        for r in page["lines"]:
            key = p, int(r["line"])
            if key in out:
                raise ValueError("Repeated row")
            out[key] = r["lm_text"]
    if len(out) != 87 or sum("¤" in s for s in out.values()) != 39 or sum(s.count("¤") for s in out.values()) != 52:
        raise ValueError("Unexpected coverage")
    return out


def number(text):
    first, *parts = text.split("¤")
    return dict(words=first+"".join(f" ¤{k} "+s for k, s in enumerate(parts, 1)), n=len(parts))


def render(path, big):
    if not big:
        image = _thumbnail(path, ROW_SIZE)
        cells = [max(1, math.floor(v/32 + .5)) for v in image.size]
        tokens = math.prod(cells)
        if not 8 <= tokens <= 225:
            raise ValueError("Thumbnail outside dynamic range")
    else:
        with Image.open(path) as src:
            grid = plan(src.width, src.height, 1024)
            scaled = src.convert("RGB").resize((grid.content_width, grid.content_height), Image.Resampling.LANCZOS)
        image = Image.new("RGB", (grid.width, grid.height), "white")
        image.paste(scaled, (grid.left, grid.top))
        tokens = grid.tokens
    return _jpeg(image), tokens


def rotate(keys):
    output = {}
    for p in sorted({p for p, _ in keys}):
        rows = sorted(i for page, i in keys if p == page)
        if len(set(rows)) != len(rows) or len(rows) < 2:
            raise ValueError("Cannot rotate these rows")
        for i, j in zip(rows, rows[1:]+rows[:1]):
            output[p, i] = j
    return output


def cases(source, data):
    text = projection(source)
    shifts = rotate([key for key, s in text.items() if "¤" in s])
    jobs = []
    for (p, i), wrong in shifts.items():
        q = number(text[p, i])
        for arm in ARMS:
            j = wrong if arm == "rotated" else i
            path = data / f"linecrops/p{p:03d}/l{j:02d}.jpg"
            if path.is_symlink() or path.parent.is_symlink():
                raise ValueError("Unexpected image link")
            image, tokens = render(path, arm != "thumb")
            prompt, frames = present(q, [image], "brief", None)
            prompt += ("\nThe words and all ¤ marks are automatic guesses and can be wrong. "
                       "Use ? at a mark if you cannot see a formula there.")
            record = dict(page=p, row=i, n=q["n"], arm=arm, source=j, visual_tokens=tokens,
                          digest=sha256(path.read_bytes()).hexdigest())
            jobs.append((record, prompt, frames))
    return sorted(jobs, key=lambda x: sha256(encoded(x[0])).digest())


def study(source, data, out, mode):
    start = time.monotonic()
    jobs = cases(source, data)
    if mode == "prepare":
        for arm in ARMS:
            counts = [r["visual_tokens"] for r, _, _ in jobs if r["arm"] == arm]
            print(arm, "rows", len(counts), "min", min(counts), "max", max(counts), "total", sum(counts))
        return
    client = (VerifyCache if mode == "replay" else Reader)(PORT, ALIAS, reasoning_budget=512)
    client.check()
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(lambda job: one(out, client, job), jobs))
    path = out / "frozen.json"
    if mode == "read" and not path.exists():
        save_new(path, rows)
    if decode(path.read_bytes()) != rows:
        raise ValueError("Replay mismatch")
    print(f"Verified {len(rows)} responses in {time.monotonic()-start:.1f} s")
    return rows


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("prepare", "read", "replay"))
    for name in ("source", "data", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    study(opt.source, opt.data, opt.out, opt.step)
