"""Count local transfer progress from metadata only. Never open replies or readings."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from transfer import load, order, require
from transfer_qwen import ALIAS, BUDGET, sha, template

# Optical preflight counts. Each decision covers between one and five target rows.
PLAN = {"A": (496, 2262), "B": (300, 1363)}
STATUSES = ("read", "validation", "invalid", "length")


def digest(s):
    return isinstance(s, str) and bool(re.fullmatch(r"[a-f0-9]{64}", s))


def inventory(path):
    return {f.stem for f in path.glob("*.json") if f.is_file()}


def progress(folder, pages, groups, targets, sealed):
    # Atomic, append-only files. Observe dependants first so concurrent publication
    # cannot create false missing-dependency alarms.
    best, strict, calls = (inventory(folder / k) for k in ("best", "strict", "calls"))
    require(best <= strict <= calls <= pages, "page inventory mismatch")
    by_status = {k: 0 for k in STATUSES}
    retries, expected = 0, set()
    ids = inventory(folder / "decisions")
    for key in ids:
        require(digest(key), "invalid decision filename")
        rec = load(folder / "decisions" / (key + ".json"))
        require(isinstance(rec, dict) and set(rec) == {"group", "targets", "status", "retry", "call"}
                and rec["group"] == key and type(rec["retry"]) is bool, "invalid decision")
        rows, status, call = rec["targets"], rec["status"], rec["call"]
        require(isinstance(rows, list) and 1 <= len(rows) <= 5 and
                all(isinstance(r, str) and re.fullmatch(r"[0-9]{2,}", r) for r in rows) and
                len(set(rows)) == len(rows) and status in STATUSES, "invalid decision targets or status")
        if status in ("length", "invalid"):
            require(call is None and (status != "length" or rec["retry"]), "invalid failure")
        else:
            require(isinstance(call, dict) and set(call) == {"record", "sha256"} and
                    all(digest(v) for v in call.values()), "invalid cache reference")
            expected.add(call["sha256"])
        retries += rec["retry"]
        by_status[status] += len(rows)
    requests = inventory(folder / "requests")
    require(expected <= requests and all(digest(s) for s in requests), "missing or invalid request")
    pending = groups - len(ids)
    remaining = targets - sum(by_status.values())
    require(0 <= pending <= remaining <= pending * 5, "inconsistent remaining groups")
    if sealed:
        require(best == pages and not pending and requests == expected, "incomplete sealed inventory")
    return dict(pages_written=len(best), pages_planned=len(pages), groups_decided=len(ids),
                groups_pending=pending, retries=retries, rows=by_status, targets_pending=remaining,
                fallback_rows=sum(by_status[k] for k in STATUSES if k != "read"),
                unlinked_requests=len(requests - expected))


def report(folder, optical_digest):
    require(digest(optical_digest), "expected independent digest of optical seal")
    info = load(folder / "inputs.json")
    require(info == dict(model=ALIAS, input_sha256=optical_digest, prompt=sha(template().encode()),
                         budget=BUDGET, spacing=True, context="page", n_alts=8, batch=5,
                         targets=sum(t for _, t in PLAN.values()), calls=sum(g for g, _ in PLAN.values())),
            "unexpected run settings")
    seal = folder / "sealed.json"
    sealed = seal.is_file()
    if sealed:
        manifest = load(seal)
        require(isinstance(manifest, dict) and list(manifest) == order() and
                all(isinstance(v, dict) and set(v) == {"calls", "strict", "best"} and
                    all(digest(h) for h in v.values()) for v in manifest.values()), "invalid seal inventory")
    return dict(seal_present=sealed, volumes={
        v: progress(folder / v, {p for p in order() if p[0] == v}, g, t, sealed)
        for v, (g, t) in PLAN.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--digest", required=True)
    a = parser.parse_args()
    print(json.dumps(report(a.out, a.digest), indent=2))
