"""Submit the same image questions once per pass in two fixed orders with one caller."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import time

import rival_read as reader
from qwen_local import Ask, decode, encoded, save_new


def rank(*ids):
    return sha256(("serial-v1/" + "/".join(map(str, ids))).encode()).digest()


def select(jobs):
    views = {}
    seen = {}
    for job in jobs:
        r, _, frames = job
        if r["condition"] == "text":
            continue
        p, i, rev = r["page"], r["row"], r["reverse"]
        if (r["condition"] != "image" or type(rev) is not bool or len(frames) != 1
                or (p, i, rev) in views):
            raise ValueError("Malformed question")
        value = (r["index"], r["digest"], frames[0])
        if seen.setdefault((p, i), value) != value:
            raise ValueError("Image or index changed between orders")
        views[p, i, rev] = job
    if len(seen) != 170 or len(views) != 340:
        raise ValueError("Expected 170 two-order contests")
    first = {}
    ranked = sorted(seen, key=lambda k: rank(*k))
    for k in ranked:
        first.setdefault(k[0], k)
    if len(first) != 16:
        raise ValueError("Unexpected page count")
    chosen = set(first.values())
    chosen.update([k for k in ranked if k not in chosen][:8])
    return {k: v for k, v in views.items() if k[:2] in chosen}


def plan(jobs):
    work = select(jobs)
    client = reader.VerifyCache(reader.PORT, reader.ALIAS, reasoning_budget=reader.BUDGET)
    ask = Ask(client, None)
    digests = {}
    for key, (_, prompt, images) in work.items():
        digests[key] = [sha256(ask.body(system=reader.SYSTEM, prompt=prompt, images=images,
                            schema=reader.SCHEMA, max_tokens=n, tag="")).hexdigest()
                        for n in (64, 256)]
    if len({v for pair in digests.values() for v in pair}) != 96:
        raise ValueError("Repeated request within a pass")
    order = [sorted(work, key=lambda k: rank(s, k[0], k[1], int(k[2]))) for s in (1, 2)]
    settings = dict(protocol="serial-v1", model=reader.ALIAS, budget=reader.BUDGET,
                    orders=[[dict(address=list(k), bodies=digests[k]) for k in keys] for keys in order])
    return settings, [[work[k] for k in keys] for keys in order]


def check(row, spec):
    k = [row["page"], row["row"], row["reverse"]]
    if k != spec["address"] or row["condition"] != "image":
        raise ValueError("Unplanned question")
    if row["call"] is None:
        if row["answer"] != "failed":
            raise ValueError("Missing reply")
        return
    n = (64, 256).index(row["ceiling"])
    if row["call"]["sha256"] != spec["bodies"][n]:
        raise ValueError("Unplanned submission")


def manifest(out):
    files = [out/"plan.json", out/"frozen.json"]
    for s in ("1", "2"):
        for name in ("requests", "failures", "retries"):
            files.extend(sorted((out/s/name).glob("*.json")))
    return {str(p.relative_to(out)): sha256(p.read_bytes()).hexdigest() for p in files}


def study(packet, out, mode):
    settings, work = plan(reader.jobs(packet, packet))
    print("Plan", sha256(encoded(settings)).hexdigest(), flush=True)
    if mode == "prepare":
        return
    live = mode == "read"
    if live:
        out.mkdir(parents=True, exist_ok=False)
        save_new(out/"plan.json", settings)
    elif mode != "replay" or decode((out/"seal.json").read_bytes()) != manifest(out):
        raise ValueError("Wrong mode or broken serial seal")
    if decode((out/"plan.json").read_bytes()) != settings:
        raise ValueError("Plan mismatch")
    client = (reader.Reader if live else reader.VerifyCache)(
        reader.PORT, reader.ALIAS, reasoning_budget=reader.BUDGET)
    client.check()
    answers, elapsed = [], []
    for s, jobs in enumerate(work, 1):
        start = time.monotonic()
        rows = []
        for job, spec in zip(jobs, settings["orders"][s-1], strict=True):
            row = reader.one(out/str(s), client, job)
            check(row, spec)
            rows.append(row)
        elapsed.append(round(time.monotonic()-start, 3))
        answers.append(rows)
    if live:
        save_new(out/"frozen.json", dict(answers=answers, elapsed=elapsed))
        save_new(out/"seal.json", manifest(out))
    frozen = decode((out/"frozen.json").read_bytes())
    if answers != frozen["answers"] or decode((out/"seal.json").read_bytes()) != manifest(out):
        raise ValueError("Serial replay mismatch")
    print("Verified", list(map(len, answers)), "original seconds", frozen["elapsed"])
    return frozen


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("prepare", "read", "replay"))
    cli.add_argument("--packet", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    study(args.packet, args.out, args.step)
