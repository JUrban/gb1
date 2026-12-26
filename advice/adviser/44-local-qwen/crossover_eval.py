"""Score repeatability and wall time only after replaying all 32 rounds."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import sys

from crossover import audit, encoded, study
from control_stability import index
from serial_eval import paired

PIN = "5e85364c063543adf7b17c8d041bb8e5aa24bb9fca1a89fd312ef1667d1ec1a6"


def qualifies(single, dual, wins, s_time, d_time):
    return single <= 6 and dual >= 16 and wins >= 6 and s_time*2 <= d_time*5


def compare(settings, results):
    if len(settings["rounds"]) != 32:
        raise ValueError("Expected 32 rounds")
    data = {(arm,run):[] for arm in "SD" for run in (1,2)}
    wall = dict(S=0,D=0)
    blocks = []
    overlap = retries = failures = 0
    for spec,result in zip(settings["rounds"],results,strict=True):
        arm,run,b = spec["arm"],spec["run"],spec["block"]
        peak = audit(spec,result)
        overlap += arm == "D" and peak == 2
        wall[arm] += result["ns"]
        retries += sum(len(v) == 2 for v in result["intervals"])
        failures += sum(r["call"] is None for r in result["rows"])
        if b > len(blocks):
            blocks.append(dict(block=b, order="", seconds=[]))
        blocks[-1]["order"] += arm
        blocks[-1]["seconds"].append(round(result["ns"]/1e9,3))
        data[arm,run].extend(result["rows"])
    info = dict(dual_rounds_with_overlap=overlap, retries=retries, failures=failures,
                seconds={k:round(v/1e9,3) for k,v in wall.items()})
    if overlap != 16 or retries or failures:
        return dict(info, qualified=False, withheld="Overlap, retry or failure gate")
    rows = {k:index(v,"image") for k,v in data.items()}
    keys = rows["S",1].keys()
    if len(keys) != 128 or any(r.keys() != keys for r in rows.values()):
        raise ValueError("Expected four complete panels")
    for k in keys:
        if len({(r[k]["call"]["sha256"],r[k]["digest"],r[k]["index"]) for r in rows.values()}) != 1:
            raise ValueError("Mismatched paired requests")
    changes = {}
    for arm in "SD":
        first, second = rows[arm,1], rows[arm,2]
        changes[arm] = {k for k in keys if first[k]["answer"] != second[k]["answer"]}
        info[arm] = paired(first,second)
    s,d = changes["S"],changes["D"]
    for i,block in enumerate(blocks):
        members = {tuple(x["address"]) for x in settings["rounds"][4*i]["items"]}
        block.update(S=len(s & members), D=len(d & members))
    wins = sum(r["S"] < r["D"] for r in blocks)
    return dict(info, blocks=blocks, pages=len({k[0] for k in keys}),
                joint_changes=dict(neither=len(keys-(s|d)), only_S=len(s-d),
                                   only_D=len(d-s), both=len(s&d)),
                single_wins=wins, single_time_ratio=round(wall["S"]/wall["D"],4),
                qualified=qualifies(len(s),len(d),wins,wall["S"],wall["D"]))


def evaluate(packet, out):
    with redirect_stdout(sys.stderr):
        settings, results = study(packet,out,"replay")
    if sha256(encoded(settings)).hexdigest() != PIN:
        raise ValueError("Wrong question schedule")
    pins = (out/"answers.sha256").read_text().splitlines()
    if [line.split()[0] for line in pins] != [sha256((out/path).read_bytes()).hexdigest()
                                             for path in ("frozen.json","seal.json")]:
        raise ValueError("Unsealed crossover answers")
    return compare(settings,results)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--packet", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    print(json.dumps(evaluate(**vars(cli.parse_args())),indent=2))
