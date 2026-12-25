"""Private, read-only replay of reader activity for N20. No words in the output."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
from correct import corrected_line
from look_again import corrected_line2

N20 = [17, 18, 19, *range(22, 39)]


def distinct(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate key in input JSON")
        out[k] = v
    return out


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct)


def physical(p, key):
    match = re.fullmatch(r"(?:p(\d{3})\.)?(\d+)", key)
    if not match:
        raise ValueError("invalid row address")
    return int(match[1] or p), int(match[2])


def route(pages, keys, submissions, available):
    shown = {}
    text = {}
    for p in pages:
        menu = keys[f"{p:03d}"]
        assigned = submissions.get(p, {})
        if set(assigned) - set(menu):
            raise ValueError(f"text key outside page {p}")
        for key in menu:
            k = physical(p, key)
            if k in shown:
                raise ValueError(f"repeated physical address {k}")
            shown[k] = p
            if key in assigned:
                text[k] = assigned[key]
    if set(shown) != set(available):
        raise ValueError("mismatch between displayed and physical rows")
    return shown, text


def answers(d, stage, pages):
    available = {}
    for p in pages:
        path = d / stage / "answers" / f"p{p:03d}.json"
        if path.is_file():
            rec = read(path)
            if not isinstance(rec.get("rows"), list if stage == "layout" else dict):
                raise ValueError(f"invalid {stage} answers for page {p}")
            available[p] = rec["rows"]
    return available


def combine(table, group):
    result = Counter()
    for p in group:
        result.update(table[p])
    return dict(result)


def groups(pages):
    if list(pages) == N20:
        return {
            "layout": [pages[:5], pages[5:9], pages[9:13], pages[13:17], pages[17:]],
            "text": [pages[:9], pages[9:]],
            "image": [pages[i : i + 3] for i in range(0, len(pages), 3)],
        }
    return {stage: [pages] for stage in ("layout", "text", "image")}


def analysis(run, pages=N20):
    d = run / "passes"
    text = answers(d, "text", pages)
    look = answers(d, "look", pages)
    layout = answers(d, "layout", pages)
    lines = {}
    for p in pages:
        first = read(d / "readings" / f"p{p:03d}.json")
        if not first.get("blind"):
            raise ValueError("use blind inputs")
        for row in first["lines"]:
            k = p, int(row["line"])
            if k in lines:
                raise ValueError("repeated input line")
            lines[k] = row
    shown, stage1 = route(pages, read(d / "text/keys.json"), text, lines)
    stage2 = {}
    for p, items in look.items():
        for key, item in items.items():
            k = p, int(key)
            if k in stage2 or k not in lines or not isinstance(item.get("final"), str):
                raise ValueError(f"bad image response for {k}")
            stage2[k] = item
    tc = read(ROOT / "config/corrector_calibration.json")
    ic = read(ROOT / "config/look_again_calibration.json")
    a = {
        p: Counter(
            files=int(p in text),
            listed=len(text.get(p, {})),
            eligible=0,
            changed=0,
            foreign=0,
        )
        for p in pages
    }
    b = {
        p: Counter(
            files=int(p in look),
            listed=len(look.get(p, {})),
            eligible=0,
            looked=0,
            emptied=0,
            changed=0,
            checks=0,
            unsure=0,
            unclassified=0,
        )
        for p in pages
    }
    c = {
        p: Counter(files=int(p in layout), entries=len(layout.get(p, [])))
        for p in pages
    }
    cross = []
    for k, row in lines.items():
        p, i = k
        where = shown[k]
        if where != p:
            a[where]["foreign"] += 1
            cross.append([p, i, where])
        v1, v2 = stage1.get(k), stage2.get(k)
        t = corrected_line(row, v1, tc)
        u = corrected_line2(row, v1, v2, ic)
        if t:
            a[where]["eligible"] += 1
            a[where]["changed"] += int(t["changed"])
        if u:
            b[p]["eligible"] += 1
            b[p]["looked"] += int(u["looked"])
            b[p]["emptied"] += int("emptied" in u)
            b[p]["changed"] += int(u["changed"])
        for check in (v2 or {}).get("checks") or []:
            verdict = check.get("verdict")
            b[p]["checks"] += 1
            b[p]["unsure"] += int(verdict == "unsure")
            b[p]["unclassified"] += int(
                verdict not in ("confirmed", "corrected", "reverted", "unsure")
            )
    out = {"cross_page": [list(x) for x in sorted(cross)]}
    for stage, table in [("layout", c), ("text", a), ("image", b)]:
        out[stage] = {
            "total": combine(table, pages),
            "assignments": [
                {"pages": list(g), **combine(table, g)} for g in groups(pages)[stage]
            ],
            "per_page": table,
        }
    out["missing"] = {
        s: [p for p in pages if not table[p]["files"]]
        for s, table in [("layout", c), ("text", a), ("image", b)]
    }
    out["complete_files"] = not any(out["missing"].values())
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    opt = parser.parse_args()
    result = analysis(opt.run)
    print(json.dumps(result, indent=2))
    if not result["complete_files"]:
        raise SystemExit("incomplete submissions, do not interpret totals")
