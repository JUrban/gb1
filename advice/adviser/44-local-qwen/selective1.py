"""Fresh fold 1 packets, short reader and ranking. No scores or full replies."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import time

import choice
from choice import ARMS, ROOT, decode, save_new, require
from fold1 import records, prepared, PAGES as FOLD, TEST, PILOT
from forward2 import PAGES as SECOND
from next_pages import eligible, SOURCES

PAGES = (8, 9, 10, 33, 34, 35, 36, 37, 44, 46, 47, 48, 50, 51, 84, 87, 88, 92, 93, 94, 95, 96)


def stage(data, packet):
    require(list(PAGES) == FOLD and set(PAGES).isdisjoint(TEST + PILOT + SOURCES + list(SECOND)),
            "overlap or changed fold")
    packet.mkdir(mode=0o700)
    (packet/"pages").mkdir()
    (packet/"INSTRUCTIONS.md").write_bytes((ROOT/"config/corrector.md").read_bytes())
    hashes = {}
    for page, rows, digest in records(data):
        ids = [r["line"] for r in rows]
        require(ids and ids == sorted(set(ids)) and all(type(i) is int and i >= 0 for i in ids), "row order")
        with (packet/f"pages/p{page:03d}.txt").open("xb") as f:
            f.write(prepared(page, rows).encode())
        hashes[str(page)] = digest
    require(list(map(int, hashes)) == list(PAGES), "page order")
    save_new(packet/"sources.json", hashes)


def tasks(packet):
    require(not (packet/"continuations").exists(), "unexpected continuation")
    require(decode((packet/"sources.json").read_bytes()).keys() == {str(p) for p in PAGES}, "bad roster")
    require({x.name for x in (packet/"pages").iterdir()} == {f"p{p:03d}.txt" for p in PAGES}, "bad files")
    for pos, p in enumerate(PAGES):
        text = (packet/f"pages/p{p:03d}.txt").read_text(encoding="utf-8")
        targets = eligible(text, p)
        for arm in (ARMS if pos % 2 == 0 else ARMS[::-1]):
            job = choice.render(packet, p, arm, continuation=False) if targets else None
            yield p, arm, job


def check_transport(job, result, root, server):
    """The failure marker uses the original request key. The cache uses the actual transport body."""
    ask = choice.Ask(server, root/"requests")
    for failure, limit in zip(result["failures"], (768, 1536)):
        digest = sha256(ask.body(**dict(job[2], max_tokens=limit))).hexdigest()
        require(not (ask.cache/(digest+".json")).exists(), "conflicting transport records")
    for call in result["failures"] + result["calls"]:
        require(all(type(call["usage"][f]) is int and call["usage"][f] >= 0
                    for f in ("completion_tokens", "prompt_tokens")), "bad short usage")


def run(packet, out, server, *, plan=False):
    """Seal both orders together. On replay reconstruct every selection from the request cache."""
    started = time.monotonic()
    work = list(tasks(packet))
    sizes = [job for p, arm, job in work if job]
    print("Planned", len(sizes), "calls,", sum(len(job[0]) for job in sizes), "decisions,",
          max((len(job[2]["prompt"]) for job in sizes), default=0), "maximum prompt characters", flush=True)
    if plan:
        return
    if not server.replay:
        server.check()
    seal, choices = {}, {}
    usage = {a: Counter() for a in ARMS}
    for p, arm, job in work:
        result = choice.send(job, out, p, arm, server) if job else dict(
            page=p, arm=arm, status="empty", selection={}, calls=[], failures=[])
        rel = f"{arm}/pages/p{p:03d}.json"
        path = out/rel
        if not path.exists() and not server.replay:
            save_new(path, result)
        raw = path.read_bytes()
        require(decode(raw) == result, "different page")
        seal[rel] = sha256(raw).hexdigest()
        if job:
            calls = result["failures"] + result["calls"]
            require(len(calls) in (1, 2), "missing transport receipt")
            check_transport(job, result, out/arm, server)
            usage[arm].update(requests=len(calls), retries=len(calls)-1, failed=int(result["status"] != "read"))
            for c in calls:
                u = c["usage"]
                usage[arm].update(output=u["completion_tokens"], prompt=u["prompt_tokens"])
            for i, first in job[0].items():
                row = choices.setdefault((p, int(i)), dict(first=first))
                require(first == row["first"] and arm not in row, "different input")
                row[arm] = result["selection"][i]
    require(all(set(v) == {"first", *ARMS} for v in choices.values()), "unpaired choice")
    frozen = out/"frozen.json"
    if not frozen.exists() and not server.replay:
        save_new(frozen, seal)
    require(decode(frozen.read_bytes()) == seal, "changed seal")
    print("Verified", len(seal), "records in", round(time.monotonic()-started, 1), "s", flush=True)
    return choices, usage


def rank(packet, out):
    from selective_choice import grouped, sealed
    import triage
    sealed(out, "frozen.json", "answers.sha256")
    choices, usage = run(packet, out, choice.Client(True))
    plan = grouped(triage.design(packet/"pages", PAGES), choices)
    return plan, choices, usage


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("stage", "plan", "read", "rank"))
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--data", type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.step == "stage":
        require(a.data and not a.out, "need only source and packet")
        stage(a.data, a.packet)
    else:
        require(not a.data and a.out, "need only packet and output")
        if a.step == "rank":
            result, _, _ = rank(a.packet, a.out)
            save_new(a.out/"plan.json", result)
            print("Selected", result["keep"], "of", len(result["groups"]), "groups")
        else:
            run(a.packet, a.out, choice.Client(), plan=a.step == "plan")
