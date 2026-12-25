"""Score frozen row menus on the original fold 2 panel. No model calls."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path

import editdistance

from beam_diversity import ARMS, build, distinct, repaired
from forward2_eval import PAGES, checked_page, choice, decode, require, run, sources
from segments import missing

SEAL = "071d26530ed7ba18ccf5feaae676ed46b7c520b79004d37483ff4cd8925fad39"


def inspect(options, positions, selected, ref, target):
    lines = [options[i] for i in positions]
    raw = Counter()
    if target:
        raw.update(rows=1, entries=len(lines), tokens=sum(len(line) for line in lines),
                   displaced=sum(i >= 9 for i in positions), keeps_choice=int(selected in lines))
    if not ref:
        return raw, 0
    loss = [editdistance.eval(ref, line) for line in options]
    best = min(loss[i] for i in positions)
    absent, deficit = missing(lines, ref)
    require(absent <= deficit <= best, "Bad minimum")
    raw.update(scored=1, errors=best, exact=int(best == 0), absent=absent, deficit=deficit)
    if target:
        old = min(loss[:9])
        correct = selected == ref
        raw.update(scored_targets=1, first_best_rank_kept=int(loss.index(min(loss)) in positions),
                   any_best_rank_kept=int(best == min(loss)), exact_choice=int(correct),
                   lost_exact_choice=int(correct and selected not in lines),
                   gain=max(0, old-best), cost=max(0, best-old), wins=int(best < old), losses=int(best > old))
    return raw, best


def qualifies(scores):
    cover = scores["cover"]
    return (scores["top"]["errors"]-cover["errors"] >= 6 and cover["better_pages"] > cover["worse_pages"]
            and scores["spread"]["errors"]-cover["errors"] >= 2 and
            100*cover["keeps_choice"] >= 95*cover["rows"])


def evaluate(packet, data, out, roster):
    raw = roster.read_bytes()
    require(sha256(raw).hexdigest() == SEAL and decode(raw) == build(packet, data), "Changed menu")
    index = {(r["page"], r["line"]): r["indices"] for r in decode(raw)["rows"]}
    require(sha256((out/"frozen.json").read_bytes()).hexdigest() ==
            (out/"answers.sha256").read_text().split()[0], "Changed Qwen seal")
    with redirect_stdout(io.StringIO()):
        run(packet, out, choice.Client(True))
    scores = {k: Counter() for k in (*ARMS, "distinct")}
    n = tokens = actual = full = 0
    for p, rows, _ in sources(data):
        prior, _ = checked_page(packet, out, p)
        page = Counter()
        for row in rows:
            i = row["line"]
            target = i in prior
            first = row.get("lm_text") or ""
            rank, alts = prior.get(i, (0, [first]))
            selected = alts[rank].split()
            ref = (row.get("text") or "").split() if not row.get("approx") else []
            texts = [o["text"] for o in row.get("nbest") or []] if target else []
            options = repaired(first, distinct(first, texts))
            require(options[:9] == [s.split() for s in alts], "Wrong original options")
            arms = dict(index[(p, i)]) if target else {k: [0] for k in ARMS}
            arms["distinct"] = list(range(len(options)))
            if ref:
                n += 1
                tokens += len(ref)
                actual += editdistance.eval(selected, ref)
                full += min(editdistance.eval(line, ref) for line in repaired(first, [first, *texts]))
            for name, ids in arms.items():
                counts, best = inspect(options, ids, selected, ref, target)
                scores[name].update(counts)
                page[name] += best
        for arm, metrics in scores.items():
            metrics.update(better_pages=int(page[arm] < page["top"]), worse_pages=int(page[arm] > page["top"]))
    require((n, tokens, actual, full, scores["top"]["errors"], scores["top"]["keeps_choice"]) ==
            (189, 1093, 299, 199, 217, 334), "Panel mismatch")
    for arm, record in scores.items():
        require(record["errors"] == 217-record["gain"]+record["cost"] and record["rows"] == 334 and
                record["scored_targets"] == 162 and (arm == "distinct" or record["entries"] == 3006),
                "Incorrect coverage")
    return dict(pages=len(PAGES), rows=n, words=tokens, full=full, qwen=actual, scores=scores,
                qualified=qualifies(scores))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "data", "out", "roster"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
