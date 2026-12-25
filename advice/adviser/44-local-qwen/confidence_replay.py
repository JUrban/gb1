"""Reproduce the table subset using the production line renderer and its stored words."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import tarfile

from confidence_audit import TARGETS, decode, pairs, require, score, visibility
from correct import corrected_line


def sample(line, answer, reference, cal):
    rendered = corrected_line(line, answer, cal)
    if rendered is None:
        return []
    tokens = rendered["text"].split()
    matches = {j: i for i, j in pairs(reference, tokens) if j is not None}
    result = []
    for j, word in enumerate(rendered["words"]):
        require(word["tok"] == tokens[j], "inconsistent destination")
        if word["cat"].split()[0] in {"kept", "undeclared"}:
            continue
        idx = matches[j]
        hit = int(idx is not None and reference[idx] == word["tok"])
        result.append((hit, word["p"]))
    return result


def verify(data, pilot, later, counts):
    with redirect_stdout(sys.stderr):
        versions, raw = visibility.collect(data, pilot, later)
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    keys = {k: v["ref"] for k, v in refs.items()}
    continuation = {(p, r["line"]): r["text"] for p in TARGETS for r in raw[p]
                    if (r.get("text") or "").strip() and not r.get("approx")}
    table = decode((score.ROOT/"config/corrector_calibration.json").read_bytes())
    for arm, folder in (("pilot", pilot/"b2048"), ("near", later/"near"), ("far", later/"far")):
        pages = {}
        matched = []
        for (page, line), reference in (keys if arm == "pilot" else continuation).items():
            if page not in pages:
                obj = decode((folder/f"passes/text/answers/p{page:03d}.json").read_bytes())
                pages[page] = {int(i): v for i, v in obj["rows"].items()}
            rec = versions[arm][page, line]
            answer = dict(pages[page].get(line, {}), strict=rec["strict"])
            matched += sample({"lm_text": rec["first"]}, answer, reference.split(), table)
        n = len(matched)
        total = sum(y for y, _ in matched)
        mean = round(sum(p for _, p in matched)/n, 6)
        brier = round(sum((p-y)**2 for y, p in matched)/n, 6)
        prior = counts["panels"][arm]["paired"]
        require((n, total) == (prior["n"], prior["hits"]) and
                prior["table"] == dict(mean=mean, brier=brier), "different calibration membership")
        print(arm, total, "of", n, "mean", mean, "Brier", brier)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("data", "pilot", "later", "counts"):
        p.add_argument("--"+name, type=Path, required=True)
    opt = p.parse_args()
    verify(opt.data, opt.pilot, opt.later, json.loads(opt.counts.read_bytes()))
