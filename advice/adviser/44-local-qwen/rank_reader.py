"""Rescore only the four projected A1 development pages. Freeze before evaluation."""
from argparse import ArgumentParser
from pathlib import Path
import time
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from htr.gguf import Scorer, digest
from htr.rescore import written
from edition import machine
from fold1 import PILOT, TEST, require
from qwen_local import decode, save_new

WEIGHTS = "77b6d9473c21d3071476250f93e4e582efc025b800e0c50af394812232838ea8"


def inputs(source):
    for p in PILOT:
        path = source / f"p{p:03d}.json"
        data = decode(path.read_bytes())
        require(set(data) == {"page", "blind", "model", "heldout", "lines"}
                and data["blind"] is True and data["page"] == path.stem
                and data["model"].endswith("f2_joint_a1_p1r6z_s1/last.pt")
                and set(PILOT + TEST).issubset(data["heldout"]), "Wrong A1 projection")
        for r in data["lines"]:
            require(set(r) <= {"line", "nbest", "lm_text", "greedy"}
                    and len(r["nbest"]) > 1 and all(set(e) == {"text"} for e in r["nbest"]),
                    "Unexpected projected row")
        yield p, data["lines"], digest(path)


def run(source, table, dest, scorer, replay=False):
    require(scorer.identity["weights_sha256"] == WEIGHTS, "Wrong Qwen GGUF")
    pages = list(inputs(source))
    require(sum(len(rows) for _, rows, _ in pages) == 87 and
            sum(len(r["nbest"]) for _, rows, _ in pages for r in rows) == 1728, "Unexpected input counts")
    require(table.name == "truecase_held.json", "Need the original dev/test exclusion table")
    machine._CACHE["tc"] = decode(table.read_bytes())
    summary = dict(identity=scorer.identity, table_sha256=digest(table), pages={})
    start = time.monotonic()
    for p, rows, sha in pages:
        prev = []
        answers = {}
        for r in rows:
            key = str(r["line"])
            require(key not in answers, "Duplicate row")
            items = r["nbest"]
            old = len(scorer.calls)
            scorer.logprobs(written(" ".join(prev[-2:])), [written(d["text"]) for d in items])
            answers[key] = scorer.calls[old:]
            require(len(answers[key]) == len(items), "Incomplete scores")
            if items[0]["text"].strip():
                prev.append(items[0]["text"])
            if not replay:
                print(f"Page {p}, rows {len(answers)}, scores {len(scorer.calls)}, {time.monotonic()-start:.1f} s",
                      flush=True)
        summary["pages"][str(p)] = dict(input_sha256=sha, rows=answers)
    path = dest / "frozen.json"
    if not replay and not path.exists():
        save_new(path, summary)
    require(decode(path.read_bytes()) == summary, "Scores differ from freeze")
    return summary


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ("source", "table", "out", "gguf", "helper"):
        parser.add_argument("--"+key, type=Path, required=True)
    opt = parser.parse_args()
    with Scorer(opt.gguf, opt.helper, opt.out, threads=12, layers=0, expected_sha256=WEIGHTS) as client:
        run(opt.source, opt.table, opt.out, client)
