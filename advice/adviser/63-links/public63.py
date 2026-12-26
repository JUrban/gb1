"""Public counts, a two-row challenge and controlled grouping on the 1929/30 archives."""

import json
import sys
from collections import Counter, defaultdict
from itertools import product

from links63 import ADVISER, HERE, M, compare, page, require, worker


def bounds():
    paired = json.loads((ADVISER / "paired-counts.json").read_bytes())
    visible = json.loads((ADVISER / "visible-counts.json").read_bytes())
    panels = json.loads((ADVISER / "notebook-panels.json").read_bytes())
    out = {}
    for key in ("all", "alice_61", "outside_all_repeats"):
        name = "1934" if key == "all" else "1934_" + key
        g = paired[name]["layout"]
        c = paired[name]["all"]
        v = visible[name]["first"]
        require(
            (paired[name]["pages"], g["rows"])
            == (panels[key]["pages"], panels[key]["proposed"]),
            "panel mismatch",
        )
        require(
            v["components"] == c["components"] == g["groups"] - g["supplemental"],
            "components",
        )
        out[key] = {
            "pages": paired[name]["pages"],
            "rows": g["rows"],
            "components": c["components"],
            "many": g["many"],
            "many_rows": g["many_rows"],
            "max_indirect_cancellations": g["many_rows"] - g["many"],
            "retained": v["astra"],
            "matched": v["first_matched"],
            "shifted": visible[name]["first_shifted"]["first_matched"],
            "eligible": c["eligible"],
            "literal": c["first_exact"],
            "word_exact": c["first_word_exact"],
            "min_wordless_literal": c["first_exact"] - c["first_word_exact"],
        }
    return out


def toy(join=True, swap=False, reverse=True):
    """Synthetic labelled letters and flags. Each text region names only its own row."""
    common = {"page": "B001", "image_size": [100, 40], "geometry_sha256": "synthetic"}
    rows = dict(**common, lines=[], layers=list(worker.LAYERS))
    dip = dict(**common, stage="diplomatic", lines=[])
    words = ["der Satz", "der Schluss"]
    math = ["$x+x=z$", "$y+y=z$"]
    for i in range(2):
        j = 1 - i if swap else i
        text = words[j] + " ¤"
        events = {"roles": [], "struck": "all"} if i == 1 else None
        toks = [
            {"text": w, "formula": False, "struck": bool(i), "cls": "H"}
            for w in words[j].split()
        ]
        toks.append(
            {"formula": True, "tex": math[j], "struck": bool(i), "second": "same"}
        )
        row = {
            "line": i,
            "layout": events,
            "tokens": toks,
            "bbox": [0, 20 * i, 100, 20 * i + 20],
        }
        row.update({k: text for k in worker.LAYERS})
        if i:
            row["final"] = ""
        rows["lines"].append(row)
    for i in [1, 0] if reverse else [0, 1]:
        dip["lines"].append(
            {
                "id": len(dip["lines"]) + 1,
                "rows": [i],
                "bbox": rows["lines"][i]["bbox"],
                "role": "body",
                "text": words[i] + " " + math[i] + (" ⟦alt⟧" if not i else ""),
                "confidence": "high",
            }
        )
    if join:
        dip["lines"].append(
            {
                "id": 3,
                "rows": [0, 1],
                "bbox": [0, 0, 100, 40],
                "role": "body",
                "text": "",
                "confidence": "low",
            }
        )
    return rows, dip


def demonstration():
    out = {}
    for join, swap, reverse in product((False, True), repeat=3):
        data = page(*toy(join, swap, reverse))
        flags = data["layout"]
        f = data["formula_marks"]
        v = data["visible:first"]
        tag = "_".join(
            [
                "joined" if join else "separate",
                "swapped" if swap else "same",
                "reverse" if reverse else "ordered",
            ]
        )
        out[tag] = {
            "cancelled": flags["struck_all_cancelled_there"],
            "direct_cancelled": flags["struck_all_cancelled_there_direct"],
            "formula_pairs": f["agreed"],
            "direct_pairs": f["agreed_direct"],
            "exact": f["agreed_same"],
            "exact_direct": f["agreed_same_direct"],
            "words": v["matched"],
            "words_direct": v["direct"],
            "words_forced_indirect": v["indirect_mandatory"],
        }
    return out


def pairs(rows):
    by_page = defaultdict(dict)
    for r in rows:
        by_page[r.page][r.line] = r
    for _, lines in sorted(by_page.items()):
        pending = None
        for i, r in sorted(lines.items()):
            if pending is not None and i == pending.line + 1:
                yield pending, r
                pending = None
            else:
                pending = r


def tokens(text):
    return M.C.project(text, False).words


def trial(a, b, version, reverse=False, move=False):
    # The public reference has formula markers, so project with the local convention.
    # A clean body region per line then contains exactly the retained runs.
    order = (b, a) if reverse else (a, b)
    visible = [(w, (r.line,)) for r in order for w in tokens(r.ref)]
    reading = [(w, r.line) for r in (a, b) for w in tokens(getattr(r, version))]
    if move:
        i = next(j for j, (_, k) in enumerate(reading) if k == b.line)
        reading[i] = (reading[i][0], a.line)
    c = compare(visible, reading)
    if not reverse and not move:
        separate = sum(
            M.V.common(tokens(r.ref), tokens(getattr(r, version)))[0] for r in (a, b)
        )
        require(separate == c["direct"], "boundary mismatch")
    return c


def replay():
    sys.path.insert(0, str(HERE.parent / "62-neighbours"))
    from source62 import load

    rows = load()
    sample = list(pairs(rows))
    out = defaultdict(Counter)
    used = {(r.page, r.line) for pair in sample for r in pair}
    require(
        len(used) == 2 * len(sample)
        and all(a.page == b.page and a.line + 1 == b.line for a, b in sample),
        "invalid pairs",
    )
    out["pool"].update(
        archive=len(rows),
        pairs=len(sample),
        pages=len({p for p, _ in used}),
        unpaired=len(rows) - len(used),
    )
    for a, b in sample:
        for order in ("ordered", "reverse"):
            c = {}
            for version in ("initial", "strict", "final"):
                counts = trial(a, b, version, order == "reverse")
                out[order + "_" + version].update(counts)
                c[version] = counts
            signs = []
            for k in ("matched", "direct"):
                v = c["final"][k] - c["initial"][k]
                signs.append("gain" if v > 0 else "loss" if v < 0 else "tie")
            out[order + "_optical_to_ink"]["_to_".join(signs)] += 1
        for version in ("ref", "final"):
            if not tokens(getattr(b, version)):
                continue
            before = trial(a, b, version)
            after = trial(a, b, version, move=True)
            require(
                before["matched"] == after["matched"],
                "moved word changed pooled length",
            )
            change = after["direct"] - before["direct"]
            require(abs(change) <= 1, "unexpected size of one-word effect")
            if version == "ref":
                require(change == -1, "perfect-copy control")
            c = out["move_" + version]
            c.update(
                pairs=1,
                matched=before["matched"],
                before=before["direct"],
                after=after["direct"],
                loss=int(change < 0),
                gain=int(change > 0),
                tie=int(change == 0),
            )
    return out


if __name__ == "__main__":
    print(
        json.dumps(
            {"inventory": bounds(), "invented": demonstration(), "archive": replay()},
            indent=2,
            sort_keys=True,
        )
    )
