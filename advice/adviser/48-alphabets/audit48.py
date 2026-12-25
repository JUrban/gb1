"""Read-only diagnostic for the local H6 study, after the worker's replay gate."""

import argparse
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path

from expression48 import analyze, predict, query
from letters48 import fnorm, list_letters, manifest, packet, public


def alternatives(values):
    """Only model symbols enter the proposal. Preserve punctuation and positions."""
    ids = [i for i, v in enumerate(values) if re.fullmatch(r"(?:FR)?[A-Z]", v)]
    if len(ids) < 2 or any(re.fullmatch(r"SC[A-Za-z]", v) for v in values):
        return None
    x = analyze(0, values)
    q = query(x, True)
    if q is None:
        return None

    def assign(style):
        assigned = predict(x, True, style)
        symbols = list(values)
        for i, name, letter_style in zip(ids, x.base, assigned, strict=True):
            symbols[i] = ("FR" if letter_style == "fraktur" else "") + name
        return symbols

    return assign(x.truth[q]), assign("plain"), assign("fraktur")


def tally(keys, answers):
    stats = Counter(
        positions=0,
        exact=0,
        eligible=0,
        changed=0,
        repaired=0,
        broken=0,
        both_wrong=0,
        possible_repairs=0,
        possible_without_change_signal=0,
    )
    for key, text in zip(keys, answers, strict=True):
        expected = fnorm(key)
        if not expected:
            raise ValueError("empty target")
        answer = fnorm(text.strip().strip("$ "))
        exact = answer == expected
        stats["positions"] += 1
        stats["exact"] += int(exact)
        proposals = alternatives(answer)
        if proposals is None:
            continue
        stats["eligible"] += 1
        first, plain, german = proposals
        possible = not exact and expected in (plain, german)
        stats["possible_repairs"] += int(possible)
        if first == answer:
            stats["possible_without_change_signal"] += int(possible)
            continue
        stats["changed"] += 1
        stats[
            "broken" if exact else "repaired" if first == expected else "both_wrong"
        ] += 1
    return stats


def audit(data, folder, dest):
    # Lazy import. The worker's study() runs VerifyCache only, without calling a model.
    from marked import decode
    from marked_score import ARMS, score

    result = score(data, folder, dest)
    frozen = (dest / "frozen.json").read_bytes()
    if sha256(frozen).hexdigest() != (dest / "answers.sha256").read_text().split()[0]:
        raise ValueError("changed after replay")
    rows = decode(frozen)
    _, refs = packet.projection(data)
    m = manifest()
    if list_letters(m, public(m)) != list_letters(m, refs):
        raise ValueError("public and local capitals differ")
    totals = {arm: Counter() for arm in ARMS}
    seen = set()
    for row in rows:
        rid = row["page"], row["row"]
        arm = row["arm"]
        if (rid, arm) in seen:
            raise ValueError("duplicate row")
        seen.add((rid, arm))
        totals[arm].update(tally(refs[rid], row["expressions"]))
    for arm, c in totals.items():
        if (
            c["positions"] != 76
            or c["exact"] != result["counts"]["all"][arm + "_exact"]
        ):
            raise ValueError("baseline disagrees")
        c["exact_after"] = c["exact"] + c["repaired"] - c["broken"]
    return totals


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for name in ("data", "packet", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(audit(args.data, args.packet, args.out), indent=2))
