"""Generate separated, local context and handwriting tests on published outputs. No inference."""

import argparse
import json
import random
import shutil
from collections import Counter
from pathlib import Path

from analyze import matched
from audit import edits, letters
from read import name, read

# Separate worked examples and prior dev pages from the quantitative trial.
SKIP = {9, 16, 28, 30, 35, 37, 38, 39, 40, 52, 53, 60, 89, 118}
FOCUS = {
    35: [4],
    37: [13, 17, 18, 19, 23],
    38: [11, 16],
    39: [2, 4, 7, 9, 10, 11],
    40: [9, 10, 12, 13],
    9: [3, 5, 6, 7, 10, 11, 12, 13],
    16: [10],
    28: [4],
    52: [3],
    60: [6],
}


def save(file, x):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(x, ensure_ascii=False, indent=2) + "\n")


def load(f):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"duplicate {k}")
            out[k] = v
        return out

    return json.loads(f.read_text(), object_pairs_hook=unique)


def copy(repo, p, line, dst):
    choices = (
        [
            repo / f"data/linecrops/p{p:03d}/l{line:02d}.jpg",
            repo / f"data/lines/p{p:03d}/l{line:02d}.png",
        ]
        if line is not None
        else [repo / f"data/pages/p{p:03d}.png"]
    )
    for src in choices:
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            out = dst.with_suffix(src.suffix)
            shutil.copyfile(src, out)
            return
    raise FileNotFoundError(choices)


def focus(repo, out, seed):
    rng = random.Random(seed)
    held = set(load(repo / "config/folds.json")["test_pages_excluded"])
    assert held.isdisjoint(FOCUS)
    cases = [(p, i) for p, ll in FOCUS.items() for i in ll]
    rng.shuffle(cases)
    out.mkdir(parents=True, exist_ok=False)
    mapping = {}
    for j, (p, i) in enumerate(cases, 1):
        key = f"R{j:02d}"
        mapping[key] = name((p, i))
        copy(repo, p, i, out / "rows" / key)
    for p in FOCUS:
        copy(repo, p, None, out / "pages" / f"p{p:03d}")
    save(out / "PRIVATE.json", mapping)


def pick(rows, n, rng):
    # Eligibility uses only the prior hypotheses, line IDs and existence of other archived rows.
    pool = {True: [], False: []}
    for r in rows:
        p, i = r["key"]
        if p in SKIP or len(letters(r["best"])) < 4:
            continue
        if not any(t["key"][0] == p and 0 < abs(t["key"][1] - i) <= 3 for t in rows):
            continue
        pool[r["first"] == r["strict"] == r["best"]].append(r)
    for v in pool.values():
        rng.shuffle(v)
    # Work in rounds to spread the sample over pages, while guarding against overlap.
    selected = []
    counts = Counter()
    for label in [True, False] * n:
        v = pool[label]
        if not v:
            raise ValueError("Too few eligible lines. Set a smaller --n.")
        ix = min(range(len(v)), key=lambda i: counts[v[i]["key"][0]])
        row = v.pop(ix)
        selected.append((label, row))
        counts[row["key"][0]] += 1
    return selected


def make(repo, out, n, seed, images):
    if n < 1:
        raise ValueError("positive n required")
    cfg = load(repo / "config/folds.json")
    rng = random.Random(seed)
    allcases = []
    for k in range(3):
        data = read(repo, k)
        f = cfg["folds"][k]
        assert (
            len(data["rows"]) == f["scored_lines"]
            and data["tokens"] == f["scored_tokens"]
        )
        rows = {tuple(r["key"]): r for r in data["rows"]}
        assert len(rows) == len(data["rows"])
        assert {p for p, i in rows} <= set(f["pages"]) and set(f["pages"]).isdisjoint(
            cfg["test_pages_excluded"]
        )
        selected = pick(data["rows"], n, rng)
        for label, r in selected:
            allcases.append((k, label, r, rows))
    rng.shuffle(allcases)
    out.mkdir(parents=True, exist_ok=False)
    private = {}
    for j, (k, label, r, rows) in enumerate(allcases, 1):
        p, i = r["key"]
        tag = f"C{j:03d}"
        private[tag] = dict(
            fold=k,
            agreement=label,
            **{key: r[key] for key in ["key", "first", "strict", "best", "ref"]},
        )
        context = {
            str(offset): rows[p, i + offset]["best"]
            for offset in range(-3, 4)
            if offset and (p, i + offset) in rows
        }
        save(out / "context" / f"{tag}.json", context)
        save(
            out / "previous" / f"{tag}.json",
            {key: r[key] for key in ["first", "strict", "best"]},
        )
        if images:
            copy(repo, p, i, out / "eyes" / tag)
            copy(repo, p, None, out / "page" / tag)
    save(out / "PRIVATE.json", private)
    save(
        out / "template.json",
        {
            key: {
                "reading": None,
                "support": "",
                "test": "",
                "observation": "",
                "alternative": "",
            }
            for key in private
        },
    )
    print(len(private), "cases. Keep PRIVATE.json and the project away from readers.")


def score(private, answers):
    if not private or answers.keys() != private.keys():
        raise ValueError("all and only assigned IDs required")
    tables = {}
    details = {}
    for tag, r in private.items():
        v = answers[tag]
        if not isinstance(v.get("reading"), str):
            raise TypeError("missing reading " + tag)
        if v["reading"] != r["best"] and (
            v["support"] not in ["visual", "layout", "context", "mixed"]
            or not v["observation"].strip()
        ):
            raise ValueError(f"{tag} changed without evidence type or observation")
        r = dict(r, new=v["reading"])
        g = letters(r["ref"])
        a = letters(r["best"])
        b = letters(r["new"])
        known = set(a + letters(r["strict"]) + letters(r["first"]))
        old = matched(g, a)
        new = matched(g, b)
        metrics = {
            "rows": 1,
            "tokens": len(r["ref"].split()),
            "base": edits(r, "best"),
            "reader": edits(r, "new"),
            "before_letters": edits(r, "best", True),
            "after_letters": edits(r, "new", True),
            "changed": int(r["best"].split() != r["new"].split()),
            "gained": len(new - old),
            "lost": len(old - new),
            "novel": sum(w not in known for w in b),
            "novel_right": sum(g[i] not in known for i in new - old),
        }
        delta = metrics["reader"] - metrics["base"]
        metrics.update(delta=delta, better=int(delta < 0), worse=int(delta > 0))
        details[tag] = metrics
        for z in (
            "all",
            "agreement" if r["agreement"] else "difference",
            f"fold{r['fold']}",
        ):
            tables.setdefault(z, Counter()).update(metrics)
    return {"tables": tables, "by_case": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for mode in ("make", "focus"):
        t = sub.add_parser(mode)
        t.add_argument("repo", type=Path)
        t.add_argument("out", type=Path)
        t.add_argument("--seed", type=int, default=1730)
        if mode == "make":
            t.add_argument(
                "--n",
                type=int,
                default=10,
                help="targets per fold per agreement stratum",
            )
            t.add_argument(
                "--images", action="store_true", help="requires local worker assets"
            )
    t = sub.add_parser("score")
    t.add_argument("private", type=Path)
    t.add_argument("answers", type=Path)
    t.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.cmd == "make":
        make(args.repo, args.out, args.n, args.seed, args.images)
    elif args.cmd == "focus":
        focus(args.repo, args.out, args.seed)
    else:
        results = score(load(args.private), load(args.answers))
        save(args.out, results)
        print(json.dumps(results["tables"], indent=2))


if __name__ == "__main__":
    main()
