"""Attainable word edit distance when joining existing options at unambiguous shared words."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import io
from itertools import chain, product
import json
from math import prod
from pathlib import Path

import editdistance

from forward2_eval import PAGES, checked_page, choice, decode, prepared, require, run, sources


def parts(lines):
    """Split at exact, unique and identically ordered words. Earlier choices come first."""
    if not lines:
        raise ValueError("No baseline")
    first = lines[0]
    candidates = [s for s in first if len(s) >= 2 and s.isalpha() and all(row.count(s) == 1 for row in lines)]
    positions = [{s: row.index(s) for s in candidates} for row in lines]
    dividers = [s for s in candidates if all((p[t] < p[s]) == (positions[0][t] < positions[0][s])
                                            for t in candidates for p in positions)]
    blocks = [[] for _ in range(len(dividers)+1)]
    for row, pos in zip(lines, positions):
        cuts = [-1] + [pos[s] for s in dividers] + [len(row)]
        for block, a, b in zip(blocks, cuts[:-1], cuts[1:], strict=True):
            stretch = tuple(row[a+1:b])
            if stretch not in block:
                block.append(stretch)
    return blocks, dividers


def branches(lines, protected=False):
    blocks, dividers = parts(lines)
    def marks(span):
        return sum(t.count("¤") for t in span)
    result = []
    for i, block in enumerate(blocks):
        if protected:
            block = [s for s in block if marks(s) == marks(block[0])]
        result.append(block)
        if i < len(dividers):
            result.append([(dividers[i],)])
    return result


def advance(prev, span, ref):
    for token in span:
        cur = [prev[0]+1]
        for j, key in enumerate(ref):
            cur.append(min(prev[j+1]+1, cur[j]+1, prev[j]+(token != key)))
        prev = cur
    return prev


def minimum(groups, ref):
    costs = list(range(len(ref)+1))
    for group in groups:
        if not group:
            raise ValueError("Empty group")
        costs = list(map(min, zip(*(advance(costs, span, ref) for span in group), strict=True)))
    return costs[-1]


def missing(lines, ref):
    inventory = Counter()
    for words in lines:
        inventory |= Counter(words)
    return sum(w not in inventory for w in ref), (Counter(ref)-inventory).total()


def score(offered, beam, rank, ref):
    full = [tuple(s.split()) for s in beam]
    displayed = [tuple(s.split()) for s in offered]
    require(set(displayed) <= set(full) and 0 <= rank < len(displayed), "Missing candidate")
    vocab = Counter()
    costs = [editdistance.eval(ref, s) for s in displayed]
    base = costs[0]
    actual = costs[rank]
    best = min(costs)
    large = min(editdistance.eval(ref, s) for s in full)
    free, guarded = branches(displayed), branches(displayed, True)
    combined, constrained = minimum(free, ref), minimum(guarded, ref)
    for groups, expected in ((free, combined), (guarded, constrained)):
        require(prod(map(len, groups)) <= 10000, "Check enumeration cost")
        brute = min(editdistance.eval(ref, tuple(chain(*parts))) for parts in product(*groups))
        require(brute == expected, "Enumeration mismatch")
    require(combined <= best <= actual and combined <= constrained <= base and large <= best, "Bad minimum")
    for name, options, lower in (("displayed", displayed, best), ("beam", full, large)):
        missing_words, deficit = missing(options, ref)
        require(missing_words <= deficit <= lower, "Impossible bound")
        vocab[name+"_absent"] = missing_words
        vocab[name+"_deficit"] = deficit
    return Counter(vocab, rows=1, tokens=len(ref), first=base, qwen=actual, displayed=best,
                   combined=combined, guarded=constrained, beam=large, remaining_choice=actual-best,
                   remaining_rows=int(actual > best), extra_combined=best-combined, extra_guarded=best-constrained,
                   extra_beam=best-large, combined_rows=int(best > combined), beam_rows=int(best > large),
                   exact_qwen=int(actual == 0), exact_displayed=int(best == 0), exact_beam=int(large == 0),
                   exact_combined=int(combined == 0), exact_guarded=int(constrained == 0))


def volume(alts):
    result = Counter(rows=1, options=len(alts))
    displayed = [tuple(s.split()) for s in alts]
    for name, protected in (("free", False), ("guarded", True)):
        groups = branches(displayed, protected)
        n = sum(len(g) > 1 for g in groups)
        result[name+"_decisions"] = n
        result[name+"_multiple"] = int(n > 1)
        result[name+"_paths"] = prod(map(len, groups))
    return result


def evaluate(packet, out, data):
    require(sha256((out/"frozen.json").read_bytes()).hexdigest() ==
            (out/"answers.sha256").read_text().split()[0], "Wrong seal")
    with redirect_stdout(io.StringIO()):
        run(packet, out, choice.Client(True))
    source_hashes = decode((packet/"sources.json").read_bytes())
    require(set(source_hashes) == {str(p) for p in PAGES}, "Wrong pages")
    choices = {p: checked_page(packet, out, p)[0] for p in PAGES}
    eligible = Counter()
    scores = {t: Counter() for t in ("changed", "kept", "untargeted")}
    total = Counter()
    n = gains = guarded_gains = beam_gains = 0
    for p, rows, digest in sources(data):
        require(source_hashes[str(p)] == digest and prepared(p, rows).encode() ==
                (packet/f"pages/p{p:03d}.txt").read_bytes(), "Changed projection")
        page = Counter()
        for row in rows:
            n += 1
            base = row.get("lm_text") or ""
            target = row["line"] in choices[p]
            rank, alts = choices[p].get(row["line"], (0, [base]))
            require(base == alts[0], "Changed first")
            if target:
                eligible.update(volume(alts))
            ref = (row.get("text") or "").split() if not row.get("approx") else []
            if not ref:
                continue
            beam = [base]
            if target:
                beam.extend(choice.restore_spacing(base, opt["text"].strip()) for opt in (row.get("nbest") or []))
            result = score(alts, beam, rank, ref)
            key = "untargeted" if not target else "kept" if base == alts[rank] else "changed"
            scores[key].update(result)
            page.update(result)
        total.update(page)
        gains += page["extra_combined"] > 0
        guarded_gains += page["extra_guarded"] > 0
        beam_gains += page["extra_beam"] > 0
    require((n, eligible["rows"], total["rows"], total["tokens"], total["first"], total["qwen"],
             scores["changed"]["rows"]) == (532, 334, 189, 1093, 321, 299, 41), "Panel mismatch")
    return dict(pages=len(PAGES), projected=n, eligible=eligible, groups=scores, total=total,
                pages_improved=dict(combined=gains, guarded=guarded_gains, beam=beam_gains),
                segment_trial=total["extra_combined"] >= 8 and gains >= 4 and total["extra_guarded"] >= 5,
                beam_trial=total["extra_beam"] >= 10)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
