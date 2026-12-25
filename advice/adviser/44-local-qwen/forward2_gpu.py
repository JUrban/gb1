"""One fixed short prompt per page on the GPU. Never accepts CPU answers or references."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import time

from forward2 import PAGES, design, choice, require, save_new, decode
from selective1 import check_transport
from qwen_local import ALIAS, PORT, Server, Ask, encoded


class Client(choice.Client):
    def __init__(self, replay=False):
        Server.__init__(self, PORT, ALIAS, timeout=1800)
        self.replay = replay


def fingerprint(jobs, server):
    cpu = Ask(choice.Client(True), None)
    gpu = Ask(server, None)
    require(server.model == ALIAS and server.port == PORT and server.reasoning_budget == 0,
            "unexpected GPU runtime")
    keys = {}
    for p, job in jobs.items():
        require(job and job[2]["max_tokens"] == 768 and not job[2]["images"], "different request")
        for size in (768, 1536):
            params = dict(job[2], max_tokens=size)
            a = decode(cpu.body(**params))
            b = gpu.body(**params)
            require(a["model"] == choice.MODEL and encoded(dict(a, model=ALIAS)) == b, "transport differs")
            keys[f"{p}/{size}"] = sha256(b).hexdigest()
    require(len(set(keys.values())) == 2*len(jobs), "duplicate request")
    return keys


def preflight(jobs, server):
    ask = Ask(server, None)
    sizes = []
    for _, _, req in jobs.values():
        _, n, limit = ask.text_size(**dict(req, max_tokens=1536))
        require(limit == 1536 and n+limit <= 16384, "insufficient GPU slot")
        sizes.append(n)
    print("Validated", len(sizes), "calls,", sum(sizes), "prompt tokens, maximum", max(sizes))


def raw_files(out):
    files = {}
    for sub in ("requests", "failures", "pages"):
        for path in sorted((out/"forward"/sub).glob("*.json")):
            files[path.relative_to(out).as_posix()] = sha256(path.read_bytes()).hexdigest()
    return files


def run(packet, out, server, *, size=False):
    jobs = {p: design(packet, p) for p in PAGES}
    hashes = fingerprint(jobs, server)
    if size:
        return preflight(jobs, server)
    if not server.replay:
        server.check()
        resumed = bool(raw_files(out) or (out/"wall.json").exists())
    def one(p):
        job = jobs[p]
        data = choice.send(job, out, p, "forward", server, expected_model=ALIAS)
        check_transport(job, data, out/"forward", server)
        path = out/f"forward/pages/p{p:03d}.json"
        if not path.exists() and not server.replay:
            save_new(path, data)
        require(decode(path.read_bytes()) == data, "changed GPU choices")
        return data
    start = time.monotonic_ns()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(one, PAGES))
    ns = time.monotonic_ns()-start
    wall = out/"wall.json"
    if not server.replay and not wall.exists():
        save_new(wall, dict(elapsed_ns=ns, resumed=resumed, slots=2))
    files = raw_files(out)
    require(len(files) == len(PAGES)+sum(len(r["calls"])+len(r["failures"]) for r in results),
            "uncounted cache entry")
    seal = dict(files=files, bodies=hashes, timing=sha256(wall.read_bytes()).hexdigest())
    frozen = out/"frozen.json"
    if not server.replay and not frozen.exists():
        save_new(frozen, seal)
    require(decode(frozen.read_bytes()) == seal, "changed response bytes or timing")
    print("Verified", len(results), "pages,", len(files), "files", flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("size", "read", "replay"))
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    require(bool(a.out) == (a.step != "size"), "give output only on read and replay")
    run(a.packet, a.out, Client(a.step == "replay"), size=a.step == "size")
