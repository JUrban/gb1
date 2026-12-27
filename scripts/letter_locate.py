#!/usr/bin/env python3
"""Placing the letters of a typed formula on the page, so that the blind letter check (scripts/letter_check.py)
needs no centres placed by hand.

    python scripts/letter_locate.py build PAGES.json DEST --locators A,B
    python scripts/letter_locate.py score DEST [--truth TRUTH.json]
    python scripts/letter_locate.py uses DEST[,DEST2] USES.tsv --classes x,y --asked ASKED.tsv
    python scripts/letter_locate.py spec DEST[,DEST2] OUT.json --classes x,y --uses USES.tsv

PAGES.json: [{"page": "p122", "image": "data/pages/p122.png", "lines": "data/lines/p122.json",
              "text": "…/page122/text.md", "rows": [11, 13, 14, 15]}, …]
A locator gets, for each row, the typed formula with every variable letter replaced by a numbered blank (the
skeleton), and tiles of the page strip on which each connected piece of ink of letter size carries a numbered box
(a mark) and the edges carry rulers in page coordinates.  It says for each blank which mark is the letter there, or
gives coordinates.  It is not told and does not say what the letter is.  Two locators work alone; a place counts as
placed where they agree.

TRUTH.json (for the trial on pages with centres placed by hand): [{"page": "p122", "row": 11, "blank": 1, "x": 838,
"y": 1910}, …] in page coordinates.

Why: stage 8e of the scholar loop asks judges who see no formula what single letters are.  Its two runs used centres
that the other worker had placed by hand on one page.  The argument may say where to look; it must have no say in
what is seen: the locator sees the structure of the formula and no letter of it.
"""
import argparse, collections, json, os, re, shutil

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLANK = "□"
TOL = (25, 35)          # a coordinate answer counts as the place when it is within this of the centre, in x and in y
PAD = 6                 # a centre counts as inside a mark when it is inside its box widened by this
TILE, STEP, ZOOM = 700, 600, 2


def row_text(text_md, row):
    """The typed text of one row of a reader's text.md (`r14 | M | 1:… 2:…`), tokens joined, numbers and strike marks
    taken off; None if the row is not there."""
    for l in open(text_md, encoding="utf-8"):
        m = re.match(rf"r0*{row} \| \S+ \| (.*)$", l.rstrip("\n"))
        if m:
            return re.sub(r"(^| )\d+:", r"\1", m.group(1)).replace("~~", "").strip()
    return None


def skeleton(tex):
    """(the text with every variable letter replaced by a numbered blank, [the letters in order]).  A variable letter is
    a lower-case letter in a formula (between $ signs) that stands alone: no lower-case letter beside it, not part of a
    command, not in a subscript or superscript.  Any other single sign can be named a place by writing it ⟦so⟧ in the
    text (a digit, a sign outside a formula): the host does that in a row's text of PAGES.json (`texts`)."""
    named = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r"⟦(.)⟧", tex)]
    mask = list(tex); inmath = False; i = 0
    while i < len(tex):                               # outside $…$ nothing is a place
        if tex[i] == "$":
            inmath = not inmath
        elif not inmath:
            mask[i] = " "
        i += 1
    if "$" not in tex:
        mask = list(tex)
    for a, b, _ in named:
        mask[a:b] = "#" * (b - a)
    s = "".join(mask)
    for m in re.finditer(r"\\[a-zA-Z]+", s):          # commands
        mask[m.start():m.end()] = "\\" * (m.end() - m.start())
    s = "".join(mask)
    for m in re.finditer(r"[_^](\{[^{}]*\}|[^{])", s):    # subscripts and superscripts
        mask[m.start():m.end()] = "_" * (m.end() - m.start())
    s = "".join(mask)
    places = sorted([(m.start(), m.start() + 1, tex[m.start()]) for m in re.finditer(r"(?<![a-z\\_])[a-z](?![a-z])", s)] + named)
    out = []; last = 0
    for k, (p, q, _) in enumerate(places, 1):
        out.append(tex[last:p]); out.append(f"{BLANK}{k}"); last = q
    out.append(tex[last:])
    return "".join(out), [ch for _, _, ch in places]


MORE_PLACES = """
## In this folder

In the rows of this folder a blank can also stand for a capital letter, for a digit, or for a single sign that
stands between letters (a connective).  Treat it exactly like a letter: say where it is written and never what
it is.  What the skeleton still shows of the formula (brackets, arrows, bars, words) is your guide to its build.
"""


def name_more(tex, capitals=False, signs=None):
    """The row's text with more places named for `skeleton`: every capital letter that stands alone in a formula
    (`capitals`) and every sign of `signs` ({TeX string: the one character that names it}, for example
    {"\\&": "&", "\\lor": "∨", "0": "0"}).  German letters, upright words, indices and places that the host has
    named already are left as they are; outside $…$ nothing is named."""
    mask = list(tex); inmath = False
    for i, ch in enumerate(tex):
        if ch == "$":
            inmath = not inmath
        elif not inmath:
            mask[i] = " "
    if "$" not in tex:
        mask = list(tex)
    for pat in (r"⟦.⟧", r"\\mathfrak\s*\{[^{}]*\}", r"\{\\rm[^{}]*\}", r"\\(?:text|mathrm|operatorname)\s*\{[^{}]*\}", r"[_^](\{[^{}]*\}|[^{\\])"):
        for m in re.finditer(pat, "".join(mask)):
            mask[m.start():m.end()] = " " * (m.end() - m.start())
    s = "".join(mask); found = []
    for k, ch in (signs or {}).items():
        for m in re.finditer(re.escape(k) + (r"(?![a-zA-Z])" if k[-1].isalpha() else ""), s):
            if not any(a < m.end() and m.start() < b for a, b, _ in found):
                found.append((m.start(), m.end(), ch))
    for a, b, _ in found:
        mask[a:b] = " " * (b - a)
    for m in re.finditer(r"\\[a-zA-Z]+|\\.", "".join(mask)):     # commands hold no place
        mask[m.start():m.end()] = " " * (m.end() - m.start())
    if capitals:
        found += [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"(?<![A-Za-z])[A-Z](?![A-Za-z])", "".join(mask))]
    out = []; last = 0
    for a, b, ch in sorted(found):
        out.append(tex[last:a]); out.append(f"⟦{ch}⟧"); last = b
    out.append(tex[last:])
    return "".join(out)


def components(gray, box, line=60):
    """Connected pieces of ink of letter size in box (x0, y0, x1, y1) of a grey page image, ruled and other long
    straight lines taken out first: [(x, y, w, h)] in page coordinates, from left to right."""
    import cv2, numpy as np
    x0, y0, x1, y1 = box; crop = gray[y0:y1, x0:x1]
    bw = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    hl = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (line, 1)))
    vl = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, line)))
    bw = cv2.subtract(bw, cv2.dilate(cv2.bitwise_or(hl, vl), np.ones((3, 3), np.uint8)))
    n, _, st, _ = cv2.connectedComponentsWithStats(bw, connectivity=8)
    out = [(int(st[i][0]) + x0, int(st[i][1]) + y0, int(st[i][2]), int(st[i][3])) for i in range(1, n)
           if st[i][4] >= 30 and 12 <= st[i][3] <= 120 and 6 <= st[i][2] <= 130]
    return sorted(out)


def band(lines_json, row, size, above=50, below=50):
    """The strip of the page that holds a row: the whole width, the row's stored box widened above and below."""
    b = next(l["bbox"] for l in json.load(open(lines_json))["lines"] if int(l["line"]) == row and l.get("bbox"))
    return (0, max(0, b[1] - above), size[0], min(size[1], b[3] + below)), (b[1], b[3])


def tiles(width):
    xs = list(range(0, max(1, width - TILE + STEP), STEP))
    return [(min(x, max(0, width - TILE)), min(x, max(0, width - TILE)) + min(TILE, width)) for x in xs]


def draw_tile(img, box, marks, with_marks):
    """One tile at ZOOM, rulers in page coordinates on the top and left edge; marks as thin numbered boxes."""
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = box; M = 46
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    crop = img.crop(box).convert("RGB").resize(((x1 - x0) * ZOOM, (y1 - y0) * ZOOM), Image.LANCZOS)
    out = Image.new("RGB", (crop.width + M, crop.height + M), "white"); out.paste(crop, (M, M)); d = ImageDraw.Draw(out)
    for x in range(-(-x0 // 10) * 10, x1, 10):
        px = M + (x - x0) * ZOOM; big = x % 50 == 0
        d.line((px, M - (12 if big else 5), px, M), fill="black")
        if big:
            d.text((px - 14, 2), str(x), fill="black", font=small)
            if not with_marks:
                d.line((px, M, px, out.height), fill=(205, 225, 245))
    for y in range(-(-y0 // 10) * 10, y1, 10):
        py = M + (y - y0) * ZOOM; big = y % 50 == 0
        d.line((M - (12 if big else 5), py, M, py), fill="black")
        if big:
            d.text((2, py - 7), str(y), fill="black", font=small)
            if not with_marks:
                d.line((M, py, out.width, py), fill=(205, 225, 245))
    if with_marks:
        for k, (x, y, w, h) in marks:
            if x + w < x0 or x > x1:
                continue
            col = ((200, 0, 0), (0, 70, 200), (0, 130, 40))[k % 3]
            a, b = M + (x - x0) * ZOOM - 2, M + (y - y0) * ZOOM - 2; c, e = a + w * ZOOM + 4, b + h * ZOOM + 4
            d.rectangle((a, b, c, e), outline=col, width=1)
            ty = b - 17 if k % 2 else e + 1
            d.text((a, ty), str(k), fill=col, font=font)
    return out


def cmd_build(a):
    from PIL import Image
    import cv2
    pages = json.load(open(a.pages)); os.makedirs(a.dest, exist_ok=False); host = []; names = a.locators.split(",")
    brief = open(f"{HERE}/config/letter_locate.md", encoding="utf-8").read()
    if any(pg.get("texts") or pg.get("capitals") or pg.get("signs") for pg in pages):
        brief += MORE_PLACES
    for n in names:
        os.makedirs(f"{a.dest}/{n}")
        open(f"{a.dest}/{n}/TASK.md", "w", encoding="utf-8").write(brief)
    md = ["# The rows", ""]
    for pg in pages:
        img = Image.open(os.path.join(HERE, pg["image"])); gray = cv2.imread(os.path.join(HERE, pg["image"]), cv2.IMREAD_GRAYSCALE)
        for row in pg["rows"]:
            tex = (pg.get("texts") or {}).get(str(row)) or row_text(os.path.join(HERE, pg["text"]), row)      # texts: a row's text given by the host, with ⟦named⟧ places
            if tex is None:
                raise SystemExit(f"{pg['page']} r{row}: no typed row")
            tex = name_more(tex, pg.get("capitals", False), pg.get("signs"))                                # capitals, signs: further places of this page
            sk, letters = skeleton(tex)
            if not letters:
                continue
            box, (ry0, ry1) = band(os.path.join(HERE, pg["lines"]), row, img.size)
            marks = list(enumerate(components(gray, box), 1)); tag = f"{pg['page']}_r{row:02d}"; ts = tiles(img.size[0])
            for t, (tx0, tx1) in enumerate(ts, 1):
                for n in names:
                    draw_tile(img, (tx0, box[1], tx1, box[3]), marks, True).save(f"{a.dest}/{n}/{tag}_t{t}.png")
                    draw_tile(img, (tx0, box[1], tx1, box[3]), marks, False).save(f"{a.dest}/{n}/{tag}_t{t}_plain.png")
            host.append(dict(page=pg["page"], row=row, tag=tag, box=box, blanks=len(letters), letters=letters, marks={str(k): m for k, m in marks}))
            md += [f"## {tag}", "", f"Skeleton, {len(letters)} blanks:", "", f"    {sk}", "",
                   f"Tiles: " + ", ".join(f"`{tag}_t{t}.png` (x {x0} to {x1})" for t, (x0, x1) in enumerate(ts, 1)) + "; each also as `…_plain.png` without marks.",
                   f"The row's own ink lies between about y = {ry0} and y = {ry1}; the tiles show more above and below, which belongs to the neighbouring rows.  {len(marks)} marks.", ""]
    for n in names:
        open(f"{a.dest}/{n}/rows.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    json.dump(host, open(f"{a.dest}/host-only.json", "w"), indent=1)
    print(f"rows: {len(host)}; blanks: {sum(h['blanks'] for h in host)}; marks: {sum(len(h['marks']) for h in host)}; locators: {len(names)}; tiles a row: {len(tiles(img.size[0]))}")


def read_places(path, host):
    """{(tag, blank): ("mark", k) | ("xy", x, y) | ("out", x, y) | ("none",)}; a blank named twice, or with an unknown
    mark, is none; coordinates that lie outside the row's strip are a slip of the pen (a digit dropped, H78) and name
    no place: out."""
    blanks = {(h["tag"], b) for h in host for b in range(1, h["blanks"] + 1)}; marks = {h["tag"]: h["marks"] for h in host}
    box = {h["tag"]: h["box"] for h in host}
    out = {}; seen = collections.Counter()
    if os.path.exists(path):
        for l in open(path, encoding="utf-8", errors="replace"):
            c = [x.strip() for x in l.rstrip("\n").split("\t")]
            if len(c) < 3 or not c[1].lstrip(BLANK).isdigit():
                continue
            k = (c[0].strip("`"), int(c[1].lstrip(BLANK)))
            if k not in blanks:
                continue
            seen[k] += 1
            if c[2].isdigit() and c[2] in marks[k[0]]:
                out[k] = ("mark", int(c[2]))
            elif len(c) >= 5 and re.fullmatch(r"\d+(\.\d+)?", c[3]) and re.fullmatch(r"\d+(\.\d+)?", c[4]):
                x, y = float(c[3]), float(c[4]); x0, y0, x1, y1 = box[k[0]]
                out[k] = ("xy", x, y) if x0 <= x <= x1 and y0 <= y <= y1 else ("out", x, y)
            else:
                out[k] = ("none",)
    return {k: (out.get(k, ("none",)) if seen[k] <= 1 else ("none",)) for k in sorted(blanks)}


def point(ans, marks):
    """The place an answer names, as (x, y, box or None): a mark's box with the middle of its upper part, or the point given."""
    if ans[0] == "mark":
        x, y, w, h = marks[str(ans[1])]
        return (x + w / 2, y + min(h, 30) / 2, (x, y, w, h))
    if ans[0] == "xy":
        return (ans[1], ans[2], None)
    return None


def holds(p, x, y):
    """Does the answer p name the place whose centre is (x, y)?"""
    if p is None:
        return False
    if p[2]:
        bx, by, w, h = p[2]
        return bx - PAD <= x <= bx + w + PAD and by - PAD <= y <= by + h + PAD
    return abs(p[0] - x) <= TOL[0] and abs(p[1] - y) <= TOL[1]


def same(p, q):
    """Do two answers name the same place?"""
    if p is None or q is None:
        return False
    if p[2] and q[2]:
        return p[2] == q[2]
    return holds(p, q[0], q[1]) if p[2] else (holds(q, p[0], p[1]) if q[2] else abs(p[0] - q[0]) <= TOL[0] and abs(p[1] - q[1]) <= TOL[1])


def cmd_score(a):
    host = json.load(open(f"{a.dest}/host-only.json")); marks = {h["tag"]: h["marks"] for h in host}
    names = sorted(n for n in os.listdir(a.dest) if os.path.isdir(f"{a.dest}/{n}"))
    ans = {n: read_places(f"{a.dest}/{n}/places.tsv", host) for n in names}
    pts = {n: {k: point(v, marks[k[0]]) for k, v in ans[n].items()} for n in names}
    truth = {}
    if a.truth:
        for t in json.load(open(a.truth)):
            truth[(f"{t['page']}_r{t['row']:02d}", t["blank"])] = (t["x"], t["y"])
    T = collections.OrderedDict(); keys = sorted(ans[names[0]])
    T["blanks"] = len(keys); T["blanks with a centre placed by hand"] = sum(k in truth for k in keys)
    for n in names:
        kinds = collections.Counter(v[0] for v in ans[n].values())
        T[f"{n}: answers by mark / by coordinates / none"] = f"{kinds['mark']} / {kinds['xy']} / {kinds['none']}"
        if kinds["out"]:
            T[f"{n}: coordinates outside the strip of the row"] = kinds["out"]
        T[f"{n}: one mark given to two blanks of a row"] = sum(c > 1 for c in collections.Counter((k[0], v[1]) for k, v in ans[n].items() if v[0] == "mark").values())
        if truth:
            T[f"{n}: places with a hand-placed centre that it names"] = f"{sum(holds(pts[n][k], *truth[k]) for k in keys if k in truth)} of {sum(k in truth for k in keys)}"
    if len(names) >= 2:
        n1, n2 = names[:2]; agree = [k for k in keys if same(pts[n1][k], pts[n2][k])]
        T["the two agree on a place"] = f"{len(agree)} of {len(keys)}"
        T["blanks that neither could place"] = sum(pts[n1][k] is None and pts[n2][k] is None for k in keys)
        if truth:
            at = [k for k in agree if k in truth]
            T["agreed places with a hand-placed centre"] = len(at)
            T["  of these, the agreed place is the hand-placed one"] = sum(holds(pts[n1][k], *truth[k]) and holds(pts[n2][k], *truth[k]) for k in at)
            T["  of these, it is another place"] = sum(not (holds(pts[n1][k], *truth[k]) and holds(pts[n2][k], *truth[k])) for k in at)
            T["hand-placed centres on which the two do not agree"] = sum(k in truth and k not in agree for k in keys)
        json.dump(dict(agreed=[[k[0], k[1]] for k in agree]), open(f"{a.dest}/agreed.json", "w"))
    for k, v in T.items():
        print(f"{k}: {v}")
    json.dump(T, open(f"{a.dest}/score.json", "w"), indent=1)


def cmd_uses(a):
    """uses DEST[,DEST2] OUT.tsv --classes x,y --asked FILE: the list of uses for `spec`, made by rule.  The places of
    FILE (page_rNN<TAB>blank) are asked.  The other places on which the locators agree and whose typed letter is one
    of the classes are taken letter by letter.  A page that has two or more of the letters is *paired*: there the
    page cannot tell which letter a cut shows.  Hidden controls, up to --hidden a letter: first from the asked pages
    that are paired (the second, fifth, … place of the letter, so that the first stays an example), then from the
    other paired pages (the first, fourth, …), and only if that does not fill the number from pages with one of the
    letters (the second, fifth, …; counted as weak in the printed line); never more than half the places of a letter.  Examples, up to --shown a letter: the
    places left, the asked pages first, then the paired ones, then the others, the pages gone through in turn one
    place at a time.  So a judge sees every letter in the ink of the page asked wherever the typing has it there,
    and a control is right only by its strokes (H79, H80).  A row in which a locator could not place a blank gives
    no example and no control: where the ink is not built as the row is typed, the typed letters of its other
    blanks are not safe labels (H82; --all-rows gives the lists as they were made up to H82)."""
    asked = []
    for l in open(a.asked, encoding="utf-8"):
        c = l.split()
        if len(c) >= 2 and c[1].isdigit():
            asked.append((c[0], int(c[1])))
    classes = a.classes.split(","); pool = collections.defaultdict(lambda: collections.defaultdict(list)); first = {k[0].split("_")[0] for k in asked}
    unsafe = []                                       # rows with a blank that a locator could not place
    for dest in a.dest.split(","):
        host = json.load(open(f"{dest}/host-only.json")); marks = {h["tag"]: h["marks"] for h in host}
        names = sorted(n for n in os.listdir(dest) if os.path.isdir(f"{dest}/{n}"))[:2]
        ans = {n: read_places(f"{dest}/{n}/places.tsv", host) for n in names}
        for h in sorted(host, key=lambda h: h["tag"]):
            if not getattr(a, "all_rows", False) and any(ans[n][(h["tag"], b)][0] == "none" for n in names for b in range(1, h["blanks"] + 1)):
                unsafe.append(h["tag"]); continue
            for b in range(1, h["blanks"] + 1):
                k = (h["tag"], b); p, q = (point(ans[n][k], marks[h["tag"]]) for n in names)
                if k not in asked and h["letters"][b - 1] in classes and same(p, q):
                    pool[h["letters"][b - 1]][h["page"]].append(k)
    paired = {pg for pg in {pg for lab in classes for pg in pool[lab]} if sum(pg in pool[lab] for lab in classes) >= 2}
    out = [(k, "asked") for k in asked]; said = []
    for lab in classes:
        pages = sorted(pool[lab], key=lambda pg: (pg not in first, pg not in paired, pg)); hid = []

        def take(pgs, start):
            for i in range(start, max([len(pool[lab][pg]) for pg in pgs] or [0]), 3):
                for pg in pgs:
                    if i < len(pool[lab][pg]) and len(hid) < a.hidden:
                        hid.append(pool[lab][pg][i])
        take([pg for pg in pages if pg in first and pg in paired], 1); take([pg for pg in pages if pg not in first and pg in paired], 0)
        strong = len(hid); take([pg for pg in pages if pg not in paired], 1)
        hid = hid[:sum(len(v) for v in pool[lab].values()) // 2]; strong = min(strong, len(hid))        # a letter with few places keeps at least as many examples as controls
        rest = {pg: [k for k in pool[lab][pg] if k not in hid] for pg in pages}; shown = []
        for i in range(max([len(v) for v in rest.values()] or [0])):
            shown += [rest[pg][i] for pg in pages if i < len(rest[pg]) and len(shown) + sum(i < len(rest[q]) for q in pages[:pages.index(pg)]) < a.shown]
        shown = shown[:a.shown]; out += [(k, "hidden") for k in hid] + [(k, "shown") for k in shown]
        said.append(f"{lab}: {len(shown)} shown, {len(hid)} hidden" + (f" ({len(hid) - strong} of them from pages with one of the letters only)" if len(hid) > strong else "")
                    + f", of {sum(len(v) for v in pool[lab].values())} agreed places on {len(pages)} pages" + ("" if not first - set(pool[lab]) else f" (none on {', '.join(sorted(first - set(pool[lab])))})"))
    open(a.out, "w", encoding="utf-8").write("".join(f"{k[0]}\t{k[1]}\t{u}\n" for k, u in sorted(out)))
    print("asked: " + str(len(asked)) + "; " + "; ".join(said)
          + ("" if not unsafe else f"; rows that give no example and no control (a locator could not place one of their blanks): {', '.join(unsafe)}"
             + ("" if not {k[0] for k in asked} & set(unsafe) else f"; asked places in such rows: {sum(k[0] in unsafe for k in asked)}")))


def cmd_tint(a):
    """tint SPEC.json: the paper colour of every cut of a spec, by page and by label, so that one sees whether a page
    could give a letter away.  Printed: places, the mean colour of the brighter half of the cut, red minus blue."""
    import numpy as np
    from PIL import Image
    sp = json.load(open(a.spec)); W, H, up = sp.get("window", [90, 120, 45]); ims = {}; T = collections.defaultdict(list)
    for p in sp["places"]:
        f = os.path.join(HERE, p.get("image", sp.get("image")))
        if f not in ims:
            ims[f] = np.asarray(Image.open(f).convert("RGB")).astype(float)
        c = ims[f][p["v"] - up:p["v"] - up + H, p["u"] - W // 2:p["u"] + W // 2].reshape(-1, 3); m = c[c.sum(1) >= np.percentile(c.sum(1), 50)].mean(0)
        T[(os.path.basename(f)[:-4], "asked" if p["use"] == "asked" else p["label"])].append(m)
    for (pg, lab), v in sorted(T.items()):
        m = np.mean(v, 0); print(f"{pg}\t{lab}\t{len(v)}\t{round(m[0])},{round(m[1])},{round(m[2])}\t{round(m[0] - m[2])}")


def cmd_spec(a):
    """A spec for letter_check.py from the places two locators agree on, over one or several locator folders
    (DEST,DEST2).  Labels are the typed letters.  --uses FILE: page_rNN<TAB>blank<TAB>shown, hidden or asked; places
    not listed are left out.  Every place carries the image of its own page, so examples can come from other pages."""
    uses = {}
    for l in open(a.uses, encoding="utf-8"):
        c = l.split()
        if len(c) >= 3 and c[1].isdigit() and c[2] in ("shown", "hidden", "asked"):
            uses[(c[0], int(c[1]))] = c[2]
    classes = a.classes.split(","); places = []; T = collections.Counter(); seen = set()
    for dest in a.dest.split(","):
        host = json.load(open(f"{dest}/host-only.json")); marks = {h["tag"]: h["marks"] for h in host}
        names = sorted(n for n in os.listdir(dest) if os.path.isdir(f"{dest}/{n}"))[:2]
        ans = {n: read_places(f"{dest}/{n}/places.tsv", host) for n in names}
        for h in host:
            for b in range(1, h["blanks"] + 1):
                k = (h["tag"], b)
                if k not in uses:
                    continue
                seen.add(k); p, q = (point(ans[n][k], marks[h["tag"]]) for n in names)
                if not same(p, q):
                    T[f"places left out: the locators do not agree ({uses[k]})"] += 1; continue
                lab = h["letters"][b - 1]; x, y = (p[0], p[1]) if p[2] else ((q[0], q[1]) if q[2] else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
                use = uses[k]
                if use == "asked":
                    lab = None
                elif lab not in classes:
                    T["places left out: typed letter outside the classes"] += 1; continue
                places.append(dict(row=h["row"], role=f"{h['page']}b{b:02d}", u=round(x), v=round(y), label=lab, use=use, image=f"data/pages/{h['page']}.png")); T[use] += 1
    T["places of the list that no folder has"] = len(set(uses) - seen)
    json.dump(dict(origin=[0, 0], classes=classes, window=[int(x) for x in a.window.split(",")], normalise=not a.colour,
                   note="centres: scripts/letter_locate.py, the places on which two locators who saw no letter of the formula agree; labels of the shown and hidden places: the typed letters",
                   places=places), open(a.out, "w"), indent=1)
    for k in sorted(T):
        print(f"{k}: {T[k]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build"); p.add_argument("pages"); p.add_argument("dest"); p.add_argument("--locators", default="opus,sonnet"); p.set_defaults(f=cmd_build)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--truth"); p.set_defaults(f=cmd_score)
    p = sub.add_parser("uses"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--classes", required=True); p.add_argument("--asked", required=True); p.add_argument("--all-rows", action="store_true")
    p.add_argument("--shown", type=int, default=5); p.add_argument("--hidden", type=int, default=3); p.set_defaults(f=cmd_uses)
    p = sub.add_parser("spec"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--classes", required=True)
    p.add_argument("--uses", required=True); p.add_argument("--window", default="64,120,45"); p.add_argument("--colour", action="store_true", help="cuts as photographed (H77, H78); the default is grey at fixed levels")
    p.set_defaults(f=cmd_spec)
    p = sub.add_parser("tint"); p.add_argument("spec"); p.set_defaults(f=cmd_tint)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
