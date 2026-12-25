"""Offline-only fold 2 evaluation of numbered line choices and a rank permutation control."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

from forward2 import PAGES, choice, decode, design, prepared, require, run, sources
from page_bootstrap import bootstrap
from score import word_edits
from summary import compare


def permutation(costs, ranks):
    """Expected total cost over permutations of selected ranks, unscored targets included."""
    require(set(costs) == set(ranks), "unpaired ranks")
    groups = defaultdict(list)
    for k, values in costs.items():
        rank = ranks[k]
        require(values and type(rank) is int and 0 <= rank < len(values), "invalid index")
        groups[(k[0], len(values))].append(k)
    mean = Fraction()
    fixed = 0
    for keys in groups.values():
        freq = Counter(ranks[k] for k in keys)
        fixed += (len(freq) == 1)*len(keys)
        mean += Fraction(sum(costs[k][r]*n for k in keys for r, n in freq.items()), len(keys))
    return mean, len(groups), fixed


def checked_page(packet, out, p):
    spec = design(packet, p)
    saved = decode((out/f"forward/pages/p{p:03d}.json").read_bytes())
    if not spec:
        require(saved["status"] == "empty", "no eligible row")
        return {}, Counter(empty_pages=1)
    first, options, _ = spec
    failed = saved["status"] != "read"
    if failed:
        ranks = dict.fromkeys(first, "1")
    else:
        call, = saved["calls"]
        raw = out/"forward/requests"/(call["sha256"]+".json")
        ranks = decode(raw.read_bytes())["answer"]
    require(choice.chosen(first, options, ranks) == saved["selection"], "rank and text disagree")
    bundle = {}
    for key, text in first.items():
        variants = [choice.restore_spacing(text, s) for s in options[key].values()]
        require(variants[0] == text, "first changed")
        bundle[int(key)] = (int(ranks[key])-1, variants)
    calls = saved["calls"]+saved["failures"]
    require(len(calls) in (1, 2), "missing request")
    usage = Counter(failed=int(failed), requests=len(calls), retries=len(calls)-1)
    for c in calls:
        usage.update(prompt=c["usage"]["prompt_tokens"], generated=c["usage"]["completion_tokens"])
    return bundle, usage


def qualifies(comparison, improved, worsened, margin):
    return (comparison["saved"] >= 15 and improved > worsened and
            comparison["gross_saved"] >= 2*comparison["gross_cost"] and margin >= 10)


def evaluate(packet, out, data):
    require(sha256((out/"frozen.json").read_bytes()).hexdigest() ==
            (out/"answers.sha256").read_text().split()[0], "wrong seal")
    with redirect_stdout(sys.stderr):
        run(packet, out, choice.Client(True))
    source_hashes = decode((packet/"sources.json").read_bytes())
    require(set(source_hashes) == {str(p) for p in PAGES}, "wrong source set")
    choices, usage = {}, Counter()
    for p in PAGES:
        choices[p], calls = checked_page(packet, out, p)
        usage.update(calls)
    counts, first, final, costs, ranks = Counter(), {}, {}, {}, {}
    sizes = Counter()
    for p, rows, digest in sources(data):
        require(source_hashes[str(p)] == digest and prepared(p, rows).encode() ==
                (packet/f"pages/p{p:03d}.txt").read_bytes(), "changed projection")
        for r in rows:
            i = r["line"]
            k = p, i
            ref = (r.get("text") or "").strip() if not r.get("approx") else ""
            base = r.get("lm_text") or ""
            target = i in choices[p]
            rank, alts = choices[p].get(i, (0, [base]))
            require(base == alts[0], "different first")
            loss = [word_edits(ref, text)["total"] if ref else 0 for text in alts]
            counts.update(rows=1, targets=int(target), switches=int(base != alts[rank]),
                          nonfirst_rank=int(rank != 0))
            if target:
                ranks[k], costs[k] = rank, loss
            if ref:
                first[k], final[k] = loss[0], loss[rank]
                sizes[p] += len(ref.split())
                counts.update(scored_targets=int(target), scored_switches=int(base != alts[rank]))
    require((len(PAGES), len(costs), len(first), sum(sizes.values()), sum(first.values())) ==
            (25, 334, 189, 1093, 321), "unexpected panel")
    mean, strata, fixed = permutation(costs, ranks)
    mean += sum(v for k, v in first.items() if k not in costs)
    delta = compare(first, final)
    saved = [sum(first[k]-final[k] for k in first if k[0] == p) for p in PAGES]
    require(sum(saved) == delta["saved"] and set(sizes) <= set(PAGES), "page support mismatch")
    improved = sum(s > 0 for s in saved)
    worsened = sum(s < 0 for s in saved)
    margin = mean-sum(final.values())
    weights = [sizes[p] for p in PAGES]
    ci, redraws = bootstrap(saved, weights)
    return dict(pages=len(PAGES), coverage=counts, usage=usage, scored=len(first), tokens=sum(sizes.values()),
                first=sum(first.values()), errors=sum(final.values()), delta=delta,
                better_pages=improved, worse_pages=worsened, unchanged_pages=saved.count(0)-weights.count(0),
                unscored_pages=weights.count(0), empty_resamples=redraws,
                saved_points=round(100*sum(saved)/sum(sizes.values()), 4), ci95=[round(v, 4) for v in ci],
                control=dict(groups=strata, constant_rank_targets=fixed, mean_fraction=str(mean),
                             expected=round(float(mean), 4), advantage=round(float(margin), 4)),
                qualified=qualifies(delta, improved, worsened, margin))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2))
