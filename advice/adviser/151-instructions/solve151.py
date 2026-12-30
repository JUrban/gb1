"""Small, explicit grammars for two development derivations. No image inputs."""

import re
import sys
from itertools import combinations
from pathlib import Path
from string import ascii_lowercase

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "150-renamings"))
import find150 as f

PAIR = r"von\s+\$([a-z])\$\s+in\s+\$([a-z])\$"
STEP = r",?\s+dann\s+" + PAIR


def parse(line):
    first = re.search(r"\b[Uu]mbenennung\s+" + PAIR, line)
    if not first:
        return ()
    steps = [first.groups()]
    tail = line[first.end() :]
    while more := re.match(STEP, tail):
        steps.append(more.groups())
        tail = tail[more.end() :]
    if tail.strip() not in ("", "."):
        raise ValueError("unparsed continuation")
    return tuple(steps)


def cues(lines):
    narrow = [
        k for k, (_, v) in lines.items() if f.cue(" ".join(v.split("$")[::2])) == "name"
    ]
    steps = {k: m for k in narrow if (m := parse(lines[k][1]))}
    return narrow, steps


def apply(names, steps):
    # One closed block. Distinct initial binders, no shadowing, no free names.
    for a, b in steps:
        if a not in names or b in names:
            raise ValueError("absent source or collision")
        names = names.replace(a, b)
    return names


def traces(start, end, n, alphabet=ascii_lowercase):
    if n == 0:
        if start == end:
            yield ""
        return
    for a in sorted(set(start)):
        for b in alphabet:
            if b not in start:
                changed = apply(start, [(a, b)])
                for tail in traces(changed, end, n - 1, alphabet):
                    yield a + b + tail


def compatible(candidates, actual, hidden):
    return [
        s
        for s in candidates
        if all(
            a == b or i in hidden
            for i, (a, b) in enumerate(zip(s, actual, strict=True))
        )
    ]


def closed(text):
    """(u)...(v)A(s,t) with universal binders, both arguments bound."""
    m = re.fullmatch(r"((?:\([a-z]\))+?)A\(([a-z]),([a-z])\)", text)
    if not m:
        raise ValueError("unsupported predicate")
    bound = m[1][1::3]
    args = m[2] + m[3]
    if len(set(bound)) != len(bound) or not set(args) <= set(bound):
        raise ValueError("shadowed or open")
    return bound + args


def chain(forms, steps):
    start = forms[0].split("→")
    if len(start) != 2 or not all(x.startswith("→") for x in forms[1:]):
        raise ValueError("broken chain layout")
    left, right = closed(start[0]), closed(forms[-1][1:])
    a, b = right[:-2]
    swap = right.translate(str.maketrans(a + b, b + a))
    return right, {
        "copy": left + right,
        "swap": left + swap,
        "execute": left + apply(right, steps),
    }


def prenex(left, right):
    """Enumerate order-preserving merges. Retain even illegal strings for controls."""
    bind = left[:-2] + right[:-2]
    collision = len(bind) != len(set(bind))
    for i in combinations(range(len(bind)), len(right) - 2):
        x, y = iter(left[:-2]), iter(right[:-2])
        prefix = "".join("A" if j in i else "E" for j in range(len(bind)))
        names = "".join(next(y) if k == "A" else next(x) for k in prefix)
        yield prefix, names + left[-2:] + right[-2:], collision


def expand(form, steps, shape):
    left, right = map(closed, form.split("→"))
    if not re.fullmatch(r"(\(E?□\))+\(\\overline\{A\(□,□\)\}\\veeA\(□,□\)\)", shape):
        raise ValueError("unexpected matrix")
    kinds = "".join(op or "A" for op in re.findall(r"\((E?)□\)", shape))
    options = {}
    collisions = set()
    for label in ("copy", "left", "both", "right"):
        l = apply(left, steps) if label in ("left", "both") else left
        r = apply(right, steps) if label in ("right", "both") else right
        merges = list(prenex(l, r))
        ((_, names, collision),) = [v for v in merges if v[0] == kinds]
        options[label] = names
        if collision:
            collisions.add(label)
    return left + right, options, collisions


def minimal(options, key):
    for size in range(len(key) + 1):
        sets = [
            tuple(i + 1 for i in subset)
            for subset in combinations(range(len(key)), size)
            if sum(all(s[i] == key[i] for i in subset) for s in options.values()) == 1
            and key in options.values()
        ]
        if sets:
            return sets
    return []


def formula(lines, page, row):
    value = lines[page, row][1]
    if not re.fullmatch(r"\$[^$]+\$", value):
        raise ValueError("not one formula")
    return value[1:-1]


def cases(verbose=False):
    lines = f.rows(f.pages())
    narrow, moves = cues(lines)
    if verbose:
        print(len(f.pages()), "pages", len(lines), "rows", narrow, "accepted", moves)
    if set(moves) != {(62, 10), (94, 21)}:
        raise ValueError("revisit constructions")
    for (page, row), steps in moves.items():

        def source(n, page=page):
            return re.sub(r"\s+", "", formula(lines, page, n)).replace(r"\to", "→")

        operands = "".join(a + b for a, b in steps)
        shape, key = f.mask(formula(lines, page, row + 2))
        if page == 62:
            if shape != "(□)(□)A(□,□)→(□)(□)A(□,□)":
                raise ValueError("unexpected arrow")
            start, options = chain([source(j) for j in range(5, row)], steps)
            collisions = set()
        else:
            start, options, collisions = expand(source(row - 1), steps, shape)
        yield page, start, operands, options, collisions, key


def archived(page):
    batch, row = (1, 12) if page == 62 else (2, 23)
    base = f.ROOT / "annotations/gaps2930/answers" / f"wave{batch}"
    paths = sorted(base.glob(f"[cf]*/page{page:03}.edits.tsv"))
    if [p.parent.name[0] for p in paths] != ["c", "f"]:
        raise ValueError("reader files changed")
    for path in paths:
        (value,) = [
            l.split("\t")[3]
            for l in path.read_text().splitlines()
            if l.startswith(f"r{row}\tformula\t1\t")
        ]
        yield path.parent.name, f.mask(value.strip("$"))


def report():
    lines = f.rows([62, 94])
    for page, start, operands, options, collisions, key in cases(True):
        print(page, start, operands, "edition", key)
        for reader, (shape, letters) in archived(page):
            if (shape, letters) != f.mask(
                formula(lines, page, 12 if page == 62 else 23)
            ):
                raise ValueError("archive differs")
            print(reader, letters)
        for label, names in options.items():
            hits = "".join(str(int(a == b)) for a, b in zip(names, key, strict=True))
            print(
                label,
                names,
                hits,
                hits.count("1"),
                "collision" if label in collisions else "",
            )
        if page == 62:
            paths = list(traces(start, key[-len(start) :], 3))
            print(
                "paths",
                len(paths),
                "single erasures",
                [len(compatible(paths, operands, {i})) for i in range(len(operands))],
            )
            temp = {i for i, c in enumerate(operands) if c not in start}
            print("temporary hidden", len(compatible(paths, operands, temp)))
            print("same alphabet", sorted(s for s in paths if set(s) <= set(operands)))
        else:
            print(
                "orders", list(prenex(start[:4], apply(start[4:], [tuple(operands)])))
            )
            print("all", minimal(options, key))
            print(
                "safe",
                minimal({k: v for k, v in options.items() if k not in collisions}, key),
            )


if __name__ == "__main__":
    report()
