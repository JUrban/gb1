"""Audit where each word of a layout presentation came from. Never write a reading."""

import argparse
import copy
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import layout_pass as lp
import score1927 as score


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def optional(path):
    return load(path) if path.exists() else {}


def pages_from(run, folder, sub):
    """Match the worker's apply path, validating page and version metadata where present."""
    pages = []
    names = [p["name"] for p in load(run / "pages.json")]
    if len(set(names)) != len(names):
        raise ValueError("duplicate image names")
    keys = optional(folder / "pages.json")
    prints = optional(folder / "made_from.json").get("rows", {})
    checks = Counter()
    for i, name in enumerate(names, 1):
        path = run / sub / (name + ".json")
        if not path.exists():
            continue
        lines = load(path)["lines"]
        if len({l["line"] for l in lines}) != len(lines):
            raise ValueError(f"{name} duplicate row")
        key = f"{i:03d}"
        path = folder / "answers" / ("p" + key + ".json")
        record = optional(path)
        if path.exists():
            checks["answers"] += 1
            if key in keys:
                if keys[key] != name:
                    raise ValueError("page mapping changed")
                checks["named"] += 1
            if name in prints:
                if prints[name] != lp.fingerprint(lines):
                    raise ValueError(f"stale layout at {name}")
                checks["fingerprinted"] += 1
        rows = [
            e
            for e in record.get("rows", [])
            if isinstance(e, dict) and isinstance(e.get("row"), int) and lp.used(e)
        ]
        marks = [
            m for m in record.get("marks") or [] if isinstance(m, dict) and lp.used(m)
        ]
        pages.append(
            {
                "name": name,
                "lines": lines,
                "rows": rows,
                "marks": marks,
                "review_marks": [
                    m
                    for m in record.get("marks") or []
                    if isinstance(m, dict) and not lp.used(m)
                ],
                "number": record.get("page_number"),
                "order": record.get("order"),
            }
        )
    if not checks["answers"]:
        raise ValueError("no layout answers")
    return pages, checks


def trace(pages, remove=False):
    """Replay with a unique ID for every whitespace token, including punctuation and formulas."""
    tags = []
    origins = {}
    by_id = {}
    for p in pages:
        name = p["name"]
        lines = []
        for l in p["lines"]:
            row = l["line"]
            ids = []
            for j, text in enumerate(lp.row_text(l).split(), 1):
                key = name, row, j
                if key in origins:
                    raise ValueError("duplicate token key")
                origins[key] = text
                tag = f"t{len(origins)}"
                by_id[tag] = key
                ids.append(tag)
            lines.append({"line": row, "lm_text": " ".join(ids)})
        tags.append({**p, "lines": lines})
    real, notes = lp.present_run(pages, remove, True)
    symbolic, _ = lp.present_run(tags, remove, True)
    source, _ = lp.present_run(tags, remove, False)

    def tokens(view):
        return Counter(
            w
            for lines in view.values()
            for line in lines.values()
            for w in line.split()
        )

    if tokens(source) != tokens(symbolic):
        raise ValueError("movement duplicated or lost a token")
    out = {}
    for p in pages:
        name = p["name"]
        order = [l["line"] for l in p["lines"]]
        if p.get("order") and sorted(p["order"]) == sorted(order):
            order = p["order"]
        out[name] = {}
        for row in order:
            keys = [by_id[w] for w in symbolic[name][row].split()]
            back = " ".join(origins[t] for t in keys)
            if back != real[name][row]:
                raise ValueError("location replay changed the reading")
            out[name][row] = keys
    return out, origins, notes


def validate_saved(folder, view, origins):
    for name, expected in view.items():
        lines = load(folder / (name + ".json"))["lines"]
        if list(expected) != [l["line"] for l in lines]:
            raise ValueError("saved row order changed")
        for l in lines:
            if (
                "layout_sources" in l
                and [tuple(t) for t in l["layout_sources"]] != expected[l["line"]]
            ):
                raise ValueError(f"saved locations differ at {name}")
            if [origins[t] for t in expected[l["line"]]] != lp.row_text(l).split():
                raise ValueError(f"saved layout output differs at {name}")
    return len(view)


def support(ref, hyp, marked):
    """Among maximum-length ordered matches, min and max hits on marked hypothesis positions."""
    if len(hyp) != len(marked):
        raise ValueError("inconsistent attribution length")
    # (best length, negative minimum contribution, maximum contribution).
    prev = [(0, 0, 0)] * (len(hyp) + 1)
    for r in ref:
        row = [(0, 0, 0)]
        for j, h in enumerate(hyp, 1):
            options = [prev[j], row[-1]]
            if h == r:
                n, a, b = prev[j - 1]
                flag = int(marked[j - 1])
                options.append((n + 1, a - flag, b + flag))
            top = max(x[0] for x in options)
            best = [x for x in options if x[0] == top]
            row.append((top, max(x[1] for x in best), max(x[2] for x in best)))
        prev = row
    n, a, b = prev[-1]
    return n, -a, b


def words_at(keys, origins):
    words = []
    locations = []
    for t in keys:
        tokens = score.words(origins[t])
        words.extend(tokens)
        locations.extend([t] * len(tokens))
    return words, locations


def report_block(ref, keys, origins, groups):
    hyp, loc = words_at(keys, origins)

    def metric(x):
        return [score.infix(ref, x)[0], score.not_found(ref, x)]

    results = {
        "reference": len(ref),
        "reading": len(hyp),
        "score": metric(hyp),
        "groups": {},
    }
    for name, fn in groups.items():
        mask = [fn(t) for t in loc]
        if not any(mask):
            continue
        n, a, b = support(ref, hyp, mask)
        if n != len(ref) - results["score"][1]:
            raise ValueError("matches differ from scorer")
        results["groups"][name] = {
            "input": sum(mask),
            "hits": [a, b],
            "without": metric([w for w, m in zip(hyp, mask, strict=True) if not m]),
        }
    return results


def transfers(view, origins, training):
    moves = defaultdict(list)
    for dst, lines in view.items():
        for keys in lines.values():
            for t in keys:
                if t[0] != dst:
                    moves[t[0], dst].append(t)
    for (src, dst), keys in sorted(moves.items()):
        words, loc = words_at(keys, origins)
        overlap = {
            tag: sum(t[:2] in member for t in loc) for tag, member in training.items()
        }
        yield {
            "source": src,
            "destination": dst,
            "source_rows": sorted({t[1] for t in keys}),
            "tokens": len(keys),
            "words": len(words),
            "from_training": overlap,
        }


def at12(view, origins, training, reference):
    numbers = load(ROOT / "annotations/ms1927/mapping.json")["pages"]
    blocks = load(reference)
    idx = next(i for i, b in enumerate(blocks) if b["page"] == 12)
    if blocks[idx + 1]["page"] != 13:
        raise ValueError("changed block window")
    (dest,) = [n for n in view if numbers.get(n) == 12]
    ref = score.words(blocks[idx]["text"])
    if len(ref) != 401:
        raise ValueError("changed block 12 length")
    keys = [key for row in view[dest].values() for key in row]
    groups = {f"page_{p}": (lambda t, p=p: numbers.get(t[0]) == p) for p in (11, 15)}
    groups.update({tag: (lambda t, s=s: t[:2] in s) for tag, s in training.items()})
    return report_block(ref, keys, origins, groups)


def transplant(pages, donor):
    """Diagnostic only. Copy the donor move from 11 to 12, never a reading or a target mark."""
    result = copy.deepcopy(pages)
    mapping = load(ROOT / "annotations/ms1927/mapping.json")["pages"]

    def page11(q):
        (p,) = [p for p in q if mapping.get(p["name"]) == 11]
        return p

    def goes12(p):
        return [
            r
            for r in p["rows"]
            if r.get("role") == "insertion"
            and lp._digits((r.get("target") or {}).get("page")) == "12"
            and (r.get("target") or {}).get("row") is None
        ]

    src = page11(result)
    (entry,) = goes12(page11(donor))
    if goes12(src):
        raise ValueError("already has a 11 -> 12 insertion")
    if entry.get("words"):
        raise ValueError("expected a whole-row block")
    src["rows"].append(copy.deepcopy(entry))
    return result


def review_target(pages):
    """What if a second reader confirmed just the one uncertain position at 12.08?"""
    result = copy.deepcopy(pages)
    numbers = load(ROOT / "annotations/ms1927/mapping.json")["pages"]
    (target,) = [p for p in result if numbers.get(p["name"]) == 12]
    (mark,) = [
        m
        for m in target["review_marks"]
        if m.get("sure") == "unsure"
        and lp._digits(m.get("from_page")) == "11"
        and m.get("row") == 8
    ]
    if not any(
        l["line"] == 8
        and 0 <= int(mark.get("after_word") or 0) <= len(lp.row_text(l).split())
        for l in target["lines"]
    ):
        raise ValueError("review position is outside recipient row")
    target["review_marks"].remove(mark)
    target["marks"].append({**mark, "sure": "probable"})
    return result


def train_keys(path):
    items = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    keys = {(r["page"], int(r["line"])) for r in items}
    if not keys or len(items) != len(keys):
        raise ValueError("empty or duplicated training inputs")
    return keys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("answers", type=Path, help="layout folder containing answers/")
    parser.add_argument("--sub", default="readings_corrected")
    parser.add_argument("--verify", type=Path, help="saved layers folder")
    parser.add_argument("--aligned", type=Path)
    parser.add_argument("--chain", type=Path)
    parser.add_argument("--reference", type=Path, help="for block 12 evaluator only")
    parser.add_argument(
        "--donor", type=Path, help="layout folder with a proposed insertion"
    )
    parser.add_argument(
        "--probe-mark",
        action="store_true",
        help="also try accepting the uncertain mark at 12.08, in memory only",
    )
    a = parser.parse_args()
    if a.probe_mark and not a.donor:
        parser.error("--probe-mark requires --donor")
    training = {
        tag: train_keys(path)
        for tag, path in [("X1", a.aligned), ("X1p", a.chain)]
        if path
    }
    pages, checks = pages_from(a.run, a.answers, a.sub)
    variants = {"as_recorded": pages}
    if a.donor:
        donor, _ = pages_from(a.run, a.donor, a.sub)
        variants["add_11_to_12"] = transplant(pages, donor)
        if a.probe_mark:
            variants["mark_only"] = review_target(pages)
            variants["both_ends"] = review_target(variants["add_11_to_12"])
    result = {"metadata": checks}
    for name, p in variants.items():
        view, origins, notes = trace(p)
        trace(p, True)
        item = {"transfers": list(transfers(view, origins, training)), "notes": notes}
        if a.verify and name == "as_recorded":
            item["matched_files"] = validate_saved(a.verify, view, origins)
        if a.reference:
            item["block12"] = at12(view, origins, training, a.reference)
        item["unused_requests"] = [
            {"destination": pg["name"], "row": m.get("row"), "source": m["from_page"]}
            for pg in p
            for m in pg.get("review_marks", [])
            if m.get("from_page") is not None
        ]
        result[name] = item
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
