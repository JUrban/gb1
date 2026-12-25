"""Frozen four-page review selection by expected word edit distance."""
from argparse import ArgumentParser
import json
from math import exp, fsum, isfinite
from pathlib import Path
import tarfile

from rank_reader import Scorer, decode, digest, inputs, require, run, save_new
from qwen_text import restore_spacing
import score
from summary import compare

BUDGET = 18
CRITERIA = ("beam", "combined", "length", "change")


def distance(a, b):
    return score.word_edits(a, b)["total"]


def risk(words, values, draft):
    """First minimum on exact ties. Subtract the maximum before exponentiating."""
    require(len(words) == len(values) > 0 and all(map(isfinite, values)), "invalid beam")
    top = max(values)
    weights = [exp(v-top) for v in values]
    def loss(text):
        return fsum(w * distance(text, t) for w, t in zip(weights, words)) / fsum(weights)
    return min(range(len(words)), key=lambda i: loss(words[i])), loss(draft)


def decide(beam, calls, strict):
    words = [b["text"] for b in beam]
    raw = [b["score"] for b in beam]
    combined = [b["score"] + .45*round(c["logp"], 3) + 3*len(b["text"].split())
                for b, c in zip(beam, calls, strict=True)]
    best = max(range(len(words)), key=combined.__getitem__)
    i, r = risk(words, raw, strict)
    j, s = risk(words, [round(x, 3) for x in combined], strict)
    return dict(pick=dict(first=0, combined=best, mbr_beam=i, mbr_combined=j),
                priority=dict(beam=r, combined=s, length=len(strict.split()),
                              change=distance(words[0], strict)),
                inside=strict in words)


def selection(rows):
    return {c: sorted(rows, key=lambda k: (-rows[k]["priority"][c], k))[:BUDGET] for c in CRITERIA}


def project(data, pilot, rank):
    """Only numeric decoder scores are taken from the old full-page files."""
    require(digest(rank / "frozen.json") == (rank / "answers.sha256").read_text().split()[0],
            "rank seal changed")
    source = pilot / "readings"
    f = run(source, data / "lm/truecase_held.json", rank, Scorer.replay(rank), replay=True)
    require(f["identity"]["threads"] == 12 and f["identity"]["gpu_layers"] == 0, "wrong scorer")
    initial, _ = score.read_initial(source, {})
    answers = score.read_pages(pilot / "b2048/passes/text/answers", "text")
    strict, hashes = score.parse_answers(answers, "text", initial)
    beams, drafts = {}, {}
    decisions = {}
    for p, projected, _ in inputs(source):
        original = decode((data / f"readings_blind_a1/p{p:03d}.json").read_bytes())
        require(original["blind"] is True and "rescored" not in original and
                original["page"] == f"p{p:03d}", "wrong decoder file")
        for r, numeric in zip(projected, original["lines"], strict=True):
            i = r["line"]
            key = p, i
            require(i == numeric["line"] and key not in decisions and
                    [b["text"] for b in r["nbest"]] == [b["text"] for b in numeric["nbest"]]
                    and r["lm_text"] == r["nbest"][0]["text"], "beam mismatch")
            beam = [dict(text=b["text"], score=v["score"])
                    for b, v in zip(r["nbest"], numeric["nbest"], strict=True)]
            beams[key] = [b["text"] for b in beam]
            first = r["lm_text"]
            drafts[key] = restore_spacing(first, strict.get(key, {}).get("strict", first))
            decisions[key] = decide(beam, f["pages"][str(p)]["rows"][str(i)], drafts[key])
    require(len(initial) == len(decisions) == 87, "missing row")
    selected = selection(decisions)
    freeze = dict(rank=digest(rank / "frozen.json"), strict=hashes,
                  rows={f"{p}.{i}": v for (p, i), v in decisions.items()},
                  selected={c: [list(k) for k in keys] for c, keys in selected.items()})
    return freeze, decisions, selected, beams, drafts


def evaluate(decisions, selected, beams, drafts, pilot):
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    score.read_initial(pilot / "readings", refs)
    errors = {m: {} for m in ("first", "combined", "strict", "mbr_beam", "mbr_combined", "oracle", "union")}
    counts = {}
    for key, r in refs.items():
        counts[key] = len(r["ref"].split())
        values = [distance(r["ref"], w) for w in beams[key]]
        for m, i in decisions[key]["pick"].items():
            errors[m][key] = values[i]
        errors["strict"][key] = distance(r["ref"], drafts[key])
        errors["oracle"][key] = min(values)
        errors["union"][key] = min(min(values), errors["strict"][key])
    totals = {m: sum(d.values()) for m, d in errors.items()}
    require((len(refs), sum(counts.values()), *(totals[m] for m in ("first", "combined", "strict", "oracle")))
            == (61, 420, 76, 79, 66, 42), "unmatched baseline")
    review = {}
    for c, keys in selected.items():
        scored = [k for k in keys if k in refs]
        first, strict = ({k: errors[m][k] for k in scored} for m in ("first", "strict"))
        review[c] = dict(selected=len(keys), scored=len(scored), tokens=sum(counts[k] for k in scored),
                         errors=sum(strict.values()), rows_with_error=sum(v > 0 for v in strict.values()),
                         **compare(first, strict))
    base = review["beam"]["gross_cost"]
    outside = [k for k in decisions if not decisions[k]["inside"]]
    better = [k for k in refs if errors["strict"][k] < errors["oracle"][k]]
    require(set(better) <= set(outside), "inconsistent oracle")
    comparisons = {}
    for m, baseline in (("strict", "first"), ("mbr_beam", "first"),
                        ("mbr_combined", "combined"), ("mbr_combined", "first")):
        result = compare(errors[baseline], errors[m])
        if m != "strict":
            def changed(k):
                pick = decisions[k]["pick"]
                return beams[k][pick[m]] != beams[k][pick[baseline]]
            result.update(changed_all=sum(map(changed, decisions)), changed_scored=sum(map(changed, refs)))
        comparisons[m + "_vs_" + baseline] = result
    return dict(rows=len(decisions), scored=len(refs), tokens=sum(counts.values()), errors=totals,
                review=review, comparisons=comparisons, outside=len(outside),
                outside_scored=len(set(outside) & set(refs)), better_than_beam=len(better),
                savings_beyond_beam=totals["oracle"]-totals["union"],
                qualified=all(review[c]["scored"] >= 12 for c in ("beam", "length", "change"))
                and all(base >= review[c]["gross_cost"] + 3 for c in ("length", "change")))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("freeze", "score"))
    for name in ("data", "pilot", "rank", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    a = parser.parse_args()
    path = a.out / "selected.json"
    frozen, *result = project(a.data, a.pilot, a.rank)
    if a.step == "freeze":
        save_new(path, frozen)
        print("Frozen", len(frozen["rows"]), "lines,", digest(path))
    else:
        require(digest(path) == (a.out / "answers.sha256").read_text().split()[0]
                and decode(path.read_bytes()) == frozen, "selection changed")
        print(json.dumps(evaluate(*result, a.pilot), indent=2))
