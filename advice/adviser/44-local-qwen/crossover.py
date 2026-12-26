"""Interleave serial and dual local Qwen submissions on a fixed, unused subset."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import monotonic_ns

import serial_read as serial
from serial_read import Ask, decode, encoded, reader, save_new


def rank(*ids):
    return sha256(("crossover-v1/" + "/".join(map(str, ids))).encode()).digest()


def plan(jobs):
    excluded = {k[:2] for k in serial.select(jobs)}  # also validates all 340 image questions
    available = {(r["page"], r["row"], r["reverse"]): (r, prompt, frames)
                 for r, prompt, frames in jobs if r["condition"] == "image"
                 and (r["page"], r["row"]) not in excluded}
    addresses = sorted({k[:2] for k in available}, key=lambda k: rank(*k))
    if len(excluded) != 24 or len(addresses) != 146:
        raise ValueError("Unexpected overlap panel")
    ask = Ask(reader.VerifyCache(reader.PORT, reader.ALIAS, reasoning_budget=reader.BUDGET), None)
    digests = {}
    rounds, work = [], []
    for b in range(8):
        keys = [(*k,rev) for k in addresses[8*b:8*b+8] for rev in (False,True)]
        for k in keys:
            _, prompt, images = available[k]
            digests[k] = [sha256(ask.body(system=reader.SYSTEM, prompt=prompt, images=images,
                          schema=reader.SCHEMA, max_tokens=n, tag="")).hexdigest() for n in (64,256)]
        for position, arm in enumerate("DSSD" if b%2 else "SDDS"):
            run = 1 + position//2
            seq = sorted(keys, key=lambda k: rank(run,k[0],k[1],int(k[2])))
            rounds.append(dict(block=b+1, arm=arm, run=run,
                          items=[dict(address=list(k), bodies=digests[k]) for k in seq]))
            work.append([available[k] for k in seq])
    if len({h for pair in digests.values() for h in pair}) != 256:
        raise ValueError("Repeated request within a pass")
    return dict(protocol="crossover-v1", model=reader.ALIAS, budget=reader.BUDGET, rounds=rounds), work


class Timed(reader.Reader):
    def __init__(self, spec, start):
        super().__init__(reader.PORT, reader.ALIAS, reasoning_budget=reader.BUDGET)
        self.expected, self.start, self.intervals = spec["bodies"], start, []

    def request(self, route, body=None):
        digest = sha256(body).hexdigest()
        if route != "/v1/chat/completions" or digest != self.expected[len(self.intervals)]:
            raise ValueError("Unplanned body")
        before = monotonic_ns()-self.start
        try:
            return super().request(route, body)
        finally:
            self.intervals.append([before, monotonic_ns()-self.start, digest])


def audit(round_spec, result):
    events = []
    for spec, row, intervals in zip(round_spec["items"], result["rows"], result["intervals"], strict=True):
        serial.check(row, spec)
        n = 2 if row["call"] is None or row["ceiling"] == 256 else 1
        if [h for _,_,h in intervals] != spec["bodies"][:n]:
            raise ValueError("Missing or altered attempts")
        last = 0
        for start, stop, _ in intervals:
            if not (last <= start < stop <= result["ns"]):
                raise ValueError("Invalid request interval")
            events.extend([(start,1),(stop,-1)])
            last = stop
    peak = current = 0
    for _, delta in sorted(events):
        current += delta
        peak = max(peak,current)
    if peak > (1 if round_spec["arm"] == "S" else 2):
        raise ValueError("Excess concurrent calls")
    return peak


def manifest(out):
    files = [out/"plan.json",out/"frozen.json"] + sorted((out/"rounds").rglob("*.json"))
    return {str(p.relative_to(out)):sha256(p.read_bytes()).hexdigest() for p in files}


def execute(folder, jobs, spec):
    start = monotonic_ns()
    def submit(pair):
        job, item = pair
        client = Timed(item, start)
        row = reader.one(folder, client, job)
        return row, client.intervals
    with ThreadPoolExecutor(max_workers=1 if spec["arm"] == "S" else 2) as pool:
        results = list(pool.map(submit, zip(jobs, spec["items"], strict=True)))
    return dict(ns=monotonic_ns()-start, rows=[x for x,_ in results], intervals=[y for _,y in results])


def study(packet, out, mode):
    settings, work = plan(reader.jobs(packet, packet))
    digest = sha256(encoded(settings)).hexdigest()
    print("Plan",digest,flush=True)
    if mode == "prepare":
        return
    live = mode == "read"
    if live:
        out.mkdir(parents=True,exist_ok=False)
        save_new(out/"plan.json",settings)
        reader.Reader(reader.PORT,reader.ALIAS,reasoning_budget=reader.BUDGET).check()
        results = []
    else:
        if mode != "replay" or decode((out/"seal.json").read_bytes()) != manifest(out):
            raise ValueError("Broken crossover seal or wrong mode")
        results = decode((out/"frozen.json").read_bytes())
        if len(results) != len(work):
            raise ValueError("Missing or repeated rounds")
    if decode((out/"plan.json").read_bytes()) != settings:
        raise ValueError("Wrong crossover plan")
    offline = reader.VerifyCache(reader.PORT,reader.ALIAS,reasoning_budget=reader.BUDGET)
    for i, (spec, jobs) in enumerate(zip(settings["rounds"], work, strict=True)):
        folder = out/"rounds"/f"{i+1:02d}"
        if live:
            results.append(execute(folder,jobs,spec))
        value = results[i]
        peak = audit(spec,value)
        if not live and [reader.one(folder,offline,j) for j in jobs] != value["rows"]:
            raise ValueError("Crossover replay mismatch")
        print("Round",i+1,spec["arm"],"peak",peak,"seconds",round(value["ns"]/1e9,3),flush=True)
    if live:
        save_new(out/"frozen.json",results)
        save_new(out/"seal.json",manifest(out))
    if decode((out/"seal.json").read_bytes()) != manifest(out):
        raise ValueError("Changed crossover outputs")
    return settings, results


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("prepare","read","replay"))
    cli.add_argument("--packet", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    study(args.packet, args.out, args.step)
