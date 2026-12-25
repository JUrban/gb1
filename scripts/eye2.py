#!/usr/bin/env python
"""Second look with two readings: a folder for a reader who settles two independent readings of a page against the ink.

    scripts/eye2.py READINGS OUT --pages 13,20 --a DIR --b DIR [--swap 20] --gallery G --crops CROPS

READINGS: the numbered readings folder of a pipeline run (OUT/passes/readings; only the row list is used);
--a / --b: answer folders in the format of scripts/eye.py (answers/pNNN.json) or, for a recogniser's reading, a
readings folder (then the row's `lm_text` is shown); --swap: pages on which the two are shown in the other order.
The folder gets pages/pNNN.txt (rows with A and B), sheets, rows, gallery, INSTRUCTIONS.md (config/look_two.md with
the script section of config/eye.md) and answers/.  No reference, no third reading."""
import argparse, json, os, re, shutil, sys, tempfile, types

ROOT = "/project"
sys.path.insert(0, f"{ROOT}/scripts")


def load(d, page):
    """{row: (text, sure, doubt, extra lines)} of one page from an eye answer folder or a readings folder.
    For a recogniser's reading the extra lines are its letters before the dictionary and the words it is
    less sure of (posterior below 0.7) with their best alternative."""
    f = f"{d}/p{page:03d}.json"
    j = json.load(open(f, encoding="utf-8"))
    if "rows" in j:
        return {int(k): ((v.get("reading") or "").strip(), v.get("sure"), v.get("doubt") or [], []) for k, v in j["rows"].items()}
    out = {}
    for l in j["lines"]:
        t = (l.get("lm_text") or "").strip()
        extra = []
        if t and (l.get("greedy") or "").strip():
            extra.append(f"letters before the dictionary: {l['greedy'].strip()}")
        weak = [f"{w} ({q:.2f}" + (f"; or {alts[0][0]}" if alts else "") + ")" for w, q, alts in (l.get("confusion") or []) if q < 0.7 and w.strip("¤ ().,:;")]
        if weak:
            extra.append("less sure of: " + ", ".join(weak))
        out[int(l["line"])] = (t, None, [], extra)
    return out


def is_network(d, page):
    return "rows" not in json.load(open(f"{d}/p{page:03d}.json", encoding="utf-8"))


def main():
    import look_again
    ap = argparse.ArgumentParser()
    ap.add_argument("readings"); ap.add_argument("out"); ap.add_argument("--pages", required=True)
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--swap", default="")
    ap.add_argument("--gallery", required=True); ap.add_argument("--crops", required=True); ap.add_argument("--per-sheet", type=int, default=5)
    a = ap.parse_args()
    pages = [int(x) for x in a.pages.split(",")]; swap = {int(x) for x in a.swap.split(",") if x}
    tmp = tempfile.mkdtemp()
    for p in pages:                                      # row list only: nothing of the run's own reading goes into the folder
        d = json.load(open(f"{a.readings}/p{p:03d}.json"))
        json.dump(dict(page=d.get("page"), blind=True, lines=[dict(line=l["line"], lm_text="-", nbest=[]) for l in d["lines"]]),
                  open(f"{tmp}/p{p:03d}.json", "w"))
    look_again.build(types.SimpleNamespace(stage1=[], out=a.out, per_sheet=a.per_sheet, gallery=a.gallery, crops=a.crops, eye=None), pages, tmp, False)
    shutil.rmtree(tmp)
    for p in pages:
        A, B = load(a.a, p), load(a.b, p)
        if p in swap:
            A, B = B, A
        da, db = (a.b, a.a) if p in swap else (a.a, a.b)
        out = [f"PAGE {p:03d}", ""]
        for name, d in (("A", da), ("B", db)):
            if is_network(d, p):
                out += [f"{name} is the reading of the trained network on this page: it never leaves a gap, and a word it does not know",
                        "comes out as a similar frequent word; its letters before the dictionary are given under its reading.", ""]
        for li in sorted(set(A) | set(B)):
            out.append(f"row {li:02d}")
            for name, R in (("A", A), ("B", B)):
                t, sure, doubt, more = R.get(li, ("", None, [], []))
                extra = ([f"sure {sure}"] if sure is not None else []) + ([f"doubtful: {', '.join(map(str, doubt))}"] if doubt else [])
                out.append(f"  {name} : {t if t else '(nothing)'}" + (f"      [{'; '.join(extra)}]" if extra else ""))
                out += [f"      {name} {m}" for m in more]
            out.append("")
        open(f"{a.out}/pages/p{p:03d}.txt", "w", encoding="utf-8").write("\n".join(out))
    eye_md = open(f"{ROOT}/config/eye.md", encoding="utf-8").read()
    script = eye_md[eye_md.index("## How the script works"):eye_md.index("## How to work")].rstrip()
    n = len(json.load(open(f"{a.gallery}/index.json", encoding="utf-8")))
    text = open(f"{ROOT}/config/look_two.md", encoding="utf-8").read().replace("@SCRIPT@", script)
    open(f"{a.out}/INSTRUCTIONS.md", "w", encoding="utf-8").write(re.sub(r"\d+ spellings", f"{n} spellings", text))
    json.dump({"a": a.a, "b": a.b, "swapped_on": sorted(swap)}, open(f"{a.out}.key.json", "w"))
    bad = [f for f in os.listdir(f"{a.out}/pages") if "raw   :" in open(f"{a.out}/pages/{f}", encoding="utf-8").read()]
    print(f"{len(pages)} pages -> {a.out}; A/B swapped on {sorted(swap)}; page files with a recogniser line: {bad}")


if __name__ == "__main__":
    main()
