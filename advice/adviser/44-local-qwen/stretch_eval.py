"""Reconcile short Qwen choices by row and page, using only two sealed runs."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
import io
import json

import forward2
from forward2_eval import checked_page, compare, word_edits, bootstrap
from stretch import PAGES, choice, require, run, decode


def seal(folder):
    expected = (folder/"answers.sha256").read_text().split()[0]
    require(sha256((folder/"frozen.json").read_bytes()).hexdigest() == expected, "Bad seal")
    return expected


def normalize(value):
    return " ".join(value.split())


def account(p, row, options, chosen):
    i = row["line"]
    first = normalize(row.get("lm_text") or "")
    rank, offered = options.get(i, (0, [first]))
    offered = [normalize(s) for s in offered]
    require(first == offered[0] and (i in chosen) == (i in options), "Different options")
    candidate = chosen.get(i, first)
    require(normalize(candidate) == candidate and first.count("¤") == candidate.count("¤"), "Marker mismatch")
    ref = (row.get("text") or "").strip() if not row.get("approx") else ""
    strings = dict(first=first, forward=offered[rank], stretch=candidate)
    costs = {k: word_edits(ref, text)["total"] for k, text in strings.items()} if ref else {}
    return dict(address=(p, i), costs=costs, tokens=len(ref.split()), target=i in options,
                first_switch=first != candidate, changed=offered[rank] != candidate, new=candidate not in offered)


def comparison(rows, base, pages=None, *, target="stretch"):
    before, after, weights = {}, {}, Counter()
    for r in rows:
        if not r["tokens"]:
            continue
        k = r["address"]
        require(k not in before, "Duplicate row")
        before[k] = r["costs"][base]
        after[k] = r["costs"][target]
        weights[k[0]] += r["tokens"]
    result = dict(compare(before, after), rows=len(before), tokens=weights.total(),
                  before=sum(before.values()), errors=sum(after.values()))
    if pages is not None:
        delta = [sum(before[k]-after[k] for k in before if k[0] == p) for p in pages]
        sizes = [weights[p] for p in pages]
        require(sum(delta) == result["saved"] and sum(sizes) == result["tokens"], "Unpaired page")
        ci, redraws = bootstrap(delta, sizes)
        result.update(page_wins=sum(d > 0 for d in delta), page_losses=sum(d < 0 for d in delta),
                      page_ties=delta.count(0)-sizes.count(0), pages_unscored=sizes.count(0),
                      saved_points=round(100*result["saved"]/result["tokens"], 4),
                      ci95=[round(x, 4) for x in ci], empty_draws=redraws)
    return result


def rule(whole, outside, usage):
    return dict(advance=whole["saved"] >= 5 and whole["page_wins"] > whole["page_losses"] and
                usage["failed"] == 0 and 2*usage["prompt"] <= 3*80953, outside_promising=outside["saved"] >= 2)


def evaluate(packet, prior, out, data):
    before = seal(prior), seal(out)
    with redirect_stdout(io.StringIO()):
        forward2.run(packet, prior, choice.Client(True))
        current = run(packet, out, choice.Client(True))
    require(before == (seal(prior), seal(out)), "Seal changed")
    hashes = decode((packet/"sources.json").read_bytes())
    require(set(hashes) == {str(p) for p in PAGES}, "Different source list")
    choices = {p: checked_page(packet, prior, p)[0] for p in PAGES}
    rows, usage = [], Counter()
    for p, lines, digest in forward2.sources(data):
        require(digest == hashes[str(p)] and forward2.prepared(p, lines).encode() ==
                (packet/"pages"/f"p{p:03d}.txt").read_bytes(), "Different packet")
        page = current[p]
        selected = {int(k): s for k, s in page["lines"].items()}
        require(len(selected) == len(page["lines"]) and set(selected) == set(choices[p]), "Bad addresses")
        calls = page["calls"] + page["failures"]
        require(1 <= len(calls) <= 2, "Call missing")
        usage.update(requests=len(calls), retries=len(calls)-1, failed=int(page["status"] != "read"))
        for call in calls:
            usage.update(prompt=call["usage"]["prompt_tokens"], generated=call["usage"]["completion_tokens"])
        rows.extend(account(p, r, choices[p], selected) for r in lines)
    whole = comparison(rows, "forward", PAGES)
    first = comparison(rows, "first", PAGES)
    subset = [r for r in rows if r["new"]]
    outside = comparison(subset, "forward")
    targets = sum(r["target"] for r in rows)
    require((len(rows), targets, whole["rows"], whole["tokens"], whole["before"], first["before"]) ==
            (532, 334, 189, 1093, 299, 321), "Fold changed")
    require(whole["errors"] >= 212, "Below protected minimum")
    return dict(rows=len(rows), targets=targets, first_switches=sum(r["first_switch"] for r in rows),
                switches_vs_forward=sum(r["changed"] for r in rows), outside_rows=len(subset), usage=usage,
                vs_first=first, vs_forward=whole, outside_vs_forward=outside, rule=rule(whole, outside, usage))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "prior", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
