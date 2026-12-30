"""Open the key after question selection. No formula names go to find()."""

import json
import re
import tarfile
from collections import Counter

import find150 as f


def consistent(old, new):
    """A bijection on the two sets of used names. Includes unchanged strings."""
    pairs = set(zip(old, new, strict=True))
    return len(set(old)) == len(pairs) == len(set(new))


def direct(formulas, key, photos):
    prior = {photos[p] for p in f.KNOWN}
    samples = [(a, key[a.address][i : i + 2]) for a in formulas for _, i in a.pairs]
    for scope in ("all", "other"):
        for layer in ("T", "M"):
            batch = [
                (a, n)
                for a, n in samples
                if a.layer == layer
                and (scope == "all" or photos[a.address.page] not in prior)
            ]
            positive = [a for a, n in batch if n[0] == n[1] != "x"]

            def count(rows):
                return len({photos[a.address.page] for a in rows})

            print(
                "direct",
                scope,
                layer,
                "n",
                len(batch),
                "photos",
                count([a for a, _ in batch]),
                "copy",
                sum(n[0] == n[1] for _, n in batch),
                "default",
                sum(n[1] == "x" for _, n in batch),
                "non-x matches",
                len(positive),
                "photos",
                count(positive),
                "counts",
                dict(Counter(n for _, n in batch)),
            )
    for a, n in samples:
        if n[0] != n[1]:
            print("failed equality", a.address, n, a.shape)


def pairkey(form, key):
    i = form.pairs[0][1]
    return key[form.address][i : i + 2]


def evaluate(mode, selected, key, photos):
    print(mode, "pairs", len(selected))
    for e in selected:
        a, b = e.before, e.after
        x, y = key[a.address], key[b.address]
        changed = bool(a.pairs and pairkey(a, key)[0] != pairkey(b, key)[0])
        if e.signal != "none" or changed:
            print(a.address, b.address, e.layer, e.signal, x, y)
    for scope in ("all", "off66"):
        for layer in ("T", "M", "mixed"):
            batch = [
                e
                for e in selected
                if (scope == "all" or photos[e.after.address.page] != photos[66])
                and e.layer == layer
            ]
            for cues in ("name", "union", "all"):
                sub = [
                    e
                    for e in batch
                    if cues == "all"
                    or e.signal == "name"
                    or cues == "union"
                    and e.signal == "other"
                ]
                if not sub:
                    continue
                whole = [(key[e.before.address], key[e.after.address]) for e in sub]
                roles = [
                    (pairkey(e.before, key), pairkey(e.after, key))
                    for e in sub
                    if e.before.pairs
                ]
                good = sum(
                    x[0] == x[1] and y[0] == y[1] and x[0] != y[0] for x, y in roles
                )
                print(
                    scope,
                    layer,
                    cues,
                    "n",
                    len(sub),
                    "photos",
                    len({photos[e.after.address.page] for e in sub}),
                    "changed",
                    sum(x != y for x, y in whole),
                    "changed consistent",
                    sum(x != y and consistent(x, y) for x, y in whole)
                    if mode == "whole"
                    else "-",
                    "with role",
                    len(roles),
                    "useful",
                    good,
                )


def machine_rows(photos, lines):
    """Individual page files, including rows outside the scored development subset."""
    matches = {}
    path = f.ROOT / "reports/correct_a1_lmb_look_v1.tar.gz"
    with tarfile.open(path) as corpus:
        for member in corpus:
            m = re.fullmatch(r"look_v1_opus/f[012]/p(\d+)\.json", member.name)
            if not m or int(m[1]) not in photos:
                continue
            page = int(m[1])
            with corpus.extractfile(member) as fd:
                record = json.load(fd)
            if record["page"] != page:
                raise ValueError("inconsistent archived page")
            for row, d in record["rows"].items():
                k = (page, int(row))
                if k not in lines:
                    continue
                if k in matches:
                    raise ValueError("duplicate row")
                matches[k] = d["final"]
    return matches


def machine_signal(e, lines, readings):
    """Only score exact mark counts on every row of an expert window."""
    if e.layer != "T":
        return None
    a, b = e.before.address, e.after.address
    chunks = []
    for j in range(a.row, b.row + 1):
        k = a.page, j
        if k not in readings or k not in lines:
            return None
        fields = readings[k].split("¤")
        if len(fields) - 1 != lines[k][1].count("$") // 2:
            return None
        start = a.number if j == a.row else 0
        stop = b.number if j == b.row else len(fields)
        chunks.extend(fields[start:stop])
    return f.cue(" ".join(chunks))


def archive(photos, lines, words, selected):
    readings = machine_rows(photos, lines)
    matches = {k: f.cue(v) for k, v in readings.items()}
    for mode, group in selected.items():
        hits = [
            (str(e.after.address), e.signal, machine_signal(e, lines, readings))
            for e in group
            if e.layer == "T"
        ]
        print(
            mode,
            "machine cue check",
            len(hits),
            "eligible",
            [h for h in hits if h[2] is not None],
        )
    print(
        "row overlap",
        len(matches),
        "matrix",
        Counter((lines[k][0], f.cue(words[k]), v) for k, v in matches.items()),
    )
    print(
        "explicit matches",
        [(k, lines[k][0], v) for k, v in matches.items() if f.cue(words[k]) == "name"],
    )


def report():
    photos = f.pages()
    lines = f.rows(photos)
    forms, text, words, key = f.prepare(lines)
    layers = {k: v[0] for k, v in lines.items()}
    selected = {
        mode: list(f.find(forms, text, layers, mode)) for mode in ("whole", "prefix")
    }
    print("rows", Counter((layers[k], f.cue(v)) for k, v in words.items()))
    print("explicit", [(k, layers[k]) for k, v in words.items() if f.cue(v) == "name"])
    print("usable spans", Counter(a.layer for a in forms))
    for mode, queries in selected.items():
        evaluate(mode, queries, key, photos)
    direct(forms, key, photos)
    archive(photos, lines, words, selected)


if __name__ == "__main__":
    report()
