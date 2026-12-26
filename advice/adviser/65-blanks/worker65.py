"""Optional aggregate audit on the worker's completed H37 development run only.

Usage from repository root, in the scoring environment:
python -B advice/adviser/65-blanks/worker65.py MASKED_OUT [--pair-key PAIRS_OUT/key.json]
"""

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

from ceiling65 import minimum, probe
from panels65 import key_1927, words

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from ms1927 import collate as C
from scholar_loop import read_changes


def read(path):
    return json.loads(path.read_text())


def pairs(records):
    out = {}
    for item in records.values():
        if item["ms"] == "1927" and item["source"] == "dev" and item["sub"] == "word":
            key = (item["page"], item["tid"])
            assert key not in out and 1 <= key[0] <= 10 and item["right"] != item["x"]
            out[key] = (item[item["x"]], item[item["right"]])
    return out


def same(old, change):
    def norm(w):
        return " ".join(
            re.sub(r"[^a-zäöüß0-9 ]", "", re.sub(r"<[^>]+>", "", w).lower()).split()
        )

    return bool(
        change and change["verdict"] == "change" and norm(change["new"]) == norm(old)
    )


def block(ref, pages, alternatives):
    """Page entries include full tokens, own ids, the hidden list and first decisions."""
    hyp = []
    flags = {}
    out = Counter()
    for page, tokens, ids, hidden, first in pages:
        starts = {}
        projected = []
        for i, t in enumerate(tokens):
            part = C.wordlist([t])
            if len(part) == 1:
                starts[i] = len(hyp) + len(projected)
            projected.extend(part)
        assert projected == C.wordlist(tokens)
        hyp.extend(projected)
        for tid in hidden:
            out["hidden"] += 1
            i = ids[tid]
            if i not in starts:
                out["excluded_zero_or_multi"] += 1
                continue
            j = starts[i]
            assert j not in flags
            flags[j] = (
                same(tokens[i]["text"], first.get(tid)),
                alternatives.get((page, tid)),
            )
    e, required, repairable = probe(ref, hyp, True, 2)
    assert C.S.pieces(ref, hyp, 2, 15)[0] == e
    out.update(errors=e, ref=len(ref))
    for j, (repeat, pair) in flags.items():
        kind = (
            "required"
            if (required >> j) & 1
            else "repairable"
            if (repairable >> j) & 1
            else "no single repair"
        )
        out[kind] += 1
        if repeat:
            out[kind + " repeated"] += 1
        if pair:
            old, alt = map(words, pair)
            assert old == [hyp[j]] and len(alt) == 1
            out[kind + " paired"] += 1
            out[kind + " paired repeated"] += repeat
            if e > minimum(
                ref, hyp[:j] + alt + hyp[j + 1 :], set(), excerpt=True, cuts=2
            ):
                assert kind == "repairable"
                out["paired draft helps"] += 1
                out["paired draft helps on repeats"] += repeat
    for lo, hi in ((1, 1), (0, 1), (1, 2), (0, 2)):
        out[f"gain_{lo}{hi}"] += e - minimum(
            ref, hyp, set(flags), lo, hi, excerpt=True, cuts=2
        )
    return out


def audit(directory, pair_key):
    if os.environ.get("GB_NO_1927"):
        raise RuntimeError("Evaluation process only.")
    folders = read(directory / "readers/index.json")
    assert sorted(x["reader"] for x in folders) == ["d01", "d02", "d03"]
    (spec,) = {(x["run"], x["map"]) for x in folders}
    C.setup(*spec, key=False)
    keys = key_1927(worker=True)
    C.a.nums = [*keys, 12]
    alternatives = pairs(read(pair_key)) if pair_key else {}
    issued = {}
    for x in folders:
        assert x["variant"] == "masked"
        reader = x["reader"]
        hidden = read(directory / "masked" / f"{reader}.json")
        for p in x["pages"]:
            n = p["name"]
            assert n not in issued and 1 <= p["number"] <= 10
            first = {}
            for c in read_changes(directory / "readers" / reader / p["pid"]):
                if not c["ins"]:
                    first.setdefault(c["id"], c)
            issued[n] = (
                p["number"],
                read(directory / "base" / f"{n}.json"),
                read(directory / "ids" / f"{n}.json"),
                hidden[n],
                first,
            )
    assert sorted(x[0] for x in issued.values()) == list(range(1, 11))
    out = Counter()
    for b, (_, ref) in keys.items():
        # Mirror maskscore's frozen context outside the selected units.
        pages = [
            issued[n] if n in issued else (None, C.base(n), {}, [], {})
            for n in C.block_pages(b)
        ]
        out.update(block(ref, pages, alternatives))
    published = read(directory / "maskscore.json")
    assert (
        out["hidden"] == published["hidden words"]
        and out["errors"] == published["word differences before"]
    )
    if not out["excluded_zero_or_multi"]:
        assert out["required"] == published["hidden words the chain has right"]
        assert (
            out["repairable"] + out["no single repair"]
            == published["hidden words the chain has wrong"]
        )
        assert out["required repeated"] == published["chain right: the chain's word"]
        assert (
            out["repairable repeated"] + out["no single repair repeated"]
            == published["chain wrong: the chain's word"]
        )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--pair-key", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.directory, args.pair_key), indent=2, sort_keys=True))
