"""Evaluate the public H29 changes and the selected proposals on a common rendering."""

import json
import subprocess

from boundary59 import COMPOUNDS, cost
from choices59 import GAPS, SECONDARY
from queries59 import PICKS
from score59 import PAGES, ROOT, apply, key, machine, sites, words

REV = "6b401e97dce2cec66645101b079405afad32ce82"


def changes():
    worker = json.loads(
        subprocess.check_output(
            ["git", "show", f"{REV}:annotations/scholar_words/N1/score_60.json"],
            cwd=ROOT,
        )
    )
    tags = {(8, 1, "13"): "axioms", (8, 9, "15"): "last"}
    d = {
        tags[(v["page"], v["row"], v["where"])]: words(v["text"])
        for v in worker["changes"]
    }
    if len(d) != 2 or len(worker["changes"]) != 2:
        raise ValueError("Unexpected decision roster")
    return d


def report():
    refs = key()
    worker = changes()
    out = {}
    for p in PAGES:
        hyp = machine(p)
        loc = sites(p, hyp)
        edits = {k: (i, j, c[0]) for k, (i, j, c) in loc.items() if k not in SECONDARY}
        before = [(i, j, worker[k]) for k, (i, j, _) in edits.items() if k in worker]
        ink = [(i, j, c[PICKS[k]]) for k, (i, j, c) in loc.items() if k in PICKS]
        compounds = [e for k, e in edits.items() if k in COMPOUNDS]
        other = [e for k, e in edits.items() if k not in COMPOUNDS | GAPS]
        procedures = {
            "base": [],
            "worker": before,
            "ink": ink,
            "worker_plus_ink": before + ink,
            "worker_plus_ink_plus_spacing": before + ink + compounds,
            "first": list(edits.values()),
            "visible_except_compounds": other,
        }
        values = {}
        for kind, change in procedures.items():
            v = apply(hyp, change)
            values[kind] = [cost(refs[p], v), cost(refs[p], v, range(1, len(v)), True)]
        out[p] = values
    return {
        "pages": out,
        "total": {
            k: [sum(v[k][j] for v in out.values()) for j in range(2)] for k in out[2]
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
