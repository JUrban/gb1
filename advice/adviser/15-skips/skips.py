"""Flag stretches to reread where an optical witness continues past a reader.

Use after freezing both readings. No reference or transcription source is loaded.
"""

import argparse
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.path[:0] = [str(KIT.parents[2] / "src"), str(KIT.parents[2] / "scripts")]
from score1927 import words


def check(network, reader, groups=None, limit=4):
    a, b = words(network), words(re.sub(r"⟨[^⟩]*⟩", " ", reader))
    visual = (
        None if groups is None or "¤" in reader or "„ „" in reader else groups - len(b)
    )
    donor = len(a) - len(b)
    if donor < limit and (visual is None or visual < limit):
        return None
    return {
        "first_words": len(a),
        "later_words": len(b),
        "excess_words": donor,
        "excess_groups": visual,
        "formula_or_ditto": "¤" in reader or "„ „" in reader,
    }


def load(f):
    return json.loads(f.read_text(encoding="utf-8"))


def image_counts(base, name):
    sys.path.insert(0, str(KIT.parent / "14-reread"))
    import cv2
    from geometry import measure

    from pages import load_rgb
    from segment import segment_page

    cv2.setNumThreads(1)
    (item,) = [p for p in load(base / "pages.json") if p["name"] == name]
    seg = segment_page(load_rgb(base / item["image"]))
    g = list(measure(seg))
    counts = {}
    for info in load(base / "lines" / (name + ".json"))["lines"]:
        i = info["line"]
        line = seg["lines"][i]
        if info["bbox"] != [line.x0, line.y0, line.x1, line.y1]:
            raise ValueError(f"{name}, row {i}: geometry drift")
        counts[i] = g[i][1]
    return counts


def inspect(base, answers, visual=False, limit=4):
    names = load(base / "passes/pages.json")
    out = []
    total = 0
    pages = set()
    for folder in answers:
        files = sorted(folder.glob("p*.json"))
        if not files:
            raise ValueError("no image answers")
        for path in files:
            j = load(path)
            p = int(j["page"])
            if int(path.stem[1:]) != p or p in pages:
                raise ValueError(f"mismatched or duplicate page {p}")
            pages.add(p)
            name = names[f"{p:03d}"]
            optical = load(base / "passes/readings" / f"p{p:03d}.json")
            lines = optical["lines"]
            net = {int(l["line"]): l.get("lm_text") or "" for l in lines}
            reader = {int(i): v for i, v in j["rows"].items()}
            if (
                len(net) != len(lines)
                or len(reader) != len(j["rows"])
                or reader.keys() != net.keys()
            ):
                raise ValueError(f"{p}: unpaired or duplicate rows")
            groups = image_counts(base, name) if visual else None
            for i, v in sorted(reader.items()):
                if not isinstance(v.get("reading"), str):
                    raise TypeError(
                        "expected an image reader answer with a reading field on every row"
                    )
                total += 1
                row = check(net[i], v["reading"], groups[i] if visual else None, limit)
                if row:
                    out.append({"page": p, "image": name, "line": i, **row})
    return {"pages": len(pages), "rows": total, "flags": out}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pipeline", type=Path)
    ap.add_argument("answers", type=Path, nargs="+")
    ap.add_argument("--visual", action="store_true")
    ap.add_argument("--limit", type=int, default=4)
    a = ap.parse_args()
    if a.limit < 1:
        ap.error("positive limit required")
    print(json.dumps(inspect(a.pipeline, a.answers, a.visual, a.limit), indent=2))


if __name__ == "__main__":
    main()
