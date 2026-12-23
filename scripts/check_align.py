#!/usr/bin/env python
"""Validate annotations/align/pNNN.txt and render a visual check sheet:
each aligned line image with the assigned text underneath."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from alignfmt import load, block_of, line_text, ROOT

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def check(page: int, render: bool = True, sub: str = "align"):
    """sub: folder below annotations/ ("align" = the working alignment; another
    name for an independent second pass, whose sheets go to data/align_preview_<sub>)."""
    prev = "align_preview" if sub == "align" else f"align_preview_{sub}"
    al = load(page, sub)
    if al is None:
        print(f"p{page:03d}: no alignment file"); return False
    b = block_of(page)
    L = json.load(open(f"{ROOT}/data/lines/p{page:03d}.json"))
    ids = [l["line"] for l in L["lines"]]
    ok = True
    for lid in ids:
        if lid not in al:
            print(f"p{page:03d}: line {lid} missing in alignment file"); ok = False
    for lid in al:
        if lid not in ids:
            print(f"p{page:03d}: unknown line id {lid}"); ok = False
    used = {}
    n = len(b["tokens"]) if b else 0
    for lid, a in al.items():
        if isinstance(a["spec"], list):
            for i in a["spec"]:
                if not 0 <= i < n:
                    print(f"p{page:03d}: line {lid}: token index {i} out of range 0..{n-1}"); ok = False
                elif i in used:
                    print(f"p{page:03d}: token {i} ({b['tokens'][i]['t']}) used on lines {used[i]} and {lid}"); ok = False
                used[i] = lid
    if b and len(b["pages"]) == 1:
        miss = [i for i, t in enumerate(b["tokens"]) if i not in used and t["k"] in ("w", "m") and not t.get("ed")]
        if miss:
            runs = []
            for i in miss:
                if runs and i == runs[-1][1] + 1: runs[-1][1] = i
                else: runs.append([i, i])
            print(f"p{page:03d}: {len(miss)} word/formula tokens not assigned to any line:",
                  ", ".join(f"{a}-{c}" if a != c else str(a) for a, c in runs))
    if render:
        font = ImageFont.truetype(FONT, 22)
        rows = []
        for l in L["lines"]:
            a = al.get(l["line"])
            img = Image.open(f"{ROOT}/data/lines/p{page:03d}/l{l['line']:02d}.png").convert("L")
            img = Image.fromarray(255 - np.asarray(img))
            if a is None: txt = "(missing)"
            elif isinstance(a["spec"], str): txt = {"F": "[formula only]", "U": "[untranscribed shorthand]", "X": "[not text]"}[a["spec"]]
            else: txt = line_text(b, a["spec"])
            txt = f"{l['line']}{'!' if a and a['approx'] else ''}: {txt}"
            w = max(img.size[0] + 10, int(font.getlength(txt)) + 20, 600)
            row = Image.new("L", (w, img.size[1] + 34), 255)
            row.paste(img, (5, 0))
            ImageDraw.Draw(row).text((5, img.size[1] + 2), txt, fill=0, font=font)
            rows.append(row)
        W = max(r.size[0] for r in rows)
        sheet = Image.new("L", (W, sum(r.size[1] for r in rows)), 255)
        y = 0
        for r in rows:
            sheet.paste(r, (0, y)); y += r.size[1]
        os.makedirs(f"{ROOT}/data/{prev}", exist_ok=True)
        # split into parts of at most ~1250 px height at row boundaries (keeps them legible when viewed)
        parts, cur, hsum = [], [], 0
        for r in rows:
            if cur and hsum + r.size[1] > 1250:
                parts.append(cur); cur, hsum = [], 0
            cur.append(r); hsum += r.size[1]
        if cur:
            parts.append(cur)
        for old_f in os.listdir(f"{ROOT}/data/{prev}"):
            if old_f.startswith(f"p{page:03d}_"):
                os.remove(f"{ROOT}/data/{prev}/{old_f}")
        for k, part in enumerate(parts, 1):
            sh = Image.new("L", (W, sum(r.size[1] for r in part)), 255)
            y = 0
            for r in part:
                sh.paste(r, (0, y)); y += r.size[1]
            sh.save(f"{ROOT}/data/{prev}/p{page:03d}_{k}.png")
        print(f"p{page:03d}: check sheets:", " ".join(f"data/{prev}/p{page:03d}_{k}.png" for k in range(1, len(parts) + 1)))
    print(f"p{page:03d}: {'OK' if ok else 'PROBLEMS'}; lines {len(al)}; tokens assigned {len(used)}/{n}")
    return ok


if __name__ == "__main__":
    args = sys.argv[1:]
    sub = "align"
    if "--dir" in args:
        k = args.index("--dir"); sub = args[k + 1]; del args[k:k + 2]
    for a in args:
        check(int(a), sub=sub)
