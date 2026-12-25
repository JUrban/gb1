"""Location-level scoring on the frozen local editor. Count each bad position once for recall."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from editor import RUNS, project, normalize, decode, require
from editor_control import control
from next_score import verify
from correct import pairs


def alignment(ref, words):
    bad, missing = {}, 0
    for i, j in pairs(ref, words):
        if j is None:
            missing += 1
        elif i is None:
            bad[j] = None
        elif ref[i] != words[j]:
            bad[j] = ref[i]
    return bad, missing


def performance(rows, flags, radius):
    records, found, total = [], 0, 0
    for key, (words, bad) in rows.items():
        total += len(bad)
        if not flags.get(key):
            continue
        windows = [[max(0, i-radius), min(len(words), i+radius+1)] for i in flags[key]]
        records.append(dict(n=len(words), bad=sorted(bad), windows=windows))
        found += sum(any(a <= j < b for a, b in windows) for j in bad)
    measures = control(records) if records else dict(marks=0, hits=0, hit_rate=None, expected_rate=None)
    measures["marked_rows"] = measures.pop("pages", 0)
    return dict(measures, locations=total, found=found, recall=found / total if total else None)


def score(run, editor, data):
    raw = (editor / "frozen.json").read_bytes()
    require(sha256(raw).hexdigest() == (editor / "answers.sha256").read_text().split()[0], "Not frozen")
    readings, answers, _ = verify(run, data)
    stats, flags, scored = Counter(), defaultdict(dict), {}
    for g, (pages, record) in enumerate(zip(RUNS, decode(raw), strict=True)):
        prompt, all_rows, addr = project(run, pages)
        require(record["group"] == g and sha256(prompt.encode()).hexdigest() == record["prompt_sha"]
                and prompt == (editor / f"{g}.txt").read_text(encoding="utf-8"), "Changed prompt")
        cache = decode((editor / "requests" / (record["call"]["sha256"] + ".json")).read_bytes())
        require(record["marks"] == cache["answer"]["marks"], "Changed marks")
        stats.update(displayed=len(addr), tokens_generated=record["call"]["usage"]["completion_tokens"])
        for p in pages:
            for r in readings[p]:
                ref = (r.get("text") or "").split()
                if not ref or r.get("approx"):
                    continue
                key = p, r["line"]
                words = answers["near"].get(key, {}).get("strict", r.get("lm_text") or "").split()
                require(words == all_rows[key], "Different displayed text")
                bad, missing = alignment(ref, words)
                scored[key] = words, bad
                stats.update(rows=1, ref_words=len(ref), scored_output_words=len(words),
                             missing=missing, additions=sum(v is None for v in bad.values()), locations=len(bad))
        seen = set()
        for mark in record["marks"]:
            i = mark["word_id"]
            stats["proposed"] += 1
            if i not in addr:
                stats["invalid"] += 1
                continue
            if i in seen:
                stats["duplicates"] += 1
                continue
            seen.add(i)
            p, row, index = addr[i]
            key = p, row
            if key not in scored:
                stats["unscored"] += 1
                continue
            repl = normalize(mark["replacement"]).split()
            flags[key][index] = repl
            stats["scored_marks"] += 1
            if len(repl) == 1:
                words, bad = scored[key]
                target = bad.get(index, words[index])
                stats.update(single_proposals=1, matching_target=int(repl[0] == target),
                             new_correct=int(repl[0] == target and index in bad),
                             changed_correct=int(index not in bad and repl[0] != target))
    require((stats["rows"], stats["ref_words"], stats["missing"] + stats["locations"]) == (97, 545, 188),
            "Wrong comparison set")
    exact = performance(scored, flags, 0)
    near = performance(scored, flags, 1)
    passed = (exact["marks"] >= 20 and exact["hit_rate"] >= 0.5
              and exact["hit_rate"] >= exact["expected_rate"] + 0.1)
    return dict(counts=stats, exact=exact, adjacent=near, qualified=passed)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("source", "out", "data"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(score(args.source, args.out, args.data), indent=2))
