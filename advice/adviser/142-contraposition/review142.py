"""Print a local comparison sheet with eight original columns and two page details."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "136-review"))
import packet136 as packet

# Interleave pages. IDs and reference readings do not go into the sheet.
ENDS = ("49.32", "51.13", "51.12a", "49.29a", "51.11a", "49.31b", "49.30", "51.14")


def sheet():
    coords, _, parents = packet.logic132.read()
    records = json.loads(
        (packet.ink132.ROOT / "annotations/pages_manifest.json").read_text()
    )
    pages = {
        r["page"]: packet.ink132.from_original(r)
        for r in records
        if r["page"] in (49, 51)
    }

    def show(keys, n):
        (page,) = {coords[k][0] for k in keys}
        data = packet.crop(pages[page], [coords[k][1:] for k in keys])
        print(
            f'<figure><figcaption>{n}</figcaption><img alt="Handwritten proof {n}" src="data:image/png;base64,{data}"></figure>'
        )

    print("""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Short bars in eight arguments</title>
<style>body{max-width:70rem;margin:2rem auto;padding:0 1rem;font:1rem/1.5 system-ui}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,27rem),1fr))}
figure{margin:1rem 0;break-inside:avoid}img{max-width:100%}summary{cursor:pointer}</style>
<body><h1>Short bars in eight arguments</h1>
<p>Copy each column in order. Mark every letter with a short bar above it.
A long line separates premises and conclusion. Keep a question mark for
each uncertain reading. Save your first answers separately.</p><main>""")
    rows = {}
    for n, key in enumerate(ENDS, 1):
        group = {key, *parents[key]}
        rows.setdefault(coords[key][0], set()).update(group)
        show(group, n)
    print("""</main><details><summary>Open the surrounding arguments after the first pass</summary>
<p>Which arguments belong together? For each proposed change give the number,
describe the ink and explain what the adjacent example adds.
Record any cases where two valid alternatives remain.</p>""")
    for letter, keys in zip("AB", rows.values(), strict=True):
        show(keys, letter)
    print("</details></body></html>")


if __name__ == "__main__":
    sheet()
