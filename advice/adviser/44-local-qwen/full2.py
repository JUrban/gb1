"""Fresh strict GPU correction of the fold 2 input packet, without short replies or keys."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import time

from forward2 import PAGES, design
from selective1_full import ALIAS, PORT, Ask, Client, decode, group, require, save_new, text_groups


def jobs(packet, server):
    require(server.model == ALIAS and server.port == PORT and server.reasoning_budget == 2048,
            "Unexpected full reader")
    instruction = (packet/"INSTRUCTIONS.md").read_text(encoding="utf-8")
    reader = Ask(server, None)
    work, bodies = {}, {}
    for p in PAGES:
        first, _, _ = design(packet, p)
        raw = (packet/f"pages/p{p:03d}.txt").read_bytes()
        groups = list(text_groups(raw.decode(), instruction, p))
        require([item for target, _ in groups for item in target.items()] == list(first.items()),
                "Full and short targets differ")
        work[p] = sha256(raw).hexdigest(), groups
        for _, req in groups:
            require(req["max_tokens"] == 2600 and not req["images"], "Unexpected settings")
            for limit in (2600, 4096):
                digest = sha256(reader.body(**dict(req, max_tokens=limit))).hexdigest()
                label = req["tag"]+"/"+str(limit)
                require(label not in bodies, "Duplicate tag")
                bodies[label] = digest
    require(len(set(bodies.values())) == len(bodies), "Duplicate request")
    return work, bodies


def preflight(work, bodies, server):
    ask = Ask(server, None)
    sizes, n = [], 0
    for _, groups in work.values():
        for target, req in groups:
            digest, count, limit = ask.text_size(**dict(req, max_tokens=4096))
            require(digest == bodies[req["tag"]+"/4096"] and limit == 6144 and count+limit <= 16384,
                    "Unexpected request or insufficient slot")
            sizes.append(count)
            n += len(target)
    print("Validated", len(work), "pages,", n, "targets,", len(sizes), "calls,",
          sum(sizes), "prompt tokens, maximum", max(sizes))


def raw_files(out):
    return {f.relative_to(out).as_posix(): sha256(f.read_bytes()).hexdigest()
            for sub in ("requests", "failed", "pages")
            for f in sorted((out/sub).glob("*.json"))}


def run(packet, out, server, *, size=False):
    work, bodies = jobs(packet, server)
    if size:
        return preflight(work, bodies, server)
    wall = out/"wall.json"
    frozen = out/"frozen.json"
    if not server.replay:
        require(not frozen.exists(), "Use replay on a frozen reader")
        server.check()
        resumed = bool(raw_files(out) or wall.exists())

    def page(p):
        source, groups = work[p]
        rows, calls = {}, []
        for target, req in groups:
            changes, info = group(out, server, target, req)
            for attempt, limit in zip(info["attempts"], (2600, 4096)):
                require(attempt["sha256"] == bodies[req["tag"]+"/"+str(limit)], "Unexpected request")
            rows.update(changes)
            calls.append(info)
        record = dict(page=p, source=source, calls=calls, rows=rows)
        path = out/f"pages/p{p:03d}.json"
        if not server.replay and not path.exists():
            save_new(path, record)
        require(decode(path.read_bytes()) == record, "Changed full page")
        return record

    start = time.monotonic_ns()
    with ThreadPoolExecutor(max_workers=2) as pool:
        pages = dict(zip(work, pool.map(page, work), strict=True))
    elapsed = time.monotonic_ns()-start
    if not server.replay and not wall.exists():
        save_new(wall, dict(elapsed_ns=elapsed, resumed=resumed, slots=2))
    files = raw_files(out)
    expected = len(pages)+sum(len(c["attempts"]) for r in pages.values() for c in r["calls"])
    require(len(files) == expected, "Extra or missing file")
    seal = dict(files=files, bodies=bodies, timing=sha256(wall.read_bytes()).hexdigest())
    if not server.replay:
        save_new(frozen, seal)
    require(decode(frozen.read_bytes()) == seal, "Different raw files or timing")
    print("Verified", len(pages), "pages,", len(files), "files")
    return pages


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("size", "read", "replay"))
    ap.add_argument("--packet", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    run(args.packet, args.out, Client(args.step == "replay"), size=args.step == "size")
