"""Blind correct-image replication and matched same-page rotation."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import time

import rival_read as reader
from qwen_local import decode, encoded, save_new

ARMS = ("image", "rotated")


def rotate(keys):
    pages = defaultdict(list)
    for p, i in keys:
        pages[p].append(i)
    mapping = {}
    for p, items in pages.items():
        rows = sorted(items)
        n = len(rows)
        if n < 2 or len(set(rows)) != n:
            raise ValueError("Cannot rotate these images")
        for j, i in enumerate(rows):
            mapping[p, i] = rows[(j+n//2) % n]
    return mapping


def paired(jobs):
    views = {}
    questions = {}
    for record, prompt, frames in jobs:
        if record["condition"] == "text":
            continue
        if record["condition"] != "image" or len(frames) != 1 or type(record["reverse"]) is not bool:
            raise ValueError("Expected one image")
        p, i = record["page"], record["row"]
        k = (p, i, record["reverse"])
        info = record["digest"], record["visual_tokens"], frames[0]
        if k in questions or views.setdefault((p, i), info) != info:
            raise ValueError("Inconsistent original order pair")
        questions[k] = (record, prompt)
    if not views or len(questions) != 2 * len(views) or len({v[0] for v in views.values()}) != len(views):
        raise ValueError("Incomplete orders or duplicated source image")
    if len({sha256(v[2]).digest() for v in views.values()}) != len(views):
        raise ValueError("Duplicate rendered image")
    mapping = rotate(views)
    tasks = []
    for (p, i, _), (record, prompt) in questions.items():
        for arm, source in zip(ARMS, (i, mapping[p, i]), strict=True):
            digest, tokens, frame = views[p, source]
            local = dict(record, condition=arm, source=source, digest=digest, visual_tokens=tokens)
            tasks.append((local, prompt, [frame]))
    return sorted(tasks, key=lambda x: sha256(encoded(x[0])).digest())


def study(packet, out, mode):
    start = time.monotonic()
    work = paired(reader.jobs(packet, packet))
    if len(work) != 680:
        raise ValueError("Wrong number of control jobs")
    distances = Counter(abs(r["source"] - r["row"]) for r, _, _ in work
                        if r["condition"] == "rotated" and not r["reverse"])
    print("Paired jobs", len(work), "row separations", sorted(distances.items()), flush=True)
    if mode == "prepare":
        return
    config = dict(model=reader.ALIAS, budget=reader.BUDGET, protocol="half-rotation-v1",
                  jobs=sha256(encoded([r for r, _, _ in work])).hexdigest())
    settings = out / "control.json"
    if mode == "read" and not settings.exists():
        if out.exists() and any(out.iterdir()):
            raise ValueError("A fresh control cache is required")
        save_new(settings, config)
    if decode(settings.read_bytes()) != config:
        raise ValueError("Control settings mismatch")
    client = (reader.VerifyCache if mode == "replay" else reader.Reader)(
        reader.PORT, reader.ALIAS, reasoning_budget=reader.BUDGET)
    client.check()
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(lambda job: reader.one(out, client, job), work))
    path = out / "frozen.json"
    if mode == "read" and not path.exists():
        save_new(path, rows)
    if decode(path.read_bytes()) != rows:
        raise ValueError("Control replay mismatch")
    print(f"Verified {len(rows)} responses in {time.monotonic()-start:.1f} s")
    return rows


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("prepare", "read", "replay"))
    ap.add_argument("--packet", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    opt = ap.parse_args()
    study(opt.packet, opt.out, opt.step)
