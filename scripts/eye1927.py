#!/usr/bin/env python
"""The image-only reader's answers on pages of a pipeline run, as a readings folder that scripts/score1927.py can score.

    scripts/eye1927.py OUT_OF_PIPELINE EYE_ANSWERS... --to DIR
writes DIR/readings/<page name>.json (rows in order, `lm_text` = the reader's row; an outline left open is kept as the
token ⟨?⟩, which has no letter and so counts as a missing word) and DIR/pages.json."""
import argparse, glob, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from eye import eye_text          # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("eye", nargs="+"); ap.add_argument("--to", required=True)
a = ap.parse_args()
names = json.load(open(f"{a.out}/passes/pages.json"))          # {"001": page name}
os.makedirs(f"{a.to}/readings", exist_ok=True)
man = [m for m in json.load(open(f"{a.out}/pages.json"))]
done, gaps, rows = [], 0, 0
for d in a.eye:
    for f in sorted(glob.glob(f"{d}/p*.json")):
        j = json.load(open(f, encoding="utf-8"))
        name = names[f"{int(j['page']):03d}"]
        lines = []
        for k in sorted(j["rows"], key=int):
            t = re.sub(r"⟨[^⟩]*⟩", "⟨?⟩", eye_text(j["rows"][k]))
            gaps += t.count("⟨?⟩"); rows += 1
            lines.append(dict(line=int(k), lm_text=t))
        json.dump(dict(page=name, reader="image-only reader (scripts/eye.py)", blind=True, lines=lines),
                  open(f"{a.to}/readings/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
        done.append(name)
json.dump([m for m in man if m["name"] in done], open(f"{a.to}/pages.json", "w"), indent=1)
print(f"{len(done)} pages, {rows} rows, {gaps} outlines left open -> {a.to}")
