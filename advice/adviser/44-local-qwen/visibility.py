"""Classify the options actually presented to the two frozen Qwen text experiments."""
from argparse import ArgumentParser
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import re
import tarfile

from next_pages import eligible, prepared, require, TARGETS
from next_score import verify
from qwen_local import decode, encoded, save_new
from qwen_text import page_rows, FIRST, restore_spacing
from rank_reader import digest, inputs
import score

ALT = re.compile(r"^  alt (\d+) *: *([^\n]*)$", re.M)
LIMITS = (1, 3, 5, 9)
NAMES = ("first", "displayed", "hidden", "outside")


def norm(s):
    return " ".join(s.split())


def visible(block, first):
    m = FIRST.search(block)
    alts = ALT.findall(block)
    require(m and norm(m[1]) == first, "first line changed")
    require([int(i) for i, t in alts] == list(range(2, 2+len(alts))) and len(alts) < 9,
            "misnumbered alternatives")
    return [first] + [norm(t) for i, t in alts]


def classify(block, row, answer, target):
    first = norm(row.get("lm_text") or "")
    strict = norm(restore_spacing(first, answer.get("strict", first)))
    beam = [norm(b["text"]) for b in row.get("nbest") or []] or [first]
    require(first == beam[0], "unmatched first")
    options = visible(block, first) if target else [first]
    require(set(options) <= set(beam) and (target or strict == first), "options mismatch")
    kind = ("first" if strict == first else "displayed" if strict in options else
            "hidden" if strict in beam else "outside")
    return dict(target=target, kind=kind, first=first, strict=strict, options=options, beam=beam)


def pages(raw, keys, answers, folder):
    records = {}
    for p in keys:
        text = (folder / f"pages/p{p:03d}.txt").read_text(encoding="utf-8")
        require(text == prepared(p, raw[p]), "prepared data changed")
        blocks = page_rows(text, p)
        targets = set(eligible(text, p))
        for row in raw[p]:
            i = row["line"]
            key = p, i
            records[key] = classify(blocks[f"{i:02d}"], row, answers.get(key, {}), i in targets)
    return records


def collect(data, pilot, later):
    raw = {p: rows for p, rows, _ in inputs(pilot / "readings")}
    folder = pilot / "b2048/passes/text"
    strict, _ = score.parse_answers(score.read_pages(folder / "answers", "text"), "text")
    result = {"pilot": pages(raw, score.PAGES, strict, folder)}
    more, answers, _ = verify(later, data)
    for arm in ("near", "far"):
        result[arm] = pages(more, TARGETS, answers[arm], later / arm / "passes/text")
    require(len(result["pilot"]) == 87 and all(sum(r["target"] for r in result[k].values())
            == 213 for k in ("near", "far")), "coverage mismatch")
    return result, more


def project(records):
    return {f"{p}.{i}": dict(target=r["target"], kind=r["kind"], shown=len(r["options"]),
                             sha256=sha256(encoded(r)).hexdigest())
            for (p, i), r in records.items()}


def totals(records, refs):
    require(set(refs) <= set(records), "missing reference row")
    classes = {name: Counter() for name in NAMES}
    out = Counter()
    for key, r in records.items():
        name = r["kind"]
        group = classes[name]
        group.update(rows=1, targets=int(r["target"]))
        if key not in refs:
            continue
        def error(s):
            return score.word_edits(refs[key], s)["total"]
        first, strict = error(r["first"]), error(r["strict"])
        shown = list(map(error, r["options"]))
        raw = min(map(error, r["beam"]))
        group.update(scored=1, tokens=len(refs[key].split()), helped=int(strict < first),
                     harmed=int(strict > first), saved=max(0, first-strict),
                     cost=max(0, strict-first), net=first-strict)
        out.update(scored=1, tokens=len(refs[key].split()), strict=strict,
                   first=first, fallback=strict if name in ("first", "displayed") else first,
                   full=raw if r["target"] else first, unrestricted=raw,
                   union=min(min(shown), strict), beyond_rows=int(strict < min(shown)),
                   beyond_savings=max(0, min(shown)-strict))
        out.update({f"shown_{n}": min(shown[:n]) for n in LIMITS})
    require(out["first"] == out["shown_1"] and out["shown_9"] - out["union"] == out["beyond_savings"],
            "unmatched bounds")
    return dict(counts=out, classes=classes)


def report(records, raw):
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    original = {k: v["ref"] for k, v in refs.items()}
    continuation = {(p, r["line"]): r["text"] for p in TARGETS for r in raw[p]
                    if (r.get("text") or "").strip() and not r.get("approx")}
    result = {k: totals(rows, original if k == "pilot" else continuation) for k, rows in records.items()}
    checks = dict(pilot=(61, 420, 76, 66), near=(97, 545, 201, 188), far=(97, 545, 201, 184))
    stats = []
    for k, v in result.items():
        c = v["counts"]
        require(tuple(c[f] for f in ("scored", "tokens", "first", "strict")) == checks[k],
                "different scored population")
        stats.append(c)
    require(stats[0]["unrestricted"] == 42, "wrong beam")
    return dict(arms=result, qualified=all(c["strict"]-c["shown_9"] >= 10 for c in stats),
                preserve_draft=any(c["beyond_savings"] >= 5 for c in stats))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("freeze", "score"))
    for name in ("data", "pilot", "later", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    a = parser.parse_args()
    records, raw = collect(a.data, a.pilot, a.later)
    freeze = {k: project(v) for k, v in records.items()}
    dest = a.out / "visibility.json"
    if a.step == "freeze":
        save_new(dest, freeze)
        print("Frozen", {k: len(v) for k, v in records.items()}, digest(dest))
    else:
        require(digest(dest) == (a.out / "answers.sha256").read_text().split()[0] and
                decode(dest.read_bytes()) == freeze, "changed eligibility")
        print(json.dumps(report(records, raw), indent=2))
