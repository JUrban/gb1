"""Use the predeclared AMD timing limits on the isolated three-epoch trial only."""
import json
import math
from argparse import ArgumentParser
from pathlib import Path
from project_fold import CODE, digest, require


def assess(logs, receipt):
    require(receipt["kind"] == "timing" and receipt["fold"] == 3 and receipt["epochs"] == 3,
            "Expected fold 3 timing run")
    require([entry["ep"] for entry in logs] == [1,2,3], "Missing timing epoch")
    clocks = [r["t"] for r in logs]
    require(clocks == receipt["training_clock"] and all(type(t) is int and t > 0 for t in clocks)
            and clocks[0] < clocks[1] < clocks[2], "Invalid timing")
    wall, peak = receipt["wall"], receipt["peak_reserved"]
    require(type(peak) is int and peak > 0 and math.isfinite(wall) and wall >= clocks[-1]-.5, "Invalid wall time or peak")
    warm = [b-a for a,b in zip(clocks, clocks[1:])]
    ordinary = any("loss_line" in r or "loss_word" in r for r in logs)
    synthetic = any("loss_synth" in r for r in logs)
    finite = all(math.isfinite(r["loss"]) and all(math.isfinite(v) for k,v in r.items() if k.startswith("loss_")) for r in logs)
    return dict(training_clock=clocks, warm_seconds=warm, slower_per_nominal_step=max(warm)/10,
                wall=wall, outside_training=round(wall-clocks[-1], 2), peak_reserved=peak,
                ordinary=ordinary, synthetic=synthetic, finite=finite,
                qualified=bool(ordinary and synthetic and finite and peak < 15*2**30 and max(warm) <= 15))


def check(folder, out):
    r = json.loads((out/"receipt.json").read_bytes())
    require(all(r[k] == digest(p) for k, p in (("trainer",CODE/"src/htr/train.py"),
                ("projection",folder/"projection.json"),("last",out/"last.pt"),("args",out/"args.json"),("log",out/"log.jsonl"))),
            "Different timing artifacts")
    args = json.loads((out/"args.json").read_bytes())
    require((args["epochs"],args["bs"],args["steps_per_epoch"],args["device"],args["synth_no_1927"])
            == (3,24,10,"cuda",True), "Wrong timing settings")
    with (out/"log.jsonl").open(encoding="utf-8") as f:
        result = assess(list(map(json.loads, f)),r)
    durations = r["evaluation_seconds"]
    require(len(durations) == 2 and all(math.isfinite(x) and x >= 0 for x in durations), "Expected raw and EMA checks")
    return dict(result, evaluation_seconds=durations,
                setup_and_save=round(result["outside_training"]-sum(durations), 3))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--folder", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    a = cli.parse_args()
    print(json.dumps(check(a.folder, a.out), indent=2))
