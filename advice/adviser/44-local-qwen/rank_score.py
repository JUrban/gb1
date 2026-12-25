"""Offline-only validation and aggregate evaluation of the GGUF ranker's candidates."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from statistics import median
import json
from pathlib import Path
import tarfile

from rank_reader import PILOT, ROOT, Scorer, decode, digest, inputs, require, run
from htr.rescore import rerank
from score import ARCHIVE, archived_scores, read_initial, word_edits
from summary import compare


def rank(candidates, calls):
    items = [dict(d, llm=round(score["logp"], 3)) for d, score in zip(candidates, calls, strict=True)]
    require(len(items) > 1, "Missing beam")
    language = sorted(items, key=lambda x: -x["llm"])
    full = rerank(dict(nbest=items), 0.45, 3.0)
    def value(x):
        return round(x["score"] + 0.45*x["llm"] + 3*len(x["text"].split()), 3)
    require(value(full[0]) >= value(full[1]), "Ranking mismatch")
    margins = dict(language=round(language[0]["llm"] - language[1]["llm"], 3),
                   combined=round(value(full[0])-value(full[1]), 3))
    return dict(first=items[0]["text"], language=language[0]["text"], combined=full[0]["text"]), margins


def evaluate(source, data, dest):
    require(digest(dest / "frozen.json") == (dest / "answers.sha256").read_text().split()[0],
            "Unfrozen candidates")
    scorer = Scorer.replay(dest)
    frozen = run(source, data / "lm/truecase_held.json", dest, scorer, replay=True)
    require((scorer.identity["threads"], scorer.identity["gpu_layers"]) == (12, 0), "Different reader")
    with tarfile.open(ARCHIVE) as ar:
        refs, _, _, _ = archived_scores(ar)
    read_initial(source, refs)
    errors = {m: {} for m in ("first", "language", "combined", "oracle")}
    ties, changes, sizes, rows = Counter(), Counter(), Counter(), 0
    gaps = defaultdict(list)
    for p, rows_in, _ in inputs(source):
        orig = decode((data / f"readings_blind_a1/p{p:03d}.json").read_bytes())
        require(orig["blind"] is True and "rescored" not in orig and orig["page"] == f"p{p:03d}",
                "Wrong recogniser source")
        for projected, row in zip(rows_in, orig["lines"], strict=True):
            i = row["line"]
            key = p, i
            rows += 1
            beam = row["nbest"]
            require(i == projected["line"] and [d["text"] for d in beam] ==
                    [d["text"] for d in projected["nbest"]] and not any("score0" in d for d in beam),
                    "Beam order or decoder scores changed")
            calls = frozen["pages"][str(p)]["rows"][str(i)]
            choices, margins = rank(beam, calls)
            require(choices["first"] == row["lm_text"], "Unmatched baseline")
            for m, diff in margins.items():
                gaps[m+"_all"].append(diff)
                ties[m+"_all"] += int(diff <= .01)
                if key in refs:
                    gaps[m+"_scored"].append(diff)
                    ties[m+"_scored"] += int(diff <= .01)
                changes[m+"_all"] += int(choices[m] != choices["first"])
            if key not in refs:
                continue
            ref = refs[key]["ref"]
            sizes[p] += len(ref.split())
            for m, text in choices.items():
                errors[m][key] = word_edits(ref, text)["total"]
                if text != choices["first"]:
                    changes[m+"_scored"] += 1
            errors["oracle"][key] = min(word_edits(ref, d["text"])["total"] for d in beam)
    totals = {m: sum(entries.values()) for m, entries in errors.items()}
    require((rows, len(errors["first"]), sum(sizes.values()), totals["first"]) == (87, 61, 420, 76),
            "Wrong historical totals")
    per_page = {p: {m: sum(v for (q, _), v in e.items() if q == p)
                    for m, e in errors.items()} for p in PILOT}
    wins = sum(d["first"] > d["combined"] for d in per_page.values())
    losses = sum(d["first"] < d["combined"] for d in per_page.values())
    return dict(candidates=len(scorer.calls), unique_requests=len({c["request"] for c in scorer.calls}),
                candidate_tokens=sum(c["tokens"] for c in scorer.calls), rows=rows, scored=61, reference_tokens=420,
                margins={k: dict(minimum=min(v), median=median(v)) for k, v in gaps.items()},
                near_ties=ties, changed=changes, errors=totals, by_page=per_page,
                against_first={m: compare(errors["first"], d) for m, d in errors.items() if m != "first"},
                qualified=totals["combined"] <= 70 and wins > losses)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ("source", "data", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    a = parser.parse_args()
    print(json.dumps(evaluate(a.source, a.data, a.out), indent=2))
