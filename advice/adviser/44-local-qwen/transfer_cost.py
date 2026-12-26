"""Aggregate timing counters from the uninterrupted notebook run. Requires the verified offline replay."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re

from transfer_status import PLAN, order, require
from transfer import sha

CALL = re.compile(r"text/page/([AB]\d{3})/(\d+): (\d+(?:\.\d{1,3})?) s, (\d+) output tokens")
PAGE = re.compile(r"Page ([AB]\d{3}) (\d+) lines, (\d+) groups, (\d+) fallback rows")
DONE = re.compile(r"Complete (read|replay) (\d+) pages in (\d+(?:\.\d+)?) s")
ROWS = {"A": 2755, "B": 2263}


def counters(lines, mode, pages):
    calls, totals, finished = {}, {}, False
    for line in lines:
        if line.startswith("text/"):
            m = CALL.fullmatch(line)
            require(m and not finished, "Malformed call")
            key, i, seconds, tokens = m.groups()
            require(key in pages and key not in totals and int(tokens) > 0, "Unbound call")
            seq = calls.setdefault(key, [])
            require(int(i) == len(seq), "Missing or duplicate group")
            seq.append((round(1000*float(seconds)), int(tokens)))
        elif line.startswith("Page "):
            m = PAGE.fullmatch(line)
            require(m and not finished, "Malformed page")
            key, rows, groups, lost = m.groups()
            seq = calls.get(key, [])
            require(key in pages and key not in totals and len(seq) == int(groups) and int(rows) > 0
                    and int(lost) == 0, "Different or incomplete page")
            totals[key] = (int(rows), seq)
        elif line.startswith("Complete "):
            m = DONE.fullmatch(line)
            require(m and m[1] == mode and int(m[2]) == len(pages) and not finished, "Wrong run")
            finished = True
            elapsed = float(m[3])
    require(finished and elapsed > 0 and totals.keys() == set(pages), "Incomplete run")
    return totals, elapsed


def compare(live, replay):
    pages = order()
    require(live.count("\nStart ") == 1 and live.count("\nVerified ") == 1 and
            live.splitlines()[-1].startswith("Verified "), "Need uninterrupted run with checked replay")
    totals, elapsed = counters(live.splitlines(), "read", pages)
    again, _ = counters(replay.splitlines(), "replay", pages)
    require(totals == again, "Counter mismatch")
    counts = {}
    for volume, (expected, _) in PLAN.items():
        keys = [k for k in pages if k.startswith(volume)]
        calls = [c for key in keys for c in totals[key][1]]
        rows = sum(totals[k][0] for k in keys)
        require(len(calls) == expected and rows == ROWS[volume], "Unexpected volume")
        counts[volume] = dict(pages=len(keys), rows=rows, calls=len(calls),
                              generated=sum(c[1] for c in calls), maximum_generated=max(c[1] for c in calls),
                              total_request_ms=sum(c[0] for c in calls), maximum_request_ms=max(c[0] for c in calls))
    generated = sum(r["generated"] for r in counts.values())
    return dict(volumes=counts, wall_seconds=elapsed, generated=generated,
                generated_per_wall_second=round(generated/elapsed, 3),
                counters_sha256=sha(json.dumps(totals, sort_keys=True, separators=(",",":")).encode()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("live", type=Path)
    p.add_argument("replay", type=Path)
    a = p.parse_args()
    print(json.dumps(compare(a.live.read_text(), a.replay.read_text()), indent=2, sort_keys=True))
