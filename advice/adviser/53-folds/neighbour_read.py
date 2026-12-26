"""One uninterrupted paired context run on a blind fold, or strict offline replay."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import math
import os
import time

from neighbours import ARMS, Ask, Client, decode, packet, require, summary
from project_fold import digest
from qwen_local import save_new
from selective1_full import group


def sizing(plan, jobs, ask):
    sizes = {k:[] for k in ARMS}
    for spec in plan["orders"]:
        arm = spec["arm"]
        work = jobs[spec["page"],arm]
        for (target,req), call in zip(work,spec["calls"],strict=True):
            require(list(target) == call["targets"], "Sizing target mismatch")
            key, n, limit = ask.text_size(**dict(req,max_tokens=4096))
            require(key == call["bodies"][1] and type(n) is int and n > 0 and
                    limit == 6144 and n+limit <= 16384, "Sizing mismatch or insufficient context")
            sizes[arm].append(n)
    return dict(plan=summary(plan)["digest"],tokens=sizes)


def completed(folder, client, spec, work):
    calls, changes = [], {}
    for (target, req), call in zip(work,spec["calls"],strict=True):
        require(list(target) == call["targets"], "Wrong targets")
        edits, info = group(folder,client,target,req)
        attempts = info["attempts"]
        require(1 <= len(attempts) <= 2 and
                [a["sha256"] for a in attempts] == call["bodies"][:len(attempts)], "Wrong attempt sequence")
        require(not changes.keys() & edits.keys() and edits.keys() <= target.keys(), "Unrequested answer")
        changes.update(edits)
        calls.append(info)
    record = dict(page=spec["page"],arm=spec["arm"],source=spec["source"],calls=calls,changes=changes)
    output = folder/f'pages/p{spec["page"]:03d}.json'
    if not client.replay:
        save_new(output,record)
    require(decode(output.read_bytes()) == record, "Saved page changed")
    return record


def manifest(out):
    keys = [out/"plan.json",out/"sizes.json",out/"time.json"]
    for arm in ARMS:
        for folder in ("pages","requests","failed"):
            keys += sorted((out/arm/folder).glob("*.json"))
    return {f.relative_to(out).as_posix():digest(f) for f in keys}


def check_files(rows, files):
    expected = {"plan.json","sizes.json","time.json"}
    for record in rows:
        arm = record["arm"]
        expected.add(f'{arm}/pages/p{record["page"]:03d}.json')
        for call in record["calls"]:
            for a in call["attempts"]:
                kind = "failed" if "reason" in a else "requests"
                expected.add(f'{arm}/{kind}/{a["sha256"]}.json')
    require(expected == set(files), "Response roster differs from plan")


def execute(out, client, plan, jobs, sizes):
    require(sizes["plan"] == summary(plan)["digest"], "Changed sizing plan")
    for arm in ARMS:
        expected = sum(len(spec["calls"]) for spec in plan["orders"] if spec["arm"] == arm)
        ns = sizes["tokens"][arm]
        require(len(ns) == expected and all(type(n) is int and 0 < n <= 10240 for n in ns), "Bad token counts")
    path = out/"sealed.json"
    if client.replay:
        require(decode(path.read_bytes()) == manifest(out), "Changed seal inputs")
    else:
        out.mkdir(mode=0o700)
        save_new(out/"plan.json",plan)
        save_new(out/"sizes.json",sizes)
        client.check()
    require(decode((out/"plan.json").read_bytes()) == plan and
            decode((out/"sizes.json").read_bytes()) == sizes, "Wrong plan or tokenizer results")

    def read(spec):
        p, arm = spec["page"], spec["arm"]
        return completed(out/arm,client,spec,jobs[p,arm])

    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(read,plan["orders"]))
    elapsed = round(time.monotonic()-start,3)
    if not client.replay:
        save_new(out/"time.json",dict(seconds=elapsed))
    seconds = decode((out/"time.json").read_bytes())["seconds"]
    require(type(seconds) in (float,int) and math.isfinite(seconds) and seconds >= 0, "Invalid wall time")
    files = manifest(out)
    check_files(rows,files)
    if not client.replay:
        save_new(path,files)
    require(decode(path.read_bytes()) == files, "Replay changed files")
    print("Verified",len(rows),"pages across arms in",seconds,"live seconds",flush=True)
    return rows, seconds


def run(k, source, pin, saved, sizes, out=None, mode="replay"):
    require(mode in ("size","read","replay"), "Unknown mode")
    plan, jobs = packet(k,source,pin)
    require(decode(saved.read_bytes()) == plan, "Wrong precommitted plan")
    client = Client(mode == "replay")
    if mode == "size":
        require(out is None, "Size before creating a read directory")
        client.check()
        counts = sizing(plan,jobs,Ask(client,None))
        save_new(sizes,counts)
        for arm, ns in counts["tokens"].items():
            print(arm,"calls",len(ns),"prompt",sum(ns),"max",max(ns))
        return
    require(out is not None, "Missing destination")
    rows, seconds = execute(out,client,plan,jobs,decode(sizes.read_bytes()))
    require(packet(k,source,pin)[0] == plan, "Changed optical sources")
    return rows, seconds


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode",choices=("size","read","replay"))
    cli.add_argument("k",type=int,choices=(3,4))
    for arg in ("source","saved","sizes","out"):
        cli.add_argument("--"+arg,type=Path,required=arg!="out")
    cli.add_argument("--pin",required=True)
    run(**vars(cli.parse_args()))
