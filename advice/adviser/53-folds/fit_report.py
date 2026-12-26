"""Verify a completed training run and report costs without using any predictions."""
from argparse import ArgumentParser
import csv
import json
import math
from pathlib import Path
from statistics import median

from fold_read import training, load
from project_fold import require, digest


def resources(samples, fold):
    rows = list(csv.DictReader(samples))
    require(len(rows) >= 2, "Need at least two samples")
    def values(k):
        return [int(r[k]) for r in rows]
    ticks, epochs = values("utc"), values("epoch")
    require(set(values("fit")) == {fold} and 0 <= epochs[0] <= epochs[-1] <= 100
            and epochs == sorted(epochs), "Mixed or out-of-order fits")
    require(all(b > a for a,b in zip(ticks,ticks[1:])), "Duplicate or reversed times")
    # Keep samples at the last completed epoch throughout the training loop.
    # Samples at 100 can include post-training receipt creation.
    data = [r for r in rows if int(r["epoch"]) < 100]
    require(len(data) >= 2, "No training window")
    busy = [int(r["gpu_busy"]) for r in data]
    ram = [int(r["avail"]) for r in data]
    vram = [int(r["vram"]) for r in data]
    require(min(busy) >= 0 and max(busy) <= 100 and min(ram+vram) > 0, "Invalid gauge")
    return dict(samples=len(data), first_epoch=epochs[0], last_epoch=int(data[-1]["epoch"]),
                span_s=int(data[-1]["utc"])-ticks[0], median_gpu_busy_percent=median(busy),
                max_vram_bytes=max(vram), min_available_kib=min(ram))


def report(model, fold, pin, samples):
    last = training(fold, model, pin)
    receipt = load(model/"receipt.json")
    times = receipt["training_clock"]
    intervals = [b-a for a,b in zip(times,times[1:])]
    require(min(intervals)>0 and math.isfinite(receipt["wall"]) and
            receipt["wall"] >= times[-1]-1 and receipt["peak_reserved"]>0,
            "Invalid clocks or peak allocation")
    with samples.open(newline="") as stream:
        summary = resources(stream,fold)
    require(summary["first_epoch"] <= 2 and summary["last_epoch"] >= 98 and
            .9*receipt["wall"] <= summary["span_s"] <= receipt["wall"]+60,
            "Insufficient device sampling")
    require(digest(model/"receipt.json")==pin, "Changed receipt")
    return dict(fold=fold,epochs=len(times),receipt_sha256=pin,checkpoint_sha256=last,
                wall_s=receipt["wall"],training_clock_s=times[-1],
                median_epoch_after_first_s=median(intervals),peak_reserved_bytes=receipt["peak_reserved"],
                device=summary,sample_sha256=digest(samples))


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("fold",type=int,choices=(3,4))
    parser.add_argument("model",type=Path)
    parser.add_argument("pin")
    parser.add_argument("samples",type=Path)
    print(json.dumps(report(**vars(parser.parse_args())),indent=2,sort_keys=True,allow_nan=False))
