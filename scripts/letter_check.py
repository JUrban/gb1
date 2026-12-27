#!/usr/bin/env python3
"""A blind check of single signs in a formula: the judge sees the letters cut out, with labelled examples from the
same page, and nothing of the formula or of the argument that hangs on them.

    python scripts/letter_check.py build SPEC.json DEST --judges A,B --seed 7
    python scripts/letter_check.py score DEST

SPEC.json: {"page": "p122", "image": "data/pages/p122.png", "origin": [220, 1800], "classes": ["x", "y"],   (a place may carry an "image" of its own)
            "window": [90, 120, 45], "places": [{"row": 11, "role": "Y1a", "u": 618, "v": 110, "label": "x", "use": "shown"}, …]}
`use` is `shown` (a labelled example), `hidden` (a control: its label is known and not shown) or `asked` (a place in
question, no label).  DEST/JUDGE gets TASK.md (config/letter_judge.md), exemplars.png, items.png and items/NN.png;
the order of the items differs from judge to judge.  DEST/host-only.json says which item is which place.
A judge hands in answers.tsv: item<TAB>one of the classes or `cannot tell`<TAB>certainty<TAB>strokes seen.

Why: a result can turn on one letter that no calculation on small cases can see (the adviser's note 81).  The
argument may say where to look; it must have no say in what is seen.
"""
import argparse, collections, json, os, random, shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def split_places(places):
    """(shown, hidden, asked) by the `use` of each place; a shown or hidden place must have a label, an asked one none."""
    out = {"shown": [], "hidden": [], "asked": []}
    for p in places:
        if p["use"] not in out:
            raise ValueError(f"use of r{p['row']} {p['role']}: {p['use']}")
        if (p["use"] == "asked") != (p.get("label") is None):
            raise ValueError(f"r{p['row']} {p['role']}: a label goes with shown or hidden, none with asked")
        out[p["use"]].append(p)
    return out["shown"], out["hidden"], out["asked"]


def item_order(hidden, asked, seed, judge):
    """The unlabelled places in the order one judge sees them: [(number from 1, place)]."""
    ps = sorted(hidden + asked, key=lambda p: (p["row"], p["role"])); random.Random(f"{seed}:{judge}").shuffle(ps)
    return list(enumerate(ps, 1))


ALIASES = {"v": "∨", "\\lor": "∨", "\\vee": "∨", "or": "∨", "\\&": "&", "and": "&"}       # other ways of writing a sign that is a class


def answer_word(text, classes):
    """The class a judge wrote, or `cannot tell`, or None.  A class is matched as written first (capitals are classes
    of their own), then without regard to case, then by another way of writing a sign."""
    w = text.strip("`* .")
    if w in classes:
        return w
    w = w.lower()
    if w in classes or w == "cannot tell":
        return w
    if w.upper() in classes:
        return w.upper()
    return ALIASES[w] if ALIASES.get(w) in classes else None


def read_answers(path, classes, n):
    """{item number: word or None}: an item named twice or with another word holds no answer."""
    seen = collections.Counter(); out = {}
    for l in open(path, encoding="utf-8", errors="replace"):
        c = [x.strip() for x in l.rstrip("\n").split("\t")]
        if len(c) >= 2 and c[0].lstrip("0").isdigit() and 1 <= int(c[0]) <= n:
            k = int(c[0]); seen[k] += 1; out[k] = answer_word(c[1], classes)
    return {k: (out.get(k) if seen[k] == 1 else None) for k in range(1, n + 1)}


def tally(key, answers):
    """key: {item: (place name, label or None)}; counts over the hidden controls and the words at the asked places."""
    T = collections.Counter(); asked = {}
    for k, (name, lab) in key.items():
        a = answers.get(k)
        if lab is None:
            asked[name] = a or "no answer"
        else:
            T["hidden controls"] += 1
            T["hidden controls: " + ("no answer" if a is None else "cannot tell" if a == "cannot tell" else "right" if a == lab else "wrong")] += 1
    return T, asked


def level(crop, paper=215, ink=40):
    """A cut in grey with its paper (the 80th percentile of brightness) and its darkest ink (the 2nd) put at fixed
    levels, so that neither the tint nor the exposure of a page shows in the picture."""
    import numpy as np
    from PIL import Image
    g = np.asarray(crop.convert("L")).astype(float); hi = np.percentile(g, 80); lo = min(np.percentile(g, 2), hi - 60)     # a cut with hardly any ink is not stretched into noise
    out = np.clip((g - lo) / (hi - lo), 0, 1.2) * (paper - ink) + ink
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8")).convert("RGB")


FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf")


def label_font(classes):
    """The font of the labels on a sheet.  Letters and digits are drawn in the default font, as on every earlier
    sheet.  A class that is another sign (a connective) needs a font that has it: a label must not show an empty box
    where the sign should stand, so without such a font the sheet is not built."""
    from PIL import ImageFont
    if all(c.isascii() for c in classes):
        return None
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, 13)
    raise SystemExit("no font found that can draw the labels of " + ", ".join(classes))


def cmd_build(a):
    from PIL import Image, ImageDraw
    spec = json.load(open(a.spec)); shown, hidden, asked = split_places(spec["places"]); W, H, up = spec.get("window", [90, 120, 45])
    ims = {}; ox, oy = spec["origin"]

    def cut(p, z):          # a place may name a page image of its own (examples from other pages of the same hand)
        f = p.get("image", spec.get("image"))
        if f not in ims:
            ims[f] = Image.open(os.path.join(HERE, f)).convert("RGB")
        c = ims[f].crop((ox + p["u"] - W // 2, oy + p["v"] - up, ox + p["u"] + W // 2, oy + p["v"] - up + H))
        if spec.get("normalise"):      # no colour, paper and ink at fixed levels: a picture must not tell which page it is from
            c = level(c)
        return c.resize((W * z, H * z), Image.LANCZOS)

    font = label_font(spec["classes"])

    def sheet(cells, cols, z=2):
        rows = (len(cells) + cols - 1) // cols; s = Image.new("RGB", (cols * (W * z + 10) + 10, rows * (H * z + 34) + 10), "white"); d = ImageDraw.Draw(s)
        for i, (text, p) in enumerate(cells):
            x, y = 10 + (i % cols) * (W * z + 10), 10 + (i // cols) * (H * z + 34); d.text((x + 2, y + 2), text, fill="black", font=font); s.paste(cut(p, z), (x, y + 22))
        return s
    os.makedirs(a.dest, exist_ok=False); host = dict(spec=os.path.relpath(os.path.abspath(a.spec), HERE), seed=a.seed, judges={})
    for j in a.judges.split(","):
        d = os.path.join(a.dest, j); os.makedirs(os.path.join(d, "items")); order = item_order(hidden, asked, a.seed, j)
        ex = sorted(shown, key=lambda p: (p["label"], p["row"], p["role"]))
        sheet([(f"this is {p['label']}", p) for p in ex], 5).save(os.path.join(d, "exemplars.png"))
        sheet([(f"item {k:02d}", p) for k, p in order], 5).save(os.path.join(d, "items.png"))
        for k, p in order:
            cut(p, 4).save(os.path.join(d, "items", f"{k:02d}.png"))
        if spec["classes"] == ["x", "y"] and not spec.get("brief"):
            shutil.copy(os.path.join(HERE, "config", "letter_judge.md"), os.path.join(d, "TASK.md"))
        else:               # any other set of letters: the general brief with the letters filled in
            cs = spec["classes"]; t = open(os.path.join(HERE, "config", spec.get("brief", "letter_judge_any.md")), encoding="utf-8").read()
            t = t.replace("{LETTERS}", ", ".join(f"**{c}**" for c in cs[:-1]) + f" or **{cs[-1]}**").replace("{WORDS}", ", ".join(cs)).replace("{LABELS}", ", ".join(f'"this is {c}"' for c in cs))
            kinds = [k for k, has in (("letters", any(c.isalpha() for c in cs)), ("digits", any(c.isdigit() for c in cs)), ("connectives", any(not c.isalnum() for c in cs))) if has]
            if kinds in (["digits"], ["connectives"]):   # one kind that is not letters
                t = t.replace("one of these letters:", f"one of these signs ({kinds[0]}; below, \"letter\" stands for such a sign):")
            elif kinds == ["letters", "digits"]:        # a class set with digits: say so once, where the brief names the set
                t = t.replace("one of these letters:", "one of these signs (letters and digits; below, \"letter\" stands for either):")
            elif len(kinds) > 1:                      # connectives among the classes
                t = t.replace("one of these letters:", f"one of these signs ({', '.join(kinds[:-1])} and {kinds[-1]}; below, \"letter\" stands for any such sign):")
            open(os.path.join(d, "TASK.md"), "w", encoding="utf-8").write(t)
        host["judges"][j] = {str(k): [f"r{p['row']} {p['role']}", p.get("label")] for k, p in order}
    json.dump(host, open(os.path.join(a.dest, "host-only.json"), "w"), indent=1)
    print(f"judges: {len(host['judges'])}; shown with a label: {len(shown)}; hidden controls: {len(hidden)}; asked: {len(asked)}; items a judge: {len(hidden) + len(asked)}")


def cmd_score(a):
    host = json.load(open(os.path.join(a.dest, "host-only.json"))); spec = json.load(open(os.path.join(HERE, host["spec"]))); classes = spec["classes"]
    out = {}; words = collections.defaultdict(dict)
    for j, key in host["judges"].items():
        f = os.path.join(a.dest, j, "answers.tsv")
        if not os.path.exists(f):
            print(f"{j}: no answers.tsv"); continue
        key = {int(k): tuple(v) for k, v in key.items()}; T, asked = tally(key, read_answers(f, classes, len(key)))
        out[j] = dict(counts=dict(T), asked=asked)
        print(f"{j}: " + "; ".join(f"{k}: {T[k]}" for k in sorted(T)))
        for name, w in asked.items():
            words[name][j] = w
    for name in sorted(words):
        print(f"{name}: " + ", ".join(f"{j} {w}" for j, w in sorted(words[name].items())))
    json.dump(out, open(os.path.join(a.dest, "score.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("dest"); p.add_argument("--judges", default="A,B"); p.add_argument("--seed", type=int, default=7); p.set_defaults(f=cmd_build)
    p = sub.add_parser("score"); p.add_argument("dest"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
