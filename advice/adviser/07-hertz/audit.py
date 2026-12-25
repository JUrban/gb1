"""Public archive checks, contiguous disagreement spans and same-hand lookup. Python 3.10+."""

import argparse
import csv
import json
import re
import tarfile
from collections import Counter, defaultdict
from pathlib import Path


def align(a, b):
    # As in the project, prefer diagonals and then deletions at ties, tracing backwards.
    d = [list(range(len(b) + 1))]
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, d[-1][j] + 1, d[-1][j - 1] + (x != y)))
        d.append(row)
    i, j = len(a), len(b)
    trace = []
    while i or j:
        if i and j and d[i][j] == d[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            trace.append((a[i - 1], b[j - 1]))
            i -= 1
            j -= 1
        elif i and d[i][j] == d[i - 1][j] + 1:
            trace.append((a[i - 1], None))
            i -= 1
        else:
            trace.append((None, b[j - 1]))
            j -= 1
    return d[-1][-1], trace[::-1]


def norm(t):
    return re.findall(r"[a-zäöüß]+|\d+|¤", t.lower())


def spans(ref, hyp):
    left, right = [], []
    start = 0
    idx = 0
    for a, b in align(norm(ref), norm(hyp))[1] + [(None, None)]:
        if a == b:
            if left or right:
                yield start, tuple(left), tuple(right)
            left, right = [], []
            start = idx + 1
        else:
            if a:
                left.append(a)
            if b:
                right.append(b)
        if a:
            idx += 1


def read(tar, name):
    rows = json.load(tar.extractfile(name))["rows"]
    out = {tuple(r["key"]): r for r in rows}
    assert len(out) == len(rows)
    return out


def combine(t, l):
    assert set(t) == set(l)
    for k, v in sorted(l.items()):
        assert (v["first"], v["ref"]) == (t[k]["first"], t[k]["ref"])
        yield k, v["ref"], (v["first"], t[k]["strict"], v["strict"])


def archives(root):
    def archive(s):
        return tarfile.open(root / "reports" / f"correct_a1_{s}_v1.tar.gz")

    with archive("lmb_text") as t, archive("lmb_look") as l:
        for i in range(3):
            yield (
                f"fold{i}",
                list(
                    combine(
                        read(t, f"a1_lmb/score_opus_f{i}.json"),
                        read(l, f"score_look_opus_f{i}.json"),
                    )
                ),
            )
    with archive("blind") as b:
        yield (
            "test",
            list(
                combine(
                    read(b, "a1_blind/score_text_test.json"),
                    read(b, "a1_blind/score_look_test.json"),
                )
            ),
        )


def anchors(root, exclude):
    # Heuristic search in the edition's diplomatic layer. Suggestions only.
    ix = defaultdict(list)
    for f in sorted((root / "edition/pages").glob("p[0-9][0-9][0-9].md")):
        p = int(f.stem[1:])
        if p in exclude:
            continue
        for line in f.read_text().splitlines():
            match = re.match(r"^- \*\*l(\d+)!?\*\* (.+)", line)
            if not match:
                continue
            l, txt = match.groups()
            if "⟨…⟩" in txt or "(not text:" in txt:
                continue
            txt = re.sub(r"\$[^$]*\$|~~.*?~~|\[.*?\]|\{Ed\..*?\}", " ¤ ", txt)
            w = norm(txt)
            for i in range(len(w)):
                for n in range(1, min(4, len(w) - i + 1)):
                    phrase = tuple(w[i : i + n])
                    if "¤" not in phrase:
                        ix[phrase].append((p, l))
    return ix


def main(root, out):
    test = set(
        json.loads((root / "config/folds.json").read_text())["test_pages_excluded"]
    )
    ix = anchors(root, test)
    counts = Counter()
    records = []
    for group, rows in archives(root):
        errs = [
            sum(align(ref.split(), hyp[s].split())[0] for _, ref, hyp in rows)
            for s in range(3)
        ]
        pages = {k[0] for k, _, _ in rows}
        n = sum(len(ref.split()) for _, ref, _ in rows)
        print(group, len(pages), "pages", len(rows), "rows", n, "tokens", errs)
        if group == "test":
            assert pages == test and errs == [182, 104, 85]
            continue
        assert not test & pages
        for (p, l), ref, hyps in rows:
            actions = [list(spans(ref, h)) for h in hyps]
            for span in actions[2]:
                start, old, new = span
                if not any(w.isalpha() for w in old + new):
                    continue
                kind = (
                    "1:1"
                    if len(old) == len(new) == 1
                    else "multi"
                    if max(len(old), len(new)) > 1
                    else "gap"
                )
                votes = "".join("1" if span in a else "0" for a in actions)

                def examples(phrase, p=p):
                    hits = (
                        list(dict.fromkeys(f"{q}.{r}" for q, r in ix[phrase] if q != p))
                        if phrase
                        else []
                    )
                    return " ".join(hits[:5])

                def near(phrase):
                    if not phrase or len(phrase[-1]) < 5:
                        return ""
                    base = phrase[-1]
                    options = {
                        base[: -len(s)]
                        for s in ("e", "en", "er", "es", "em", "s")
                        if base.endswith(s)
                    }
                    return " ".join(
                        dict.fromkeys(
                            hit
                            for key in sorted(options)
                            for hit in examples(phrase[:-1] + (key,)).split()
                        )
                    )[:80]

                counts[kind, votes] += 1
                records.append(
                    [
                        f"{p}.{l:02d}",
                        start,
                        kind,
                        votes,
                        " ".join(old),
                        " ".join(new),
                        examples(old),
                        examples(new),
                        near(old),
                        near(new),
                        ref,
                        hyps[-1],
                    ]
                )
    with (out / "disagreements.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "row",
                "start0",
                "kind",
                "stages",
                "working",
                "image",
                "other_working",
                "other_image",
                "shorter_working",
                "shorter_image",
                "raw_working",
                "raw_image",
            ]
        )
        writer.writerows(records)
    print(
        "Lexical spans against the working text",
        len(records),
        "in",
        len({r[0] for r in records}),
        "rows",
    )
    print("Counts by span type and persistence", sorted(counts.items()))
    for v in ["111", "all"]:
        items = [r for r in records if r[3] == v or v == "all"]
        for field in [6, 7]:
            print(
                v,
                "working" if field == 6 else "image",
                "side with a whole phrase elsewhere",
                sum(bool(r[field]) for r in items),
                "/",
                len(items),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    main(args.repo, args.out)
