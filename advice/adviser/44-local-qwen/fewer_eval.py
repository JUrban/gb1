"""Offline look back at choice availability with real prompt counts but no new predictions."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path

from compact import COSTS, PORT, ALIAS, SizeOnly, Ask
from forward2_eval import choice, decode, design, PAGES, prepared, run, sources, word_edits
from small_list import trim, require


def replay(packet, out, read):
    require(sha256((out/"frozen.json").read_bytes()).hexdigest() ==
            (out/"answers.sha256").read_text().split()[0], "Changed answers")
    with redirect_stdout(io.StringIO()):
        read(packet, out, choice.Client(True))


def costs(rows):
    counts = Counter(scored=len(rows))
    for errors, rank in rows:
        counts.update(optical=errors[0], available=min(errors), fallback=errors[rank] if rank is not None else errors[0])
    return dict(counts)


def row_counts(job, selected, refs):
    first, options, _ = job
    require(first.keys() == selected.keys(), "Different selection")
    kept = 0
    scored = []
    for key, base in first.items():
        lines = [choice.restore_spacing(base, v) for v in options[key].values()]
        found = selected[key] in lines
        kept += found
        if int(key) in refs:
            errors = [word_edits(refs[int(key)], line)["total"] for line in lines]
            scored.append((errors, lines.index(selected[key]) if found else None))
    for key in refs.keys() - {int(k) for k in first}:
        ref, base = refs[key]
        scored.append(([word_edits(ref, base)["total"]], 0))
    return kept, scored


def references(data, packet, jobs):
    hashes = decode((packet/"sources.json").read_bytes())
    refs = {}
    for p, rows, digest in sources(data):
        require(hashes[str(p)] == digest and prepared(p, rows).encode() ==
                (packet/f"pages/p{p:03d}.txt").read_bytes(), "Changed page")
        targets = {int(k) for k in jobs[p][0]}
        refs[p] = {}
        for r in rows:
            ref = (r.get("text") or "").strip() if not r.get("approx") else ""
            if ref:
                i = r["line"]
                require(i not in refs[p], "Duplicate reference")
                refs[p][i] = ref if i in targets else (ref, r.get("lm_text") or "")
    require(refs.keys() == jobs.keys(), "Changed page set")
    return refs


def qualifies(tokens, base, hits, total, longest_change):
    return 5*tokens <= 4*base and 20*hits >= 19*total and longest_change <= 0


def measure(packet, prior, later, out, data):
    replay(packet, prior, choice.run)
    replay(later, out, run)
    ask = Ask(SizeOnly(PORT, ALIAS), None)
    all_counts = {}
    for name, pages in (("pilot", choice.PILOT), ("fold0", choice.TARGETS), ("fold2", PAGES)):
        jobs = {p: design(later, p) if name == "fold2" else choice.design(packet, p, "forward") for p in pages}
        root = out if name == "fold2" else prior
        answers = {p: decode((root/f"forward/pages/p{p:03d}.json").read_bytes())["selection"] for p in pages}
        refs = references(data, later, jobs) if name == "fold2" else {}
        total = sum(len(job[0]) for job in jobs.values())
        panel = {}
        for k in range(9, 1, -1):
            sizes, scored, hits = [], [], 0
            for p, job in jobs.items():
                smaller = trim(job, k)
                _, n, limit = ask.text_size(**smaller[2])
                require(limit == 768 and n+1536 <= 16384, "Insufficient reserve")
                sizes.append(n)
                count, rows = row_counts(smaller, answers[p], refs.get(p, {}))
                hits += count
                scored.extend(rows)
            if k == 9:
                base = sizes
                require(hits == total and sum(base) == COSTS[name], "Baseline mismatch")
            change = max(b-a for a, b in zip(base, sizes, strict=True))
            d = dict(tokens=sum(sizes), largest=max(sizes), max_increase=change, kept=hits, targets=total,
                     qualified=qualifies(sum(sizes), sum(base), hits, total, change))
            if scored:
                d.update(costs(scored))
                if k == 9:
                    require((d["scored"], d["optical"], d["available"], d["fallback"]) ==
                            (189, 321, 217, 299), "Changed baseline")
                d["qualified"] &= 5*(321-d["available"]) >= 4*104 and d["fallback"] <= 302
            panel[str(k)] = d
        all_counts[name] = panel
    selected = next((k for k in range(2, 9) if all(t[str(k)]["qualified"] for t in all_counts.values())), None)
    return dict(panels=all_counts, selected=selected)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "prior", "later", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(measure(**vars(p.parse_args())), indent=2, sort_keys=True))
