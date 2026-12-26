"""One system sentence removed. Reader takes a fixed packet and no reference files."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import time

from forward2 import PAGES, choice, decode, design, require, save_new
from selective1 import check_transport

REMOVE = "If uncertain, keep first. "
ARM = "omit"


def edit(job, server):
    first, options, original = job
    require(original["system"].count(REMOVE) == 1, "Missing or ambiguous instruction")
    request = dict(original, system=original["system"].replace(REMOVE, ""),
                   tag=original["tag"].replace("choice/forward/", "choice/omit/"))
    ask = choice.Ask(server, None)
    digests = {}
    for limit in (768, 1536):
        prior = ask.body(**dict(original, max_tokens=limit))
        new = ask.body(**dict(request, max_tokens=limit))
        require(prior.count(REMOVE.encode()) == 1 and prior.replace(REMOVE.encode(), b"") == new,
                "Unexpected transport difference")
        digests[limit] = sha256(new).hexdigest()
    return (first, options, request), digests


def run(packet, out, server, *, size=False):
    return execute(packet, out, server, ARM, edit, size=size)


def execute(packet, out, server, arm, make_job, *, size=False, timed=False):
    """Reuse the same CPU transport and replay checks across single-prompt changes."""
    require(server.model == choice.MODEL and server.port == 18766 and server.reasoning_budget == 0,
            "Unexpected CPU configuration")
    jobs, bodies = {}, {}
    for p in PAGES:
        jobs[p], digests = make_job(design(packet, p), server)
        bodies.update({f"{p}/{limit}": digest for limit, digest in digests.items()})
    require(len(set(bodies.values())) == 2*len(jobs), "Duplicate request")
    if size:
        sizes = []
        for p, (_, _, req) in jobs.items():
            key, n, limit = choice.Ask(server, None).text_size(**dict(req, max_tokens=1536))
            require(key == bodies[f"{p}/1536"] and limit == 1536 and n+limit <= 16384, "Context overflow")
            sizes.append(n)
        print("Validated", len(sizes), "pages,", sum(len(j[0]) for j in jobs.values()), "targets,",
              sum(sizes), "prompt tokens, maximum", max(sizes))
        return
    if not server.replay:
        server.check()
    started = out/"started.json"
    if timed and not server.replay:
        resumed = started.exists() or (out/arm).exists()
        if not started.exists():
            save_new(started, dict(arm=arm))
    start = time.monotonic()
    pages = {}
    for p, job in jobs.items():
        rec = choice.send(job, out, p, arm, server)
        check_transport(job, rec, out/arm, server)
        if rec["calls"]:
            limit = (768, 1536)[len(rec["failures"])]
            require(rec["calls"][0]["sha256"] == bodies[f"{p}/{limit}"], "Different call")
        path = out/arm/f"pages/p{p:03d}.json"
        if not path.exists() and not server.replay:
            save_new(path, rec)
        require(decode(path.read_bytes()) == rec, "Changed selection")
        pages[p] = rec
    if timed and not server.replay:
        elapsed = time.monotonic()-start
        if not (out/"wall.json").exists():
            save_new(out/"wall.json", dict(resumed=resumed, seconds=elapsed))
    files = {f.relative_to(out).as_posix(): sha256(f.read_bytes()).hexdigest()
             for f in sorted((out/arm).rglob("*.json"))}
    require(len(files) == sum(1+len(r["calls"])+len(r["failures"]) for r in pages.values()),
            "Extra or missing files")
    frozen = out/"frozen.json"
    seal = dict(files=files, bodies=bodies)
    if timed:
        require(decode(started.read_bytes()) == dict(arm=arm), "Unexpected reader")
        seal["timing"] = {name: sha256((out/name).read_bytes()).hexdigest()
                          for name in ("started.json", "wall.json")}
    if not frozen.exists() and not server.replay:
        save_new(frozen, seal)
    require(decode(frozen.read_bytes()) == seal, "Changed cache or request")
    print("Verified", len(pages), "pages in", round(time.monotonic()-start, 1), "s")
    return pages


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("size", "read", "replay"))
    ap.add_argument("--packet", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    run(args.packet, args.out, choice.Client(args.step == "replay"), size=args.step == "size")
