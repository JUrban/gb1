"""Private llama.cpp timing analysis, ignoring everything except periodic counters."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re

# llama.cpp b13710. Elapsed minutes, seconds, milliseconds, microseconds.
LINE = re.compile(rb"^(\d+)\.([0-5]\d)\.(\d{3})\.(\d{3}) I slot print_timing: id +"
                  rb"(\d+) \| task (\d+) \| n_gen = +(\d+), tg = ")


@dataclass(frozen=True)
class Sample:
    us: int
    slot: int
    task: int
    n: int


def samples(lines):
    for line in lines:
        if not line.endswith(b"\n"):
            continue
        m = LINE.match(line)
        if m:
            minute, second, ms, us, slot, task, n = map(int, m.groups())
            yield Sample((minute*60+second)*1000000+ms*1000+us, slot, task, n)


def rates(observations, start, end, width, slots):
    """Report observed token changes and the time actually covered, in each window."""
    if any(type(x) is not int for x in (start, end, width, slots)) or not (
            0 <= start < end and 0 < width and 0 < slots <= 128 and (end-start) <= 10000*width):
        raise ValueError("Invalid time range, step or number of slots")
    result = [dict(start_sec=s, duration_sec=min(width, end-s), tokens=0., slot_seconds=0.,
                   longest_interval_sec=0.) for s in range(start, end, width)]
    last = {}
    seen = set()
    for b in observations:
        if not 0 <= b.slot < slots:
            raise ValueError("Unexpected slot")
        a = last.get(b.slot)
        last[b.slot] = b
        if a and a.us >= b.us:
            raise ValueError("Non-increasing slot clock, split logs at restarts")
        if not a or a.task != b.task:
            if b.task in seen:
                raise ValueError("Task reuse")
            seen.add(b.task)
            continue
        if b.n < a.n:
            raise ValueError("Token count fell within a task")
        left, right = max(a.us, start*1000000), min(b.us, end*1000000)
        while left < right:
            cell = result[(left-start*1000000)//(width*1000000)]
            stop = min(right, (cell["start_sec"]+width)*1000000)
            cell["slot_seconds"] += (stop-left)/1000000
            cell["tokens"] += (b.n-a.n)*(stop-left)/(b.us-a.us)
            cell["longest_interval_sec"] = max(cell["longest_interval_sec"], (b.us-a.us)/1000000)
            left = stop
    for cell in result:
        sec = cell["slot_seconds"]
        cell.update(coverage=round(sec/(slots*cell["duration_sec"]), 4),
                    tokens_per_slot_second=round(cell["tokens"]/sec, 3) if sec else None,
                    observed_tokens_per_second=round(cell["tokens"]/cell["duration_sec"], 3) if sec else None)
        for k in ("slot_seconds", "tokens", "longest_interval_sec"):
            cell[k] = round(cell[k], 3)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("log", type=Path)
    p.add_argument("--start", type=int, required=True, help="first second since server clock start")
    p.add_argument("--end", type=int, required=True, help="exclusive end in seconds")
    p.add_argument("--width", type=int, default=300)
    p.add_argument("--slots", type=int, default=2)
    a = p.parse_args()
    with a.log.open("rb") as stream:
        counts = rates(samples(stream), a.start, a.end, a.width, a.slots)
    print(json.dumps(counts, indent=2))
