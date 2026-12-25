"""Audit gb1 blind readings without retraining. Defaults to development pages.
Optional --model uses the original project's Python environment and local images.
No decoded text is changed. All oracle calculations require references.
"""

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np


def advance(row, chunk, reference):
    """Update an edit-distance row by a chunk of emitted words."""
    for word in chunk:
        new = [row[0] + 1]
        for j, r in enumerate(reference):
            new.append(min(row[j] + int(word != r), row[j + 1] + 1, new[-1] + 1))
        row = new
    return row


def oracle(ref, paths):
    """Best single path and best path recombined at unique matched words.
    Build a DAG before using the reference. Each edge emits the sequence
    after the last anchor up to and including the next common token.
    """
    base = paths[0]
    end = len(base) + 1
    edges = defaultdict(set)
    for path in paths:
        a, b = 0, 0
        for match in SequenceMatcher(None, base, path, autojunk=False).get_matching_blocks():
            for offset in range(match.size):
                i, j = match.a + offset, match.b + offset
                w = path[j]
                if not any(ch.isalpha() for ch in w) or base.count(w) != 1 or path.count(w) != 1:
                    continue
                edges[a].add((i + 1, tuple(path[b : j + 1])))
                a, b = i + 1, j + 1
        edges[a].add((end, tuple(path[b:])))
    seed = list(range(len(ref) + 1))
    costs = [advance(seed, path, ref)[-1] for path in paths]
    dp = {0: seed}
    for i in sorted(edges):
        for j, chunk in edges[i]:
            row = advance(dp[i], chunk, ref)
            if j in dp:
                row = list(map(min, row, dp[j]))
            dp[j] = row
    assert dp[end][-1] <= min(costs)
    return costs[0], min(costs), dp[end][-1]


def ctc(lp, ids, top=5, floor=1e-3):
    """Exact and gate-constrained log sums over paths for one normalized target.
    As in htr.decode.Decoder, the gates restrict *new* labels only. Blanks
    and continuation of an already emitted label are always possible.
    Does not implement beam-width pruning, lexicon penalties or LM scores.
    """
    lp = np.asarray(lp, dtype=np.float64)
    labels = np.zeros(2 * len(ids) + 1, dtype=int)
    labels[1::2] = ids
    dp = np.full((2, len(labels)), -np.inf)
    dp[:, 0] = 0
    skip = np.zeros(len(labels), dtype=bool)
    skip[3::2] = labels[3::2] != labels[1:-2:2]
    selected = np.argsort(-lp[:, 1:], axis=1)[:, :top] + 1
    for frame, chosen in zip(lp, selected):
        ok = np.zeros(len(frame), dtype=bool)
        ok[chosen] = frame[chosen] > math.log(floor)
        ok[0] = True
        move = np.full_like(dp, -np.inf)
        move[:, 1:] = dp[:, :-1]
        if len(labels) > 2:
            move[:, skip] = np.logaddexp(move[:, skip], dp[:, np.where(skip)[0] - 2])
        move[1, ~ok[labels]] = -np.inf
        dp = np.logaddexp(dp, move) + frame[labels]
    return np.logaddexp.reduce(dp[:, -2:], axis=1)


def inspect(lp, encode, ref, hyp, opts, k, floor):
    # Reference-only experiment. Change one edit hunk at a time, keeping
    # every other token fixed to the current best line. Compare full CTC sums.
    def score(tokens):
        return ctc(lp, encode(" ".join(tokens)), k, floor)

    def gap(a, b):
        return round(float(a - b), 4) if np.isfinite(a) and np.isfinite(b) else None

    am, gated = score(hyp)
    r, rg = score(ref)
    hunks = []
    for tag, i, j, s, t in SequenceMatcher(None, hyp, ref, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        corrected = hyp[:i] + ref[s:t] + hyp[j:]
        co, cg = score(corrected)
        hunks.append(
            {
                "op": tag,
                "hyp_pos": i,
                "old": " ".join(hyp[i:j]),
                "new": " ".join(ref[s:t]),
                "corrected_line_listed": corrected in opts,
                "ctc_delta": gap(co, am),
                "corrected_feasible": bool(np.isfinite(co)),
                "gates_allow_correction": bool(np.isfinite(cg)),
                "gated_delta": gap(cg, gated),
            }
        )
    return {
        "ref_feasible": bool(np.isfinite(r)),
        "gates_allow_ref": bool(np.isfinite(rg)),
        "ref_ctc_delta": gap(r, am),
        "ref_gate_log_retained": gap(rg, r),
        "changes": hunks,
    }


def read_page(path, pg):
    obj = json.loads((Path(path) / f"p{pg:03d}.json").read_text(encoding="utf-8"))
    if obj.get("blind") is not True:
        raise ValueError(f"p{pg:03d} in {path} is not marked blind")
    if "heldout" in obj and pg not in obj["heldout"]:
        raise ValueError(f"p{pg:03d} not marked held out in {path}")
    lines = {
        int(l["line"]): l
        for l in obj["lines"]
        if l.get("spec") == "T" and not l.get("approx") and l.get("text")
    }
    if not lines:
        raise ValueError(f"no clean text lines on p{pg:03d}")
    return lines


def audit(args):
    if args.model:
        sys.path.insert(0, str(args.root / "src"))
        from autoalign import line_logprobs, load_model
        from htr.charset import encode, signs_on, units

        model = load_model(args.model)
        if units() or signs_on():
            raise ValueError("the optional gate analysis supports only the character model")
    totals = Counter()
    details = []
    for pg in map(int, args.pages.split(",")):
        page = read_page(args.readings, pg)
        other = read_page(args.other, pg) if args.other else page
        if set(page) != set(other):
            raise ValueError(f"page {pg} line coverage differs")
        for lid, l in page.items():
            ref = l["text"].split()
            if ref != other[lid]["text"].split():
                raise ValueError("references differ")
            opts = [d["text"].split() for d in l["nbest"]]
            if not opts or opts[0] != l["lm_text"].split():
                raise ValueError("expected nonempty n-best with lm_text first")
            pooled = opts + ([d["text"].split() for d in other[lid]["nbest"]] if args.other else [])
            best, single, graph = oracle(ref, opts)
            row = {
                "lines": 1,
                "tokens": len(ref),
                "first": best,
                "list_oracle": single,
                "anchor_oracle": graph,
            }
            if args.other:
                _, row["pool_oracle"], row["pool_anchor_oracle"] = oracle(ref, pooled)
            item = dict(page=pg, line=lid, **row)
            totals.update(row)
            if args.model:
                img = args.root / f"data/lines/p{pg:03d}/l{lid:02d}.png"
                lp = line_logprobs(model, [str(img)], bs=1)[0].cpu().numpy()
                item["optical"] = inspect(lp, encode, ref, opts[0], opts, args.top, args.floor)
                for h in item["optical"]["changes"]:
                    totals["hunks"] += 1
                    if not h["corrected_feasible"]:
                        totals["infeasible"] += 1
                    elif not h["gates_allow_correction"]:
                        totals["blocked_by_gate"] += 1
                    if (
                        h["ctc_delta"] is not None
                        and h["ctc_delta"] > 0
                        and not h["corrected_line_listed"]
                    ):
                        totals["higher_ctc_absent"] += 1
            details.append(item)
    rates = {
        k: round(totals[k] / totals["tokens"], 5)
        for k in totals
        if k == "first" or k.endswith("oracle")
    }
    return {"wer": rates, "counts": totals, "details": details}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--readings", required=True, type=Path)
    ap.add_argument("--other", type=Path, help="optional second blind directory to pool")
    ap.add_argument("--pages", default="30,53,89,118")
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="gb1 root for --model")
    ap.add_argument(
        "--model", type=Path, help="trusted local char checkpoint matching the first run"
    )
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--floor", type=float, default=0.001)
    args = ap.parse_args()
    print(json.dumps(audit(args), ensure_ascii=False, indent=2, allow_nan=False))
