"""Numerical and timing check only. No ranks against transcript words."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
from time import perf_counter

from rank_reader import inputs, digest, WEIGHTS, machine, decode, written, save_new
from htr.rescore import HEAD
from htr.gguf import frame, parse

PRE = "Kleine Rechnung. Zwei und zwei sind"
SYNTHETIC = [(PRE, " vier."), (PRE, " dreizehn."), (PRE, " vier"), (PRE+" vier", "."),
             (PRE, " vier."), ("Größen und Zahlen.\n", "1 + 1 = 2"), ("Wort.", "")]


def sample(source, table):
    if table.name != "truecase_held.json":
        raise ValueError("Need the original dev/test exclusion table")
    machine._CACHE["tc"] = decode(table.read_bytes())
    p, rows, sha = next(inputs(source))
    prev, groups = [], []
    for r in rows[:2]:
        if len(r["nbest"]) != 20:
            raise ValueError("Unexpected beam")
        context = written(" ".join(prev[-2:]))
        sep = " " if context and not context.endswith("\n") else ""
        groups.append([(HEAD+context, sep+written(item["text"])) for item in r["nbest"]])
        if r["nbest"][0]["text"].strip():
            prev.append(r["nbest"][0]["text"])
    return groups, dict(page=p, projection_sha256=sha, table_sha256=digest(table))


def bench(opt, groups, reuse):
    def score(pairs):
        records = []
        start = perf_counter()
        for pre, tail in pairs:
            proc.stdin.write(frame(pre, tail))
            proc.stdin.flush()
            records.append(parse(proc.stdout.readline(65536)))
        return dict(calls=records, seconds=round(perf_counter()-start, 4))

    command = [str(opt.helper.resolve()), str(opt.gguf.resolve()), str(opt.threads), str(opt.layers)]
    if reuse:
        command.append("--reuse-prefix")
    start = perf_counter()
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        if proc.stdout.readline(128).split() != [b"ready", b"248320"]:
            raise ValueError("Expected Qwen4 scorer")
        results = dict(load_seconds=round(perf_counter()-start, 4), synthetic=score(SYNTHETIC))
        print("Synthetic pass complete", reuse, flush=True)
        for k, group in enumerate(groups):
            results[str(k)] = score(group)
            print("Forward", reuse, k, results[str(k)]["seconds"], flush=True)
        if reuse:
            for k, group in enumerate(groups):
                rev = score(reversed(group))
                rev["calls"].reverse()
                results["reverse"+str(k)] = rev
                print("Reverse", k, rev["seconds"], flush=True)
        proc.stdin.close()
        if proc.wait(timeout=60):
            raise RuntimeError("Scorer exited with an error")
    return results


def compare(cold, warm):
    result = {}
    for key in ("synthetic", "0", "1"):
        pairs = list(zip(cold[key]["calls"], warm[key]["calls"], strict=True))
        if not pairs or any((a["prefix_tokens"], a["tokens"]) != (b["prefix_tokens"], b["tokens"])
                            for a, b in pairs):
            raise ValueError("Mismatched tokenization")
        cold_lp, warm_lp = ([pair[i]["logp"] for pair in pairs] for i in [0, 1])
        delta = [abs(x-y) for x, y in zip(cold_lp, warm_lp)]
        row = dict(max_abs=max(delta), mean_abs=sum(delta)/len(delta), above_limit=sum(d > .1 for d in delta),
                   cold_seconds=cold[key]["seconds"], warm_seconds=warm[key]["seconds"])
        if key != "synthetic":
            reverse = warm["reverse"+key]["calls"]
            row["max_order_effect"] = max(abs(a["logp"]-b) for a, b in zip(reverse, warm_lp, strict=True))
            row["same_winner"] = cold_lp.index(max(cold_lp)) == warm_lp.index(max(warm_lp))
        result[key] = row
    forward = [result[key] for key in ("0", "1")]
    result["ratio"] = sum(r["cold_seconds"] for r in forward) / sum(r["warm_seconds"] for r in forward)
    result["eligible"] = all(r["same_winner"] and r["max_order_effect"] <= .001
                             and not r["above_limit"] for r in forward)
    return result


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for k in ("helper", "gguf", "source", "table", "out"):
        ap.add_argument("--"+k, type=Path, required=True)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--layers", type=int, default=0)
    args = ap.parse_args()
    args.out.mkdir(mode=0o700)
    groups, metadata = sample(args.source, args.table)
    if digest(args.gguf) != WEIGHTS:
        raise ValueError("Unexpected weights")
    metadata.update(weights_sha256=WEIGHTS, helper_sha256=digest(args.helper),
                    threads=args.threads, gpu_layers=args.layers)
    save_new(args.out/"reader.json", metadata)
    for reuse, arm in [(False, "cold"), (True, "warm")]:
        save_new(args.out/(arm+".json"), bench(args, groups, reuse))
    counts = compare(*(decode((args.out/(k+".json")).read_bytes()) for k in ("cold", "warm")))
    save_new(args.out/"counts.json", counts)
    print(json.dumps(counts, indent=2))
