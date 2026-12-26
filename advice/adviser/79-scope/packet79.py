"""A short, staged, text-only g01 comparison. Only --build writes any reader material."""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "77-support")]
from exposure77 import sl, span

from cues79 import RESERVED, ROOT, STAGES, dataset, signature, words

ARMS = ("reference", "a1", "image", "missing", "reversed")
FOCUS = (92, 17)
FORMULA = re.compile(r"\$[^$]*\$")
FIRST = """# Read the argument

Work only from this sheet. No external tools, files or earlier answers. These are fallible readings from a logic lecture. A passage may contain a gap or error. A bracket with a question mark is uncertain. Distinguish what the lines say from anything you supply.

For each of the following give a short answer, quote the decisive words with page and row, and state what the text leaves unresolved. Do not silently correct a word. If the reasoning needs a different reading, predict exactly which ink you would inspect and a possible disconfirmation.

1. What substitution, if any, is proposed on p. 92 r17? Give the literal wording governing it. State separately what restriction you would require for the following inference, and why.
2. Is the transition to validity on p. 92 a definition, a theorem here, or left unclear? What would decide it?
3. What does p. 103 assert and what is a question?
4. Give the hypothesis and conclusion on p. 120, retaining any real ambiguity. What extra premise would be needed to relate this to p. 103?

Keep your response under 500 words. Save it before requesting the next sheet.
"""
SECOND = """# Another passage

Keep the first response unchanged. Use only it, the previous sheet and this one. For each of the four questions report any change, or say why none. Cite the row that makes the difference. For p. 92 distinguish the scope of the inference from your prediction of the actual word. Do the two passages require the same reading? What evidence for completeness, if any, does p. 90 itself give? Identify any word for which you would inspect the photograph and what could disprove your reading. Use at most 400 words.
"""


def loci():
    file = ROOT / "annotations/scholar_loop/ms2930/argue/g01/steps.tsv"
    out = {}
    for line in file.read_text().splitlines():
        tag, locus, _, origin, *_ = line.split("\t")
        if origin.lower().startswith("on the page"):
            out[tag] = span(locus)
    if sorted(out) != ["S1", "S2", "S3", "S4", "S5"]:
        raise ValueError("unexpected loci")
    return out


def restore(text, formulas):
    if len(formulas) != text.count("¤"):
        raise ValueError("formula mismatch")
    parts = text.split("¤")
    restored = parts[0] + "".join(
        f + t for f, t in zip(formulas, parts[1:], strict=True)
    )
    if FORMULA.findall(restored) != formulas:
        raise ValueError("formula changed")
    return restored


def lower_prose(raw):
    parts = FORMULA.split(raw)
    return restore("¤".join(s.lower() for s in parts), FORMULA.findall(raw))


def make():
    study = loci()
    keys = set.union(*study.values())
    pages = {p for p, _ in keys}
    if pages != {90, 92, 103, 120} or pages & RESERVED or RESERVED != set(sl.TEST2930):
        raise ValueError("unexpected pages")
    originals = {
        (p, i): (layer, text)
        for p in sorted(pages)
        for i, layer, text, _ in sl.edition_rows(p)[0]
        if (p, i) in keys
    }
    if originals.keys() != keys:
        raise ValueError("missing address")
    data = dataset()
    variants = {arm: {} for arm in ARMS}
    report = {"held": {}, "steps": {}}
    paired = {k for k in keys & data.keys() if originals[k][0] == "T"}
    usable = set()
    for k, (layer, raw) in originals.items():
        if layer == "–":
            continue
        if layer not in ("M", "T"):
            raise ValueError("unknown layer")
        for rows in variants.values():
            rows[k] = lower_prose(raw)
        if k not in paired:
            continue
        formula = FORMULA.findall(raw)
        line = data[k]
        if re.search(r"\[[^\]]*\?\]", raw):
            reason = "uncertain in edition"
        elif any(s.count("¤") != len(formula) for s in (line.ref, *line.machine)):
            reason = "placeholder counts differ"
        elif words(FORMULA.sub(" ¤ ", raw)) != words(line.ref):
            reason = "reference wording differs"
        else:
            reason = None
        if reason:
            report["held"]["%d.%02d" % k] = reason
            continue
        usable.add(k)
        variants["reference"][k] = restore(line.ref, formula)
        for label in ("a1", "image"):
            variants[label][k] = restore(line.machine[STAGES.index(label)], formula)
    if FOCUS not in usable:
        raise ValueError("missing comparison")
    for arm, replacement in [("missing", "[…]"), ("reversed", "mit freien variablen")]:
        rows = variants[arm] = variants["image"].copy()
        if rows[FOCUS].count("ohne freie variablen") != 1:
            raise ValueError("changed scope")
        rows[FOCUS] = rows[FOCUS].replace("ohne freie variablen", replacement)
    for tag, positions in study.items():
        stats = {"paired": len(paired & positions), "usable": len(usable & positions)}
        for i, name in enumerate(STAGES):
            for stat, fn in [("word", words), ("cue", signature)]:
                stats[name + "_" + stat] = [
                    "%d.%02d" % k
                    for k in sorted(paired & positions)
                    if fn(data[k].ref) != fn(data[k].machine[i])
                ]
        report["steps"][tag] = stats
    report.update(
        paired=len(paired), usable=len(usable), shown=len(variants["reference"])
    )
    return variants, report


def render(rows, second):
    out = [SECOND if second else FIRST]
    for (p, i), text in sorted(rows.items()):
        if (p == 90) == second:
            out.append(f"p{p} r{i:02} | {text}")
    return "\n\n".join(out) + "\n"


def build(dest, variants, seed):
    if dest.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("choose a private directory outside this checkout")
    arms = list(ARMS)
    random.Random(seed).shuffle(arms)
    dest.mkdir(parents=True, exist_ok=False, mode=0o700)
    assignment = {f"reader{i}": a for i, a in enumerate(arms, 1)}
    for stage in (1, 2):
        for reader, arm in assignment.items():
            d = dest / f"round{stage}" / reader
            d.mkdir(parents=True)
            (d / "READ.md").write_text(
                render(variants[arm], stage == 2), encoding="utf8"
            )
    (dest / "host-only.json").write_text(
        json.dumps(assignment, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    variants, report = make()
    if args.build:
        build(args.build, variants, args.seed)
    print(json.dumps(report, sort_keys=True, indent=2))
