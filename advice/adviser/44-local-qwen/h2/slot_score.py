"""Evaluate A1-marked Qwen replies after all three presentations have frozen."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import mmap

from slots import ARMS, PAGES, projection, study
from marked_packet import alignfmt, mask, preamble, selected
from symbols import align
from formulas import dist, fnorm, plain_letters


def references(data):
    with (data / "transcript/pages.json").open("rb") as file:
        with mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as source:
            blocks = selected(source, tuple(PAGES))
    refs = {}
    macros = preamble()
    for p, tokens in blocks.items():
        for i, record in sorted(alignfmt.load(p).items()):
            spec = record["spec"]
            if isinstance(spec, list) and not record["approx"]:
                _, keys = mask([tokens[j] for j in spec if 0 <= j < len(tokens)], macros)
                refs[p, i] = [fnorm(s) for s in keys]
                if not all(refs[p, i]):
                    raise ValueError("Empty reference")
    return refs


def compare(keys, values):
    values = [value.strip().strip("$ ") for value in values]
    slots = [fnorm(s) if s not in ("", "?") else None for s in values]
    hyp = [s for s in slots if s is not None]
    result = align(keys, hyp)
    result["plain_exact"] = align(list(map(plain_letters, keys)), list(map(plain_letters, hyp)))["exact"]
    result.update(rows=1, references=len(keys), marks=len(values), emitted=len(hyp),
                  abstained=slots.count(None), symbols=sum(map(len, keys)),
                  edits=dist([x for k in keys for x in k], [x for h in hyp for x in h]))
    if keys and len(keys) == len(slots):
        result.update(equal_count_rows=1, equal_count_positions=len(slots),
                      equal_count_lcs=result["exact"],
                      fixed_exact=sum(a == b for a, b in zip(keys, slots)))
    return result


def summarize(refs, text, rows):
    indexed = {(r["page"], r["row"], r["arm"]): r for r in rows}
    marked = {k: v.count("¤") for k, v in text.items() if "¤" in v}
    if (not refs or not set(refs) <= set(text) or len(indexed) != len(rows)
            or set(indexed) != {(*k, arm) for k in marked for arm in ARMS}):
        raise ValueError("Wrong set of rows")
    exposure = Counter(unscored_rows=sum(k not in refs for k in marked),
                       unscored_slots=sum(n for k, n in marked.items() if k not in refs))
    exposure.update(without_marks=sum(bool(v) and k not in marked for k, v in refs.items()),
                    inaccessible=sum(len(v) for k, v in refs.items() if k not in marked),
                    max_exact=sum(min(len(v), marked.get(k, 0)) for k, v in refs.items()),
                    no_formula=sum(not v for v in refs.values()))
    usage = {a: Counter() for a in ARMS}
    for k, n in marked.items():
        delta = []
        for a in ARMS:
            r = indexed[*k, a]
            if len(r["expressions"]) != n:
                raise ValueError("Unexpected number of replies")
            call = r["call"]
            usage[a].update(calls=1, failed=int(not call), visual=r["visual_tokens"])
            if call:
                u = call["usage"]
                usage[a].update(prompt=u["prompt_tokens"], output=u["completion_tokens"])
                delta.append(u["prompt_tokens"] - r["visual_tokens"])
        exposure["usage_pairs"] += int(len(delta) > 1)
        exposure["usage_mismatch"] += int(len(set(delta)) > 1)
    totals = {}
    for a in ARMS:
        page_counts, total = {}, Counter()
        for k, keys in refs.items():
            r = indexed.get((*k, a))
            scores = compare(keys, r["expressions"] if r else [])
            page_counts.setdefault(k[0], Counter()).update(scores)
            total.update(scores)
        totals[a] = dict(total=total, by_page=page_counts, usage=usage[a])
    thumb, large, rot = (totals[a]["total"] for a in ARMS)
    gain = large["exact"] - thumb["exact"]
    control = large["exact"] - rot["exact"]
    return dict(arms=totals, coverage=exposure, gain=gain, vs_control=control,
                qualified=gain >= 3 and control >= 4 and large["edits"] < thumb["edits"])


def score(source, data, out):
    raw = (out / "frozen.json").read_bytes()
    if sha256(raw).hexdigest() != (out / "answers.sha256").read_text().split()[0]:
        raise ValueError("Freeze replies before evaluation")
    rows = study(source, data, out, "replay")
    result = summarize(references(data), projection(source), rows)
    result["retry_count"] = len(list((out / "retries").glob("*.json")))
    return result


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("source", "data", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(score(opt.source, opt.data, opt.out), indent=2))
