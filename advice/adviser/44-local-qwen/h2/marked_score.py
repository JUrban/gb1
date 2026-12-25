"""Score marked formula positions only after a complete, offline replay."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re

from marked import ARMS, study, decode
from marked_packet import preamble, projection
from formulas import dist, expand, fnorm, plain_letters


def styles(keys):
    tokens = {x for key in keys for x in fnorm(key)}
    german = any(re.fullmatch(r"FR[A-Z]", x) for x in tokens)
    plain = any(re.fullmatch(r"[A-Z]", x) for x in tokens)
    return ("neither", "plain", "German", "both")[2*german + plain]


def compare(ref, value):
    """Same missing and style rules as scripts/probe/h6_score.py."""
    value = value.strip().strip("$ ")
    if value in ("", "?"):
        return "missing", len(ref)
    hyp = fnorm(value)
    edits = dist(ref, hyp)
    if edits == 0:
        return "exact", 0
    return ("alphabet" if plain_letters(ref) == plain_letters(hyp) else "other"), edits


def paired(rows, refs, macros):
    indexed = {(r["page"], r["row"], r["arm"]): r for r in rows}
    if not refs or len(indexed) != len(rows) or set(indexed) != {
            (*key, arm) for key in refs for arm in ARMS}:
        raise ValueError("Missing or repeated arm")
    totals = {}
    transitions = Counter()
    sensitivity = {a: Counter() for a in ARMS}
    for (p, i), keys in sorted(refs.items()):
        group = [indexed[p, i, arm] for arm in ARMS]
        if (not keys or any(len(r["expressions"]) != len(keys) for r in group)
                or group[0]["digest"] != group[1]["digest"]):
            raise ValueError("Unpaired positions")
        row = Counter(rows=1, positions=len(keys))
        for j, key in enumerate(keys):
            ref = fnorm(key)
            if not ref:
                raise ValueError("Empty key")
            row["symbols"] += len(ref)
            outcomes = []
            for arm, rec in zip(ARMS, group):
                answer = rec["expressions"][j]
                kind, edits = compare(ref, answer)
                outcomes.append(kind)
                row[arm+"_"+kind] += 1
                row[arm+"_edits"] += edits
                expanded, n = compare(ref, expand(answer, macros))
                sensitivity[arm][expanded] += 1
                sensitivity[arm]["edits"] += n
            a, b = outcomes
            transitions[a+" to "+b] += 1
            row["gained"] += int(a != "exact" and b == "exact")
            row["lost"] += int(a == "exact" and b != "exact")
        for label in ("all", f"p{p:03d}", "style_"+styles(keys)):
            totals.setdefault(label, Counter()).update(row)
    all_rows = totals["all"]
    gain = all_rows["gained"] - all_rows["lost"]
    qualified = (10*gain >= all_rows["positions"] and
                 2*all_rows["sheet_alphabet"] <= all_rows["brief_alphabet"])
    return dict(counts=totals, transitions=transitions, expanded=sensitivity, gain=gain, qualified=qualified)


def score(data, packet, dest):
    raw = (dest / "frozen.json").read_bytes()
    if sha256(raw).hexdigest() != (dest / "answers.sha256").read_text().split()[0]:
        raise ValueError("Freeze replies before evaluation")
    rows = study(packet, dest, "replay")
    questions, refs = projection(data)
    saved = decode((packet / "packet.json").read_bytes())
    if [{k: v for k, v in q.items() if k != "sha256"} for q in saved] != questions:
        raise ValueError("Marked words changed")
    result = paired(rows, refs, preamble())
    costs = {}
    for arm in ARMS:
        calls = [r["call"] for r in rows if r["arm"] == arm]
        costs[arm] = dict(failed=calls.count(None),
                          seconds=round(sum(c["seconds"] for c in calls if c), 2),
                          **{k: sum(c["usage"][k] for c in calls if c)
                             for k in ("prompt_tokens", "completion_tokens")})
    result.update(successful_calls=costs, retries=len(list((dest / "retries").glob("*.json"))))
    return result


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("data", "packet", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(score(opt.data, opt.packet, opt.out), indent=2, sort_keys=True))
