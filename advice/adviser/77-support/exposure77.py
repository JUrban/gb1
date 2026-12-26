"""Do the six reviewed 1929/30 arguments use expert or machine rows?

Restrict to the explicit locus of steps described as on the page. Count available
paired readings without putting manuscript text or hypotheses in the report.
"""

from __future__ import annotations

import json
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts")]
import scholar_loop as sl

from support77 import DATA, align, ts

HELD = {25, 45, 64, 85, 91, 113}


def span(raw):
    """Consume the entire locus string. Never interpolate pages."""
    result = set()
    for seg in raw.split(";"):
        m = re.fullmatch(r"p(\d+)\s+(.+)", seg.strip())
        if not m:
            raise ValueError("unrecognized page address")
        n = int(m[1])
        if not 1 <= n <= 125 or n in HELD:
            raise ValueError("excluded page")
        for part in m[2].split(","):
            r = re.fullmatch(r"r(\d+)(?:[-–]r?(\d+))?", part.strip())
            if not r:
                raise ValueError("unrecognized row interval")
            a, b = int(r[1]), int(r[2] or r[1])
            if not 0 <= a <= b < 100:
                raise ValueError("row range")
            result.update((n, i) for i in range(a, b + 1))
    return result


def layer(keys):
    if HELD != set(sl.TEST2930):
        raise ValueError("edition split changed")
    tags = {}
    for n in sorted({n for n, _ in keys}):
        if n in HELD or not 1 <= n <= 125:
            raise ValueError("excluded page")
        for r, t, _, _ in sl.edition_rows(n)[0]:
            if (n, r) in keys:
                if (n, r) in tags or t not in ("T", "M", "–"):
                    raise ValueError("layer change")
                tags[n, r] = t
    if set(tags) != keys:
        raise ValueError("unmatched locus")
    return tags


def words(s):
    return re.findall("[a-zäöü]+", s.casefold())


def readings():
    out = {}
    with tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as tar:
        for fold in range(3):
            with tar.extractfile(f"score_look_opus_f{fold}.json") as stream:
                for rec in json.load(stream)["rows"]:
                    key = tuple(rec["key"])
                    if key in out or key[0] in HELD:
                        raise ValueError("unexpected archive key")
                    out[key] = {k: rec[k] for k in ("ref", "first", "strict")}
    if len(out) != 540:
        raise ValueError("wrong development cohort")
    return out


def inspect():
    root = DATA / "ms2930"
    steps = align(root / "argue", root / "argue_referee_sonnet")
    loci = {}
    for item, f in ts(root / "argue").items():
        for line in f.read_text().splitlines():
            key, loc, *_ = line.split("\t")
            if (item, key) in steps and steps[item, key][0].source == "page":
                loci[item, key] = span(loc)
    if set(loci) != {k for k, (s, _) in steps.items() if s.source == "page"}:
        raise ValueError("unmatched step")
    layers = layer(set.union(*loci.values()))
    second = {
        key: tuple(words(r["ref"]) != words(r[k]) for k in ("first", "strict"))
        for key, r in readings().items()
    }

    def summarize(chosen):
        out = Counter()
        unique = set.union(*chosen.values())
        for k, rows in chosen.items():
            modes = {layers[r] for r in rows} - {"–"}
            if not modes:
                raise ValueError("no text in cited span")
            label = "".join(sorted(modes))
            out[label] += 1
            out["unsupported_" + label] += int(steps[k][1].support == "no")
            out["steps"] += 1
        out["unique_M"] = sum(layers[r] == "M" for r in unique)
        expert = {r for r in unique if layers[r] == "T"}
        overlap = expert & second.keys()
        out["unique_T"] = len(expert)
        out["nontext"] = sum(layers[r] == "–" for r in unique)
        out["paired"] = len(overlap)
        for i, name in enumerate(["optical", "final"]):
            out["different_" + name] = sum(second[r][i] for r in overlap)
            out["affected_steps_" + name] = sum(
                any(second[r][i] for r in rows & overlap) for rows in chosen.values()
            )
        out["paired_addresses"] = [f"{p}.{i:02}" for p, i in sorted(overlap)]
        return dict(out)

    result = {
        item: summarize({k: v for k, v in loci.items() if k[0] == item})
        for item in sorted({k[0] for k in loci})
    }
    result["all"] = summarize(loci)
    return result


if __name__ == "__main__":
    print(json.dumps(inspect(), sort_keys=True, indent=2))
