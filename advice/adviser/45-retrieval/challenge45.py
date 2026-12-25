"""Optional blinded image challenge for the local reader in kit 44."""

import argparse
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import probe45 as t

gm = t.gm
task = t.abstain


def design(gallery):
    _, triples = t.setup(gallery)
    names = [a for group in triples for a, q in group]
    score, width = t.metrics(gallery)
    cases = []
    for block in triples:
        for correct, q in block:
            pool = t.alternatives(q, correct, names, width)
            shuffled = sorted(pool, key=lambda e: t.digest(["45", q, e]))
            if not t.pick(shuffled):
                continue
            for arm, order in [
                ("shuffle", shuffled),
                ("pixels", sorted(shuffled, key=lambda e: -score(q, e)[1])),
            ]:
                a, b = t.pick(order)
                for present in [False, True]:
                    x = correct if present else b
                    for l, r in [(x, a), (a, x)]:
                        cases.append(
                            {
                                "arm": arm,
                                "query": q,
                                "present": present,
                                "correct": correct,
                                "left": l,
                                "right": r,
                                "clipped": False,
                            }
                        )
    if not cases:
        raise ValueError("empty design")
    return cases


def manifest(gallery, folder=None):
    cases = design(gallery)
    images = {}
    for c in cases:
        data = task.render(gallery, c)
        key = sha256(data).hexdigest()
        images[key] = data
        c["digest"] = key
    # Use the exact same greedy decision for any shared sheet.
    order = sorted(images, key=lambda k: t.digest(["challenge", k]))
    if folder:
        for i, k in enumerate(order):
            (folder / f"{i:04d}.png").write_bytes(images[k])
    return {"cases": cases, "order": order}


def prepare(gallery, dest):
    if dest.resolve().is_relative_to(t.KITS.parents[1]):
        raise ValueError("private output directory outside checkout required")
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    sheets = dest / "sheets"
    sheets.mkdir()
    key = manifest(gallery, sheets)
    gm.save_new(dest / "private-key.json", key)
    return {"cases": len(key["cases"]), "distinct_sheets": len(key["order"])}


def report(key, replies):
    from abstain_score import classify

    if [ans["digest"] for ans in replies] != key["order"]:
        raise ValueError("missing or reordered replies")
    if len({ans["call"]["sha256"] for ans in replies}) != len(replies):
        raise ValueError("repeated request")
    lookup = {ans["digest"]: ans for ans in replies}
    groups = defaultdict(list)
    for case in key["cases"]:
        groups[case["arm"], case["present"]].append(case)
    out = {}
    accepted = {}
    for arm in ["shuffle", "pixels"]:
        out[arm] = {}
        for present in [False, True]:
            rows = groups[arm, present]
            answers = [lookup[row["digest"]] for row in rows]
            out[arm]["present" if present else "absent"] = classify(rows, answers)
            if not present:
                by_query = defaultdict(list)
                for row, answer in zip(rows, answers, strict=True):
                    by_query[row["query"]].append(row.get(answer["choice"]))
                accepted[arm] = {
                    q for q, (a, b) in by_query.items() if a is not None and a == b
                }
    a, b = accepted["shuffle"], accepted["pixels"]
    out["absent_wrong_changes"] = {
        "added": len(b - a),
        "removed": len(a - b),
        "both": len(a & b),
    }
    out["distinct_requests"] = len(replies)
    return out


def score(gallery, dest):
    key = gm.decode((dest / "private-key.json").read_bytes())
    if key != manifest(gallery):
        raise ValueError("changed design or image")
    return report(key, gm.decode((dest / "frozen.json").read_bytes()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prepare", "read", "score"])
    ap.add_argument("dest", type=Path)
    ap.add_argument("--gallery", type=Path)
    a = ap.parse_args()
    if a.step == "read":
        count = len(list((a.dest / "sheets").glob("*.png")))
        if not 0 < count <= 1152:
            raise ValueError("unexpected sheet count")
        gm.read_sheets(
            a.dest, gm.Server(gm.PORT, gm.ALIAS), count, task.PROMPT, task.SCHEMA
        )
    elif a.gallery is None:
        ap.error("gallery required")
    else:
        fn = prepare if a.step == "prepare" else score
        print(json.dumps(fn(a.gallery, a.dest), indent=2))
