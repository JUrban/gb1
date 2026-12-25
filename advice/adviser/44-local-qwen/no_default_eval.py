"""Count movement between the same nine whole-line choices on two sealed CPU runs."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path

import forward2
from forward2_eval import checked_page, word_edits
from no_default import PAGES, choice, require, run, decode
from stretch_eval import comparison, seal

MOVES = ("away", "back", "between", "same")


def movement(first, previous, current):
    if current == previous:
        return "same"
    if previous == first:
        return "away"
    if current == first:
        return "back"
    return "between"


def account(p, row, options, chosen):
    i = row["line"]
    first = row.get("lm_text") or ""
    rank, offered = options.get(i, (0, [first]))
    current = chosen.get(i, first)
    require((i in chosen) == (i in options) and first == offered[0] and current in offered,
            "Missing target or unlisted answer")
    previous = offered[rank]
    ref = (row.get("text") or "").strip() if not row.get("approx") else ""
    strings = dict(first=first, forward=previous, omitted=current)
    costs = {k: word_edits(ref, text)["total"] for k, text in strings.items()} if ref else {}
    return dict(address=(p, i), costs=costs, tokens=len(ref.split()),
                move=movement(first, previous, current) if i in chosen else "fixed")


def rule(result, usage):
    return (result["saved"] >= 5 and result["page_wins"] > result["page_losses"] and
            result["gross_saved"] >= 2*result["gross_cost"] and usage["failed"] == 0 and
            usage["prompt"]+usage["generated"] <= 83516)


def evaluate(packet, prior, out, data):
    before = seal(prior), seal(out)
    with redirect_stdout(io.StringIO()):
        forward2.run(packet, prior, choice.Client(True))
        current = run(packet, out, choice.Client(True))
    require(before == (seal(prior), seal(out)), "Seal changed")
    hashes = decode((packet/"sources.json").read_bytes())
    require(set(hashes) == {str(p) for p in PAGES}, "Different source list")
    rows, usage = [], Counter()
    for p, lines, digest in forward2.sources(data):
        require(digest == hashes[str(p)] and forward2.prepared(p, lines).encode() ==
                (packet/"pages"/f"p{p:03d}.txt").read_bytes(), "Different packet")
        original, _ = checked_page(packet, prior, p)
        page = current[p]
        selected = {int(k): s for k, s in page["selection"].items()}
        require(len(selected) == len(page["selection"]) and selected.keys() == original.keys(), "Bad addresses")
        calls = page["calls"]+page["failures"]
        require(1 <= len(calls) <= 2, "Call missing")
        usage.update(requests=len(calls), retries=len(calls)-1, failed=int(page["status"] != "read"))
        for call in calls:
            usage.update(prompt=call["usage"]["prompt_tokens"], generated=call["usage"]["completion_tokens"])
        rows.extend(account(p, r, original, selected) for r in lines)
    whole = comparison(rows, "forward", PAGES, target="omitted")
    first = comparison(rows, "first", PAGES, target="omitted")
    moves = {}
    for kind in MOVES:
        group = [r for r in rows if r["move"] == kind]
        moves[kind] = dict(targets=len(group), **comparison(group, "forward", target="omitted"))
    require(sum(s["saved"] for s in moves.values()) == whole["saved"], "Mismatched movement")
    require((len(rows), sum(s["targets"] for s in moves.values()), whole["rows"], whole["tokens"],
             whole["before"], first["before"]) == (532, 334, 189, 1093, 299, 321), "Fold changed")
    require(whole["errors"] >= 217, "Below whole option minimum")
    return dict(usage=usage, vs_first=first, vs_forward=whole, movement=moves, advance=rule(whole, usage))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "prior", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
