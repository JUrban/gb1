"""Full-page strict comparator on blind fold 1. No input from either short reader."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import time

from choice import Client as ShortClient, Failed, ROOT, require
from qwen_local import ALIAS, PORT, Ask, Server, decode, save_new
from qwen_text import checked, text_groups
from selective1 import PAGES


class Client(ShortClient):
    """Same handling of truncation and malformed JSON as the short reader, GPU transport."""
    def __init__(self, replay=False):
        Server.__init__(self, PORT, ALIAS, timeout=1800, reasoning_budget=2048)
        self.replay = replay


def design(packet, page):
    require(page in PAGES and not (packet/"continuations").exists(), "unexpected packet")
    instructions = (packet/"INSTRUCTIONS.md").read_bytes()
    require(instructions == (ROOT/"config/corrector.md").read_bytes(), "changed instructions")
    text = (packet/f"pages/p{page:03d}.txt").read_bytes()
    return sha256(text).hexdigest(), list(text_groups(text.decode(), instructions.decode(), page))


def preflight(packet, server):
    ask = Ask(server, None)
    sizes = []
    for p in PAGES:
        for _, req in design(packet, p)[1]:
            _, n, limit = ask.text_size(**dict(req, max_tokens=4096))
            require(limit == 6144 and n+limit <= 16384, "insufficient context for retry")
            sizes.append(n)
    print("Validated", len(sizes), "calls,", sum(sizes), "prompt tokens, maximum", max(sizes))


def group(out, server, target, req):
    ask = Ask(server, out/"requests")
    attempts = []
    edits = {}
    for limit in (req["max_tokens"], 4096):
        params = dict(req, max_tokens=limit)
        key = sha256(ask.body(**params)).hexdigest()
        marker = out/f"failed/{key}.json"
        if marker.exists():
            fail = decode(marker.read_bytes())
        else:
            try:
                reply = ask(**params)
            except Failed as exc:
                fail = dict(sha256=key, reason=exc.reason, usage=exc.usage)
                save_new(marker, fail)
            else:
                call, = ask.calls
                require(call["sha256"] == key and call["model"] == ALIAS and call["images"] == 0,
                        "wrong full response")
                attempts.append(call)
                try:
                    edits = checked(reply, target, preserve_spacing=True)
                    status = "read"
                except ValueError:
                    status = "validation"
                break
        require(fail["sha256"] == key and fail["reason"] in ("length", "invalid") and
                not (out/f"requests/{key}.json").exists(), "inconsistent failure marker")
        attempts.append(fail)
        status = fail["reason"]
        if status != "length":
            break
    require(all(all(type(a["usage"][f]) is int and a["usage"][f] >= 0
                    for f in ("completion_tokens", "prompt_tokens")) for a in attempts), "missing token cost")
    info = dict(targets=[int(k) for k in target], tag=req["tag"], attempts=attempts, status=status)
    return edits, info


def read(packet, out, p, server):
    source, groups = design(packet, p)
    answers, calls = {}, []
    for target, req in groups:
        changes, c = group(out, server, target, req)
        answers.update(changes)
        calls.append(c)
    record = dict(page=p, source=source, calls=calls, rows=answers)
    path = out/f"pages/p{p:03d}.json"
    if not server.replay and not path.exists():
        save_new(path, record)
    raw = path.read_bytes()
    require(decode(raw) == record, "changed full reader record")
    return sha256(raw).hexdigest()


def run(packet, out, server):
    start = time.monotonic()
    if not server.replay:
        server.check()
    with ThreadPoolExecutor(max_workers=2) as pool:
        seal = dict(zip(map(str, PAGES), pool.map(lambda p: read(packet, out, p, server), PAGES), strict=True))
    path = out/"frozen.json"
    if not server.replay and not path.exists():
        save_new(path, seal)
    require(decode(path.read_bytes()) == seal, "changed page roster")
    print("Verified", len(seal), "full pages in", round(time.monotonic()-start, 1), "s", flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("size", "read", "replay"))
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    opt = parser.parse_args()
    client = Client(opt.step == "replay")
    if opt.step == "size":
        require(not opt.out, "sizing needs only the packet")
        preflight(opt.packet, client)
    else:
        require(opt.out, "missing output directory")
        run(opt.packet, opt.out, client)
