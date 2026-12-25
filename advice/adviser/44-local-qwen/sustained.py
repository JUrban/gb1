"""Aggregate completed GPU timing windows alongside an independent machine counter series."""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path
from statistics import median

from throughput import rates, samples

FIELDS = ("utc", "gpu_busy", "server_read_B", "keep-weights_locked_k")


def hardware(rows, start, end):
    selected = []
    for row in rows:
        t = int(row["utc"])
        if start <= t <= end:
            selected.append(tuple(int(row[k]) for k in FIELDS))
    if len(selected) < 2:
        raise ValueError("Missing interval")
    t, busy, reads, locked = zip(*selected)
    if not (t[0]-start <= 6 and end-t[-1] <= 6 and all(0 < b-a <= 6 for a,b in zip(t,t[1:]))
            and min(busy) >= 0 and max(busy) <= 100 and min(locked) >= 0
            and min(reads) >= 0 and all(a <= b for a,b in zip(reads,reads[1:]))):
        raise ValueError("Incomplete or reset series")
    return dict(samples=len(t), elapsed=t[-1]-t[0], busy_median=median(busy), busy_range=[min(busy),max(busy)],
                held_kib_range=[min(locked),max(locked)], attributed_read_bytes=reads[-1]-reads[0])


def report(log, machine, offset, utc, duration):
    end = offset+duration
    with log.open("rb") as f:
        generation = list(samples(f))
    if not generation or generation[0].us > offset*1000000 or generation[-1].us < end*1000000:
        raise ValueError("Server log does not span the interval")
    windows = rates(generation, offset, end, 300, 2)
    total, = rates(generation, offset, end, duration, 2)
    with machine.open(newline="") as f:
        counters = hardware(csv.DictReader(f), utc, utc+duration)
    return dict(total=total, windows=windows, counters=counters)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("log", type=Path)
    p.add_argument("machine", type=Path)
    for name in ("offset","utc","duration"):
        p.add_argument("--"+name, type=int, required=True)
    print(json.dumps(report(**vars(p.parse_args())), indent=2))
