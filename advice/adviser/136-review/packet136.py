"""Print a six-question offline review sheet to stdout. Keep output outside Git."""

import base64
import json

import cv2

from archive136 import eligible
from queue136 import collect, ink132, logic132, queues


def crop(image, centres):
    x, y = zip(*centres, strict=True)
    # The centres use half-size coordinates. Keep the entire stroke above
    # each formula and the original scale. Never paint a highlight on ink.
    left, top = 2 * max(0, min(x) - 116), 2 * max(0, min(y) - 38)
    right, bottom = 2 * (max(x) + 116), 2 * (max(y) + 29)
    rgb = image[top:bottom, left:right]
    ok, encoded = cv2.imencode(".png", rgb[:, :, ::-1])
    if not ok:
        raise ValueError("missing crop")
    return base64.b64encode(encoded).decode("ascii")


def render(d):
    available = eligible(d.keys, d.skeleton)
    requests = queues(d.groups, d.scores, available)["proof"][:6]
    coords, _, _ = logic132.read()
    records = json.loads((ink132.ROOT / "annotations/pages_manifest.json").read_text())
    pages = {
        r["page"]: ink132.from_original(r) for r in records if r["page"] in (49, 50, 51)
    }
    print("""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bernays · Six formula checks</title>
<style>
body{max-width:44rem;margin:2rem auto;padding:0 1rem;color:#182e3a;font:1.04rem/1.55 system-ui}
h1{font:700 2.1rem Georgia,serif}h2{font-size:1.1rem}small,summary{color:#165953}
section{break-inside:avoid;border-top:1px solid #aec4c0;margin:1.5rem 0}
img{display:block;max-width:100%;margin:.6rem 0}summary{cursor:pointer}
</style>
<small>1929/30 · Pages 49–51 · Study 136</small>
<h1>Which letters carry a short bar?</h1>
<p>Read the two letters of the central expression, left to right.
A long line above the whole formula separates a conclusion from its premises.
Look for short strokes over individual letters. Record a first reading,
then open the proof and record a second. Leave any unclear letter open.</p>
<p>Use 0 for plain, 1 for barred and ? for unsure.
Record the address and two pairs of signs on a separate sheet.</p>""")
    for number, i in enumerate(requests, 1):
        key = d.keys[i]
        proof = next(p for p in d.proofs if 2 * i in p.idx)
        page, x, y = coords[key]
        single = crop(pages[page], [(x, y)])
        context = crop(pages[page], [coords[k][1:] for k in proof.nodes])
        print(f"""<section><h2>{number} · {key}</h2>
<img alt="Expression at {key}" src="data:image/png;base64,{single}">
<details><summary>Show the full proof</summary>
<img alt="Proof containing {key}" src="data:image/png;base64,{context}">
</details></section>""")
    print("</html>")


if __name__ == "__main__":
    render(collect())
