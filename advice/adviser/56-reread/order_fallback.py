"""Separate changes on failed requests from those with both Qwen readings."""
from argparse import ArgumentParser
from pathlib import Path
import json

from compare import check, paired, summary
from evidence_score import gate
from native_score import collect


def group(choices, sizes, page, key, values):
    repeat, evidence = (key in choices[arm][page] for arm in ("repeat", "evidence"))
    check(repeat == ((page, key) in sizes))
    check(repeat or not evidence)
    if not evidence:
        check(values["evidence"] == values["strict"])
    if not repeat:
        check(values["repeat"] == values["strict"])
        return "no_request"
    return "both" if evidence else "fallback"


def evaluate(root, base, ledger):
    choices, counts, pins, sizes = gate(root, base, ledger)
    check(counts["repeat"]["read"] == 73)
    groups = {}
    changed = set()

    def observe(page, key, ref, values):
        index = (page, int(key))
        groups[index] = group(choices, sizes, page, key, values)
        if values["repeat"] != values["evidence"]:
            changed.add(index)

    rows, _, _, _ = collect(root, base, ledger, choices, sizes, observe)
    check(len(rows) == 146 and rows.keys() == groups.keys())
    result = {}
    for kind in ("both", "fallback", "no_request"):
        subset = {k:r for k,r in rows.items() if groups[k] == kind}
        result[kind] = dict(overall=summary(subset, ("strict", "repeat", "evidence")),
                            changed=len(changed.intersection(subset)),
                            paired=paired(subset, "repeat", "evidence"))
    return dict(groups=result, receipts={k:v for k,v in pins.items() if k.startswith("q4-order12-")})


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("paths", type=Path, nargs=3)
    print(json.dumps(evaluate(*(p.resolve() for p in cli.parse_args().paths)),
                     sort_keys=True, indent=2))
