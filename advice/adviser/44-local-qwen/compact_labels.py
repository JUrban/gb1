"""Measure and invert shorter option labels, preserving the original replacement encoding."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re

from compact import ALIAS, COSTS, PORT, SizeOnly, Ask, choice, forward2, require, rewrite, recover

PREVIOUS = {"pilot": 13850, "fold0": 52271, "fold2": 70644}
LONG = re.compile(r"  ([1-9](?: first)?) : (.*)")
SHORT = re.compile(r"([1-9](?: first)?): (.*)")


def convert(text, expand=False):
    pattern = SHORT if expand else LONG
    result = []
    for line in text.split("\n"):
        if line == "  literal" and not result:
            result.append(line)
            continue
        m = pattern.fullmatch(line)
        require(m, "Malformed label")
        result.append(f"  {m[1]} : {m[2]}" if expand else f"{m[1]}: {m[2]}")
    return "\n".join(result)


def compress(job):
    prior, counts = rewrite(job, "replace")
    first, options, _ = job
    body = prior["prompt"].split("\n\n")
    forms = {}
    for i, block in enumerate(body):
        if not block.startswith("row "):
            continue
        key = block.split("\n", 1)[0][4:]
        if key not in options:
            continue
        header, raw, original = block.split("\n", 2)
        shorter = convert(original)
        again = convert(shorter, True)
        values = list(options[key].values())
        require(again == original and recover(again, "replace") ==
                (values, [s == first[key] for s in values]), "Different choices")
        literal = shorter.startswith("  literal\n")
        rows = shorter.split("\n")[int(literal):]
        forms[key] = {str(n): (not literal and "→" in row) for n, row in enumerate(rows, 1)}
        body[i] = "\n".join((header, raw, shorter))
    require(forms.keys() == options.keys(), "Missing row")
    request = dict(prior, prompt="\n\n".join(body))
    return (first, options, request), prior, counts, forms


def measure(packet, later):
    ask = Ask(SizeOnly(PORT, ALIAS), None)
    def size(req):
        _, n, limit = ask.text_size(**req)
        require(limit == 768 and n+1536 <= 16384, "Context overflow")
        return n
    result = {}
    for name, pages in (("pilot", choice.PILOT), ("fold0", choice.TARGETS), ("fold2", forward2.PAGES)):
        original, previous, current = [], [], []
        options = replacements = 0
        for p in pages:
            job = forward2.design(later,p) if name == "fold2" else choice.design(packet,p,"forward")
            reduced, prior, row, forms = compress(job)
            options += row["options"]
            replacements += sum(sum(t.values()) for t in forms.values())
            original.append(size(job[2]))
            previous.append(size(prior))
            current.append(size(reduced[2]))
        require(sum(original) == COSTS[name] and sum(previous) == PREVIOUS[name], "Different originals")
        longer = sum(n > m for m,n in zip(original, current, strict=True))
        result[name] = dict(pages=len(pages), original=sum(original), previous=sum(previous), tokens=sum(current),
                            largest=max(current), longer=longer, options=options, replacements=replacements,
                            saved_percent=round(100*(1-sum(current)/sum(original)), 3),
                            qualified=longer == 0 and 100*sum(current) <= 85*sum(original))
    require(sum(v["options"] for v in result.values()) == 5603, "Changed sample")
    return dict(panels=result, qualified=all(v["qualified"] for v in result.values()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--later", type=Path, required=True)
    print(json.dumps(measure(**vars(p.parse_args())), indent=2, sort_keys=True))
