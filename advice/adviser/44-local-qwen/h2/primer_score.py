"""Blind offline verification of all guide requests before accessing target labels."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from evaluate import ROOT, references, summary, verify
from primer import ARMS, TARGET, cases, decode, restore, study
from symbols import align, tokens

sys.path.insert(0, str(ROOT / "src"))
from formulas import fnorm, plain_letters


def style(s, plain=False):
    # Explicit conventions in annotations/formulas/README.md. Never load an edition.
    s = re.sub(r"\\fr([A-Z])(?![A-Za-z])", r"\\mathfrak{\1}", s)
    s = re.sub(r"\\seq(?![A-Za-z])", r"\\to", s)
    values = fnorm(s)
    return tuple(plain_letters(values) if plain else values)


def styled_exact(expected, observed, plain):
    # An empty normalisation cannot constitute an exact match.
    ref = [style(s, plain) or (object(),) for s in expected]
    hyp = [style(s, plain) or (object(),) for s in observed]
    return align(ref, hyp)["exact"]


def extra_counts(rows, refs, examples):
    labels = {tokens(e) for e in examples if tokens(e)}
    total = Counter()
    for r in rows:
        key = r["page"], r["row"]
        total["failed"] += int(bool(r.get("failure")))
        total["completion_tokens"] += r["call"]["usage"]["completion_tokens"] if r.get("call") else 0
        if key not in refs:
            continue
        ref = refs[key][2]
        out = r["expressions"]
        have = Counter(tokens(x) for x in ref)
        guesses = Counter(tokens(x) for x in out)
        total.update(shared_exact=styled_exact(ref, out, False),
                     plain_exact=styled_exact(ref, out, True),
                     guide_occurrences=sum(guesses[k] for k in labels),
                     guide_excess=sum((guesses-have)[k] for k in labels),
                     blank=sum(not tokens(x) for x in out),
                     nonprinting=sum(not x.isprintable() for x in out))
    return dict(total)


def results(rows, old, refs, examples):
    groups = {"large": [r for r in old if r["page"] in TARGET]}
    groups.update({arm: [r for r in rows if r["arm"] == arm] for arm in ARMS})
    expected = {(p, i) for p, i, _ in cases()}
    if not set(refs) <= expected or not refs:
        raise ValueError("Unexpected target references")
    totals = {}
    for arm, group in groups.items():
        if len(group) != len(expected) or {(r["page"], r["row"]) for r in group} != expected:
            raise ValueError("Unpaired inputs")
        result = summary(group, refs)
        counts = result["totals"]
        totals[arm] = dict(unlabelled=result["unlabelled"], overall=dict(counts["all"]),
                           by_page={p: dict(counts[f"page_{p}"]) for p in TARGET},
                           **extra_counts(group, refs, examples))
    original, text, sheet = (totals[k]["overall"] for k in ("large", *ARMS))
    if not original["rows"] == sheet["rows"] == text["rows"] == len(refs):
        raise ValueError("Missing scored rows")
    gain = sheet["exact"] - text["exact"]
    return dict(arms=totals, exact_gain=gain, edits_saved=text["edits"]-sheet["edits"],
                qualified=gain >= 4 and sheet["exact"] >= original["exact"] and sheet["edits"] < text["edits"])


def score(data, dest, control):
    raw = (dest / "frozen.json").read_bytes()
    if sha256(raw).hexdigest() != (dest / "answers.sha256").read_text().split()[0]:
        raise ValueError("Guide replies must be frozen first")
    rows = study(data, dest, "replay")
    old = verify(data, control)
    if {r["arm"] for r in old} != {"large"}:
        raise ValueError("Expected the enlarged baseline")
    refs = references(ROOT / "annotations/formulas", TARGET)
    labels = decode((dest / "examples.json").read_bytes())["labels"]
    report = results(rows, old, refs, [s for group in labels for s in restore(group, "large")])
    report["retry_count"] = len(list((dest / "retries").glob("*.json")))
    return report


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ("data", "out", "large"):
        parser.add_argument("--"+key, type=Path, required=True)
    opt = parser.parse_args()
    print(json.dumps(score(opt.data, opt.out, opt.large), indent=2))
