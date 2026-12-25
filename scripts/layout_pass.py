#!/usr/bin/env python3
"""A layout step for pages read by pipeline.py: what is struck out, which rows are insertions and where they belong.

    layout_pass.py make  RUN OUT [--sub readings_corrected] [--only NAMES] [--pages LO-HI]
    layout_pass.py apply RUN OUT [--sub readings_corrected] [--to PREFIX]

`make` writes the folder for a reader who looks at the page as a whole and changes no word (config/layout.md):
OUT/pages/pNNN.jpg (reduced page, rows framed and numbered), pNNN_top/_bottom.jpg (the halves, enlarged),
pNNN_plain.jpg, pNNN.txt (rows with numbered words of the reading in RUN/SUB), OUT/rows/pNNN/rRR.jpg (strips),
OUT/answers/.  Pages are numbered by their position in RUN/pages.json, as in the reading passes.

`apply` reads OUT/answers/pNNN.json and writes three presentations of the same words next to RUN/SUB:
    PREFIX_layers   insertions put at their targets, nothing removed
    PREFIX_nostruck struck words removed, rows left where they stand
    PREFIX_survive  struck words removed and insertions put at their targets
(default PREFIX = SUB + "_layout").  Each row keeps its `layout` entry.  Entries the reader called unsure are
kept in the record and not applied.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
COL = [(200, 30, 30), (20, 140, 20), (30, 30, 210), (200, 120, 0), (150, 0, 150), (0, 140, 150)]
PAD_X, PAD_Y = 30, 12


def row_text(l):
    c = l.get("corrected")
    if c is not None:
        return "" if c.get("emptied") is not None else (c["text"] if c.get("text") is not None else l.get("lm_text", ""))
    return l.get("lm_text", l.get("greedy", ""))


def chosen(run, a):
    names = [p["name"] for p in json.load(open(f"{run}/pages.json"))]
    num = {n: k for k, n in enumerate(names, 1)}
    if a.only:
        names = [n for n in names if n in set(a.only.split(","))]
    if a.pages:
        lo, hi = (int(x) for x in a.pages.split("-"))
        names = [n for n in names if lo <= num[n] <= hi]
    return [(num[n], n) for n in names]


def make(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=44)
    for d in ("pages", "rows", "answers"):
        os.makedirs(f"{a.out}/{d}", exist_ok=True)
    meta = {}
    for k, name in chosen(a.run, a):
        f = f"{a.run}/{a.sub}/{name}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f, encoding="utf-8"))
        boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{a.run}/lines/{name}.json"))["lines"]}
        page = Image.open(f"{a.run}/pages/{name}.png").convert("RGB")
        over = page.copy(); dr = ImageDraw.Draw(over)
        os.makedirs(f"{a.out}/rows/p{k:03d}", exist_ok=True)
        txt = [f"PAGE {k:03d}", ""]
        for l in R["lines"]:
            x0, y0, x1, y1 = boxes[l["line"]]; c = COL[l["line"] % len(COL)]
            dr.rectangle((x0, y0, x1, y1), outline=c, width=3)
            lab = str(l["line"]); tw = dr.textlength(lab, font=font)
            lx = x0 - tw - 10 if x0 - tw - 10 >= 0 else x0 + 6
            dr.rectangle((lx - 4, y0 + 2, lx + tw + 4, y0 + 50), fill=(255, 255, 255))
            dr.text((lx, y0 + 2), lab, fill=c, font=font)
            page.crop((max(0, x0 - PAD_X), max(0, y0 - PAD_Y), min(page.width, x1 + PAD_X), min(page.height, y1 + PAD_Y))).save(
                f"{a.out}/rows/p{k:03d}/r{l['line']:02d}.jpg", quality=92)
            toks = row_text(l).split()
            txt.append(f"row {l['line']:02d} | " + (" ".join(f"{i}:{t}" for i, t in enumerate(toks, 1)) if toks else "(nothing read)"))
        W, H = over.size
        s = 1500 / H
        over.resize((int(W * s), 1500)).save(f"{a.out}/pages/p{k:03d}.jpg", quality=85)
        page.resize((int(W * s), 1500)).save(f"{a.out}/pages/p{k:03d}_plain.jpg", quality=85)
        s2 = min(1.0, 1560 / W)
        for tag, (u, v) in (("top", (0, int(0.56 * H))), ("bottom", (int(0.44 * H), H))):
            h = over.crop((0, u, W, v)); h.resize((int(W * s2), int((v - u) * s2))).save(f"{a.out}/pages/p{k:03d}_{tag}.jpg", quality=85)
        open(f"{a.out}/pages/p{k:03d}.txt", "w", encoding="utf-8").write("\n".join(txt) + "\n")
        meta[f"{k:03d}"] = name
    import shutil
    shutil.copyfile(f"{HERE}/config/layout.md", f"{a.out}/INSTRUCTIONS.md")
    old = json.load(open(f"{a.out}/pages.json")) if os.path.exists(f"{a.out}/pages.json") else {}
    old.update(meta); json.dump(old, open(f"{a.out}/pages.json", "w"), indent=1)
    print(f"layout step: {len(meta)} pages -> {a.out} (answers go to {a.out}/answers/pNNN.json)")


def used(e):
    return e.get("sure") in ("sure", "probable")


def present(lines, ans, struck, moves):
    """New row texts {line: text} for one presentation.  ans: the answer file's rows, already filtered to the applied ones."""
    toks = {l["line"]: row_text(l).split() for l in lines}
    gone = {k: set() for k in toks}                                 # positions (1-based) removed from a row
    if struck:
        for e in ans:
            r = e.get("row")
            if r not in toks or "struck" not in e:
                continue
            gone[r] = set(range(1, len(toks[r]) + 1)) if e["struck"] == "all" else {int(i) for i in e["struck"] if 1 <= int(i) <= len(toks[r])}
    kept = {r: [(i, t) for i, t in enumerate(ts, 1) if i not in gone[r]] for r, ts in toks.items()}
    out = {r: [t for _, t in kt] for r, kt in kept.items()}
    if moves:
        ins = [e for e in ans if e.get("role") == "insertion" and isinstance(e.get("target"), dict) and e["target"].get("row") in toks and e.get("row") in toks]
        sources = set()
        for e in ins:
            sources |= {e["row"], *[c for c in e.get("continues") or [] if c in toks]}
        plan = {}
        for e in ins:
            tr = e["target"]["row"]
            if tr in sources:                                       # an insertion into an insertion: left where it stands
                continue
            rows = [e["row"]] + [c for c in e.get("continues") or [] if c in toks]
            plan.setdefault(tr, []).append((int(e["target"].get("after_word") or 0), rows))
        moved = set()
        for tr, items in plan.items():
            new = []; items = sorted(items, key=lambda x: x[0])
            def flush(upto):
                while items and items[0][0] <= upto:
                    _, rows = items.pop(0)
                    for r in rows:
                        if r not in moved:
                            new.extend(out[r]); moved.add(r)
            flush(0)
            for i, t in kept[tr]:
                new.append(t); flush(i)
            flush(10 ** 6)
            out[tr] = new
        for r in moved:
            if r not in plan:
                out[r] = []
        for r in moved & set(plan):                                  # cannot happen (targets that are sources were skipped)
            pass
    return {r: " ".join(ts) for r, ts in out.items()}


def apply(a):
    pre = a.to or a.sub + "_layout"
    done = n = 0; cnt = dict(struck_all=0, struck_part=0, insertion=0, apart=0, heading=0, unsure=0, order=0)
    for k, name in chosen(a.run, a):
        f, g = f"{a.run}/{a.sub}/{name}.json", f"{a.out}/answers/p{k:03d}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f, encoding="utf-8")); n += 1
        A = json.load(open(g, encoding="utf-8")) if os.path.exists(g) else None
        done += A is not None
        rows = [e for e in (A or {}).get("rows", []) if isinstance(e, dict) and isinstance(e.get("row"), int)]
        ans = [e for e in rows if used(e)]
        for e in rows:
            if not used(e):
                cnt["unsure"] += 1; continue
            if e.get("struck") == "all": cnt["struck_all"] += 1
            elif e.get("struck"): cnt["struck_part"] += 1
            if e.get("role") in cnt: cnt[e["role"]] += 1
        cnt["order"] += bool((A or {}).get("order"))
        by = {e["row"]: e for e in rows}
        for tag, (st, mv) in (("layers", (False, True)), ("nostruck", (True, False)), ("survive", (True, True))):
            new = present(R["lines"], ans, st, mv)
            order = (A or {}).get("order") if mv else None
            out = json.loads(json.dumps(R))
            for l in out["lines"]:
                l["corrected"] = dict(l.get("corrected") or {}, text=new[l["line"]])
                l["corrected"].pop("emptied", None)
                if l["line"] in by:
                    l["layout"] = by[l["line"]]
            if order and sorted(order) == sorted(l["line"] for l in out["lines"]):
                pos = {r: i for i, r in enumerate(order)}
                out["lines"].sort(key=lambda l: pos[l["line"]]); out["layout_order"] = order
            out["layout"] = dict(answers=g if A is not None else None, presentation=tag)
            os.makedirs(f"{a.run}/{pre}_{tag}", exist_ok=True)
            json.dump(out, open(f"{a.run}/{pre}_{tag}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"layout answers for {done} of {n} pages; applied: {cnt} -> {a.run}/{pre}_layers|nostruck|survive")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "apply"]); ap.add_argument("run"); ap.add_argument("out")
    ap.add_argument("--sub", default="readings_corrected"); ap.add_argument("--only"); ap.add_argument("--pages"); ap.add_argument("--to")
    a = ap.parse_args()
    (make if a.cmd == "make" else apply)(a)


if __name__ == "__main__":
    main()
