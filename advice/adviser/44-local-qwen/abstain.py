"""Private training gallery comparisons, with or without a matching exemplar."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from math import log
from pathlib import Path

import gallery_match as match
from qwen_local import encoded

GROUPS = 48
PROMPT = """The top sign is a query. Two examples are below it. A matching example would be another
handwritten occurrence of the same word. Neither example may match. Compare stroke shapes, direction,
turns, relative lengths, and the placement of small marks. Answer left or right for the lower row,
or neither if both examples are different words."""
SCHEMA = deepcopy(match.SCHEMA)
SCHEMA["properties"]["match"]["enum"].append("neither")


def groups(gallery, count=GROUPS):
    excluded = {a for pair in match.pairs(gallery) for a, _ in pair}
    available = [word for word in match.candidates(gallery) if word[0] not in excluded]
    result = []
    while available and len(result) < count:
        anchor = available.pop(0)
        chosen = [anchor]
        for _ in range(2):
            used = {match.page(name) for a, b, _ in chosen for name in (a, b)}
            widths = [item[2] for item in chosen]
            options = [(abs(log(w / anchor[2])), i) for i, (a, b, w) in enumerate(available)
                       if not {match.page(a), match.page(b)} & used and
                       4 * max(*widths, w) <= 5 * min(*widths, w)]
            if not options:
                break
            chosen.append(available[min(options)[1]])
        if len(chosen) == 3:
            result.append(tuple((a, b) for a, b, _ in chosen))
            for item in chosen[1:]:
                available.remove(item)
    if len(result) != count:
        raise ValueError("Insufficient independent triples")
    return result


def design(triples):
    cases = []
    for group, items in enumerate(triples):
        for i, (correct, query) in enumerate(items):
            other = items[(i + 1) % 3][0]
            for present in (False, True):
                pair = [correct if present else items[(i + 2) % 3][0], other]
                for swap in (0, 1):
                    for clipped in (False, True):
                        cases.append(dict(group=group, query=query, present=present, clipped=clipped,
                                          left=pair[swap], right=pair[1-swap], correct=correct))
    cases.sort(key=lambda c: sha256(encoded(c)).digest())
    return cases


def render(gallery, case):
    query, left, right = [match.crop(gallery, case[k]) for k in ("query", "left", "right")]
    if case["clipped"]:
        query = query.crop((0, 0, query.width - round(query.width / 8), query.height))
    return match.sheet(query, left, right)


def prepare(gallery, dest):
    cases = design(groups(gallery))
    folder = dest / "sheets"
    folder.mkdir(parents=True)
    for i, case in enumerate(cases):
        data = render(gallery, case)
        (folder / f"{i:04d}.png").write_bytes(data)
        case["digest"] = sha256(data).hexdigest()
    if len({c["digest"] for c in cases}) != len(cases):
        raise ValueError("Identical rendered comparisons")
    match.save_new(dest / "private-key.json", cases)
    print(f"Prepared {len(cases)} distinct comparisons")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "read"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    folder = args.out / "abstain"
    if args.step == "prepare":
        prepare(args.out / "gallery", folder)
    else:
        match.read_sheets(folder, match.Server(match.PORT, match.ALIAS), GROUPS * 24, PROMPT, SCHEMA)
