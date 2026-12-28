#!/usr/bin/env python
"""A third, blind typing of formulas of the 1927 notebook on which the first two readers differ.

    third.py packet LISTS DEST --verdicts SCORE.json [--which argued|all --controls 12 --seed 94 --reader sonnet --sittings 2 --zoom 1.5]
    third.py score DEST [--controls]            counts only; --controls prints the hidden controls row by row
    third.py outcome DEST OUT.json [--min-controls 6]
    third.py apply OUT.json LISTS [LISTS ...]   the outcome into collated token lists (rebuild_edition.sh, after arbiter.py)
    third.py publish DEST OUT [--applied]       the round's tables without pictures
    third.py kinds DEST | LISTS                 sums: what the two typings differ in (where the formula ends, the style of
                                                letters, signs), and with DEST what the third typing says in each kind

LISTS is a folder built by scripts/ms1927/rebuild_edition.sh; SCORE.json is the stored result of the reader of the
argument (arbiter.py score).  At a place where the collator and the second formula reader typed different formulas
the edition prints the collator's, as doubtful from four signs.  Here a reader who sees neither typing gets the row's
typed words with every formula taken out (`¤` for the one asked, `◌` for another) and the photograph: the row's
band reduced, and the stretch of the row between the typed words next to the formula enlarged, in as many tiles
as it takes.  It types the formula.  Rule of the 1929/30 pass (reports/gaps2930.md, "A third reading of the
doubtful formulas"): where the third typing is the printed formula sign for sign, the doubt mark comes off; where
it is the second reader's, nothing changes, because the second and the third reader are one model.

Hidden controls: formulas of four or more signs that the first two readers typed alike, on pages outside the
blocks with a held-back transcription, drawn to match the asked formulas in length, a third of them with a German
or script capital and a third with Latin capitals only: wherever the two typings of this notebook differ in the
style of letters alone, the German letter is the collator's (the other worker's note 111-arbiter), so a reader who
typed every capital as a German one would agree with the print there without having looked.  `score` therefore
counts the letters and their style apart, and no mark comes off at such a place unless the reader kept the two
styles apart on the controls.  `score` prints an asked place in sums only.
"""
import argparse, collections, glob, json, math, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]

MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6"}
BY = "a third reader of the ink who saw neither typing (H94)"
PAD, OVERLAP, OUT_W, RULER = 120, 100, 1366, 46

BRIEF = """# Type one formula of a row, sign for sign

The rows are from a notebook on mathematical logic of the 1920s, written in German: shorthand, some longhand,
and formulas.  In each row below, one formula has been taken out of the typed text and `¤` stands in its place.
**Type that formula as the ink has it.**  Nobody's earlier typing of it is shown to you, and none is in this folder.

## Files

* `rows.md`: the places in order.  For each: its name, the row as typed with its formulas taken out, and the names
  of its pictures.
* The pictures `NAME_1.png`, `NAME_2.png`, ...  The first begins with the row's band over the whole width of the
  page, reduced: black wedges at the left and right mark the row, and two red ticks on the upper edge mark the
  stretch that is enlarged.  Then that stretch enlarged, in one tile or several from left to right, which
  overlap a little.  Each tile has rulers at the top and at the left in the numbers of the page; faint blue lines
  every 50 are part of the rulers, not of the page.
* `notation.md`, `notation_1.png`, `notation_2.png`: see the next section.

{NOTATION}
## The typed row

It is there so that you find the place; you need not read the shorthand, and a typed word can be wrong.  `¤` is
the formula asked for.  `◌` is another formula of the row: not yours.  `~~...~~` is text struck out on the paper.
`⟨...⟩` is an outline nobody read.  `[... ?]` is a doubtful word.  The formula asked for is everything of the
formula that stands at `¤`, between the typed item before it and the one after it; where `¤` is all there is in
the row, the whole row is the formula.  The enlarged stretch was cut by a program between the neighbouring typed
words and holds the formula; a word of the neighbours, or another formula, may show at its ends.

## How to type

As in `notation.md`: German capitals `\\mathfrak{A}` and Latin script capitals plain `A`, as the section on the
two alphabets says; a bar over something `\\overline{...}` as far as
the bar reaches, a line under something `\\underline{...}`, `\\to`, `\\lor`, `\\&`, `\\sim`, `(x)`, `(Ex)`,
indices `_1`, `_{\\nu}`, dots `\\dots`.  Two formulas side by side with a wide gap: `\\quad` between them.

Take your time.  Go bracket by bracket and letter by letter.  Count the opening and the closing brackets as they
stand on the paper and do not balance them yourself.  Look at every bar and how far it reaches, at every index
and stroke.  Compare each capital with the notation sheets.  Where a letter could be one of two (a small Latin
letter against another, a Latin capital against a German one, a letter against a Greek one), type the likelier
one and name the other in the last column.  **Do not correct or complete the mathematics: if the paper has a
slip, type the slip.**  Signs struck out on the paper are left out; say so in the last column.

## What to hand in

`answers.tsv` in this folder, tab-separated, no header, one line for every place of `rows.md`:

    NAME <TAB> $...$ <TAB> certainty 0-100 <TAB> (x1-x2, y) what was hard, which letters could be another

The answer is the formula between dollar signs, or `cannot read`, or `nothing` if no formula stands there.  The
last column begins with the place by the rulers: the x of the first and of the last sign you typed and a y of the
row.  The certainty is your chance that every sign is as on the paper.  Then write `done.txt` with the number of
lines.
"""


def verdicts(path):
    """{place name: {first, argument: first|second|either|neither, certainty}} from the stored result of arbiter.py score."""
    out = {}
    for r in json.load(open(path, encoding="utf-8"))["asked"]:
        a = next(iter(r["argument"].values())); ans = a.get("answer")
        c = str(a.get("certainty", "")).strip()
        out[r["name"]] = dict(first=r["first"], argument=("first" if ans == r["first_is"] else "second") if ans in ("A", "B") else ans, certainty=int(c) if c.isdigit() else None)
    return out


def style_class(text):
    """`german` if a formula has a letter under \\mathfrak or \\mathcal, `latin` if it has Latin capitals only, else `none`."""
    if re.search(r"\\(mathfrak|mathcal)", text):
        return "german"
    return "latin" if re.search(r"[A-Z]", re.sub(r"\\[A-Za-z]+", " ", text)) else "none"


def plain(text):
    """The signs of a formula with the style of its letters taken off."""
    from formulas import fnorm, plain_letters
    return tuple(plain_letters(fnorm(text) or ()))


def stretch(lists, pname, i):
    """(x0, x1, the row's frame, how, run, page of the picture): the part of its row between the typed words next to
    formula i, in page pixels.  A neighbour counts if the recogniser's frames place it; otherwise the row's edge."""
    import marks as MK
    L = lists[pname]; T = L["tokens"]; t = T[i]; pg = t.get("pg") or pname; run = lists[pg]["run"] if pg in lists else L["run"]
    l, fr = MK.line_of(run, pg, t["row"])
    if l is None or fr is None:
        return None
    idx = [j for j, u in enumerate(T) if (u.get("pg") or pname) == pg and u["row"] == t["row"]]; pos = idx.index(i)

    def edge(js, side):
        for j in js:
            u = T[j]
            if u.get("k") and not u["text"].startswith("$") and MK.MARK not in u["text"]:
                w = MK.where(run, pg, t["row"], u["k"])
                if w and w[2].startswith("frames"):
                    return w[1] if side == "left" else w[0]
        return None
    a, b = edge(reversed(idx[:pos]), "left"), edge(idx[pos + 1:], "right")
    how = ("a word" if a is not None else "the row's edge") + " / " + ("a word" if b is not None else "the row's edge")
    a = fr[0] if a is None else a; b = fr[2] if b is None else b
    own = MK.where(run, pg, t["row"], t["k"]) if t.get("k") else None
    if own and own[2].startswith("frames"):
        a, b = min(a, own[0]), max(b, own[1])
    return max(fr[0], min(a, b)), min(fr[2], max(a, b)), fr, how, run, pg


def tile(img, box, zoom):
    """A part of the page enlarged, with rulers in the page's numbers at the top and at the left and faint lines every 50."""
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = box; m = RULER
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    crop = img.crop(box).convert("RGB").resize((round((x1 - x0) * zoom), round((y1 - y0) * zoom)), Image.LANCZOS)
    out = Image.new("RGB", (crop.width + m, crop.height + m), "white"); out.paste(crop, (m, m)); d = ImageDraw.Draw(out)
    for x in range(-(-x0 // 10) * 10, x1, 10):
        px = m + (x - x0) * zoom; big = x % 50 == 0
        d.line((px, m - (12 if big else 5), px, m), fill="black")
        if big:
            d.text((px - 14, 2), str(x), fill="black", font=small); d.line((px, m, px, out.height), fill=(205, 225, 245))
    for y in range(-(-y0 // 10) * 10, y1, 10):
        py = m + (y - y0) * zoom; big = y % 50 == 0
        d.line((m - (12 if big else 5), py, m, py), fill="black")
        if big:
            d.text((2, py - 7), str(y), fill="black", font=small); d.line((m, py, out.width, py), fill=(205, 225, 245))
    return out


def pictures(img, fr, a, b, zoom=1.5, out_w=OUT_W, max_h=1500):
    """The pictures of one place: the row's band over the whole width, reduced, then the stretch a..b (page pixels,
    PAD more on each side) enlarged in tiles as wide as the band, packed into images no higher than max_h.
    -> (images, the tiles' boxes, the stretch and the row's y range in the coordinates of the wide page)."""
    from PIL import Image, ImageDraw
    import marks as MK
    M = MK.M; W, H = img.size; y0, y1 = fr[1] + M, fr[3] + M; TILE = int((out_w - RULER) / zoom)
    s, e = max(0, int(a) + M - PAD), min(W, int(b) + M + PAD)
    if e - s < TILE:
        c = (s + e) // 2; s = max(0, min(W - TILE, c - TILE // 2)); e = s + TILE
    n = max(1, math.ceil((e - s - OVERLAP) / (TILE - OVERLAP)))
    xs = [s] if n == 1 else [round(s + j * (e - s - TILE) / (n - 1)) for j in range(n)]
    boxes = [(x, max(0, y0 - 60), min(W, x + TILE), min(H, y1 + 60)) for x in xs]
    band = (0, max(0, y0 - 110), W, min(H, y1 + 110)); f = out_w / W
    ov = img.crop(band).convert("RGB").resize((out_w, max(1, round((band[3] - band[1]) * f))), Image.LANCZOS); d = ImageDraw.Draw(ov)
    p, q = (y0 - band[1]) * f, (y1 - band[1]) * f
    for x3 in ((0, 14, 0), (out_w, out_w - 14, out_w)):
        d.polygon([(x3[0], p - 8), (x3[1], p), (x3[2], p + 8)], fill="black"); d.polygon([(x3[0], q - 8), (x3[1], q), (x3[2], q + 8)], fill="black")
    for x in (s, e):
        d.line((x * f, 0, x * f, 12), fill=(200, 0, 0), width=3)
    parts = [[ov]]
    for bx in boxes:
        tl = tile(img, bx, zoom)
        if sum(im.height + 10 for im in parts[-1]) + tl.height > max_h and parts[-1]:
            parts.append([])
        parts[-1].append(tl)
    out = []
    for group in parts:
        im = Image.new("RGB", (max(g.width for g in group), sum(g.height for g in group) + 10 * (len(group) - 1)), "white"); y = 0
        for g in group:
            im.paste(g, (0, y)); y += g.height + 10
        out.append(im)
    return out, boxes, (s, e), (y0, y1)


def row_words(T, idx, ask):
    """A row as the reader gets it: its words as typed, the formula asked for as ¤, every other formula or unread
    formula mark as ◌, text struck out on the paper as ~~…~~."""
    import itertools
    import marks as MK
    parts = [((MK.MARK if i == ask else MK.OTHER if (T[i]["text"].startswith("$") or MK.MARK in T[i]["text"]) else T[i]["text"]), bool(T[i]["struck"])) for i in idx]
    out = []
    for gone, group in itertools.groupby(parts, key=lambda x: x[1]):
        run = " ".join(x[0] for x in group); out.append(f"~~{run}~~" if gone else run)
    return " ".join(out)


def asked_places(lists, V, which="argued"):
    """The long formulas two readers typed differently, with what the reader of the argument said where the first
    reading stands as it did then; `argued`: only those where the argument required one of the two."""
    import arbiter as AR
    out = []
    for p in AR.asked_places(lists):
        v = V.get(p["name"])
        if p["sub"] != "long" or v is None or AR.norm(v["first"]) != AR.norm(p["first"]):
            continue
        if which == "argued" and v["argument"] not in ("first", "second"):
            continue
        out.append(dict(p, argument=v["argument"], argument_certainty=v["certainty"], signs=len(AR.norm(p["first"])), style_only=plain(p["first"]) == plain(p["second"])))
    return out


def control_places(lists, asked, n, rng):
    """Hidden controls: long formulas both readers typed alike, on the page they are printed on, outside the held-back
    blocks and not in a row with an asked place; drawn so that their lengths follow those of the asked formulas, in
    turn one with a German or script letter, one with Latin capitals only, one of any kind; one a page."""
    import arbiter as AR
    import collate as C
    import marks as MK
    taken = {(p["pname"], p["pg"], p["row"]) for p in asked}; cand = []
    for name, L in sorted(lists.items()):
        if L["page"] in MK.HELD:
            continue
        for i, t in enumerate(L["tokens"]):
            if (AR.formula_token(t) and (t.get("second") or {}).get("same") is True and len(AR.norm(t["text"])) >= C.SECOND_FROM and t.get("k")
                    and (t.get("pg") or name) == name and (name, name, t["row"]) not in taken):
                cand.append(dict(page=L["page"], pname=name, pg=name, row=t["row"], i=i, ord=AR.ordinal(L["tokens"], name, i), kind="control", key=t["text"],
                                 signs=len(AR.norm(t["text"])), style=style_class(t["text"]), name=f"p{L['page']:03d}_l{t['row']:02d}_f{AR.ordinal(L['tokens'], name, i)}"))
    lens = sorted(p["signs"] for p in asked); out = []; rng.shuffle(cand)
    for j in range(n):
        want = lens[min(len(lens) - 1, int((j + 0.5) * len(lens) / n))] if lens else 8
        pool = [c for c in cand if c not in out and not any(o["pname"] == c["pname"] for o in out)]
        pool = [c for c in pool if c["style"] == ("german", "latin")[j % 3]] if j % 3 < 2 else pool
        if not pool:
            continue
        out.append(min(pool, key=lambda c: abs(c["signs"] - want)))            # the shuffle breaks ties
    return out


def cmd_packet(a):
    import marks as MK
    rng = random.Random(a.seed); lists = MK.load_lists(a.lists); V = verdicts(a.verdicts)
    asked = asked_places(lists, V, a.which); ctl = control_places(lists, asked, a.controls, rng)
    places = sorted(asked + ctl, key=lambda x: (x["page"], x["row"], x["name"]))
    for kind in ("asked", "control"):                          # every sitting gets its share of both, in the order of the pages
        for j, x in enumerate([x for x in places if x["kind"] == kind]):
            x["sitting"] = j % a.sittings + 1
    folder = lambda k: f"{a.dest}/{a.reader}_{k}"
    notation = open(f"{HERE}/config/collation_notation.md", encoding="utf-8").read().replace("the rows you are to collate are other rows", "the rows asked about here are other rows")
    assert "asked about here" in notation                      # the paragraph the collator and the second reader had, word for word but for this
    for k in range(1, a.sittings + 1):
        os.makedirs(folder(k), exist_ok=False)
    md = {k: ["# The rows", ""] for k in range(1, a.sittings + 1)}; hows = collections.Counter(); mp = collections.Counter(); tiles = collections.Counter()
    for x in places:
        T = lists[x["pname"]]["tokens"]; st = stretch(lists, x["pname"], x["i"])
        if st is None:
            x["skipped"] = "no row frame"; continue
        s0, s1, fr, how, run, pg = st
        idx = [j for j, u in enumerate(T) if (u.get("pg") or x["pname"]) == pg and u["row"] == x["row"]]
        x["text"] = row_words(T, idx, x["i"]); hows[(x["kind"], how)] += 1; x["how"] = how
        img, _ = MK.wide_page(pg)
        pics, boxes, (s, e), (y0, y1) = pictures(img, fr, s0, s1, zoom=a.zoom)
        x["stretch"] = [s, e]; x["row_y"] = [y0, y1]; x["boxes"] = [list(b) for b in boxes]; x["files"] = []; tiles[(x["kind"], len(boxes))] += 1
        for j, im in enumerate(pics, 1):
            fn = f"{x['name']}_{j}.png"; im.save(f"{folder(x['sitting'])}/{fn}"); x["files"].append(fn); mp[x["sitting"]] += im.width * im.height / 1e6
        md[x["sitting"]] += [f"## {x['name']}", "", "The row as typed, its formulas taken out (`¤` is the one asked for):", "", f"    l{x['row']:02d}: {x['text']}", "",
               "Pictures: " + ", ".join(f"`{fn}`" for fn in x["files"]) + f".  The stretch enlarged is x {s} to {e}, in {len(boxes)} tile{'s' if len(boxes) != 1 else ''} "
               f"({'; '.join(f'x {b[0]} to {b[2]}' for b in boxes)}); the row's own ink lies between about y = {y0} and y = {y1}.", ""]
    for k in range(1, a.sittings + 1):
        open(f"{folder(k)}/rows.md", "w", encoding="utf-8").write("\n".join(md[k]) + "\n")
        open(f"{folder(k)}/TASK.md", "w", encoding="utf-8").write(BRIEF.replace("{NOTATION}", notation))
        for fn in ("notation.md", "notation_1.png", "notation_2.png"):
            shutil.copy(f"{HERE}/config/notation/{fn}", f"{folder(k)}/{fn}")
    json.dump(dict(seed=a.seed, lists=os.path.abspath(a.lists), verdicts=os.path.abspath(a.verdicts), which=a.which, reader=a.reader, sittings=a.sittings, zoom=a.zoom, places=places),
              open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    A = [x for x in places if x["kind"] == "asked" and "skipped" not in x]; Cn = [x for x in places if x["kind"] == "control" and "skipped" not in x]
    grp = collections.Counter((x["argument"], "80 or more" if (x["argument_certainty"] or 0) >= 80 else "below 80") for x in A)
    print(f"places: {len(A) + len(Cn)}: asked {len(A)} on {len({x['page'] for x in A})} pages ({sum(x['page'] in MK.HELD for x in A)} on pages inside a held-back block), "
          f"hidden controls {len(Cn)} on {len({x['page'] for x in Cn})} pages, all outside those blocks: {all(x['page'] not in MK.HELD for x in Cn)}; skipped: {sum('skipped' in x for x in places)}")
    print("asked, by what the argument required and its certainty:", {f"{k[0]}, {k[1]}": v for k, v in sorted(grp.items())})
    med = lambda v: sorted(v)[len(v) // 2] if v else None
    print(f"signs, median: asked {med([x['signs'] for x in A])}, controls {med([x['signs'] for x in Cn])}; controls' signs: {sorted(x['signs'] for x in Cn)}; "
          f"controls by style: {dict(collections.Counter(x['style'] for x in Cn))}; asked places that differ in the style of letters alone: {sum(x['style_only'] for x in A)}")
    print("the stretch ends at:", {f"{k[0]}: {k[1]}": v for k, v in sorted(hows.items())})
    print("tiles a place:", {f"{k[0]}: {k[1]}": v for k, v in sorted(tiles.items())}, f"; pictures: {sum(len(x.get('files', [])) for x in places)}; megapixels by sitting: { {k: round(v, 1) for k, v in sorted(mp.items())} }")
    print("places by sitting:", {k: f"{sum(x['sitting'] == k and x['kind'] == 'asked' for x in places)} asked, {sum(x['sitting'] == k and x['kind'] == 'control' for x in places)} controls" for k in md},
          "; words in rows.md:", {k: len(" ".join(v).split()) for k, v in md.items()})


def read_answers(path, names):
    """{name: (answer, certainty, note)}; the last line for a name counts."""
    out = {}
    for line in open(path, encoding="utf-8"):
        c = [p.strip() for p in line.rstrip("\n").split("\t")]
        if c and c[0] in names:
            c += [""] * 4; out[c[0]] = (c[1], c[2], c[3])
    return out


def place_of(note):
    """(x1, x2, y) from the start of a note, or None."""
    m = re.match(r"\s*\(\s*(\d+)\s*(?:[-–—]\s*(\d+))?\s*,\s*(\d+)", note or "")
    return (int(m.group(1)), int(m.group(2) or m.group(1)), int(m.group(3))) if m else None


def at_place(x, note):
    """Did the reader type what stands in the stretch of the row asked about?  None if it gave no place."""
    p = place_of(note)
    if p is None:
        return None
    return min(p[0], p[1]) <= x["stretch"][1] + 60 and max(p[0], p[1]) >= x["stretch"][0] - 60 and x["row_y"][0] - 90 <= p[2] <= x["row_y"][1] + 90


def sides(first, second, third):
    """Where three typings have the same number of signs: whose sign the third has at the positions where the first
    two differ: `first`, `second`, `mixed`; None where the lengths differ."""
    import arbiter as AR
    f, s, t = AR.norm(first), AR.norm(second), AR.norm(third)
    if not (len(f) == len(s) == len(t)):
        return None
    d = [k for k in range(len(f)) if f[k] != s[k]]
    if not d:
        return None
    return "first" if all(t[k] == f[k] for k in d) else "second" if all(t[k] == s[k] for k in d) else "mixed"


def fit(a, b):
    """The fewest signs to change so that the shorter of two typings stands somewhere inside the longer one: 0 where
    they differ only in where the formula begins and ends."""
    if len(a) > len(b):
        a, b = b, a
    prev = [0] * (len(b) + 1)                                   # the longer one may begin earlier
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return min(prev)                                            # and end later


def kind_of(first, second):
    """What two typings of one formula differ in."""
    import arbiter as AR
    f, s = AR.norm(first), AR.norm(second)
    if plain(first) == plain(second):
        return "the style of letters only"
    if fit(f, s) == 0:
        return "only where the formula ends: the first has more" if len(f) > len(s) else "only where the formula ends: the second has more"
    if fit(plain(first), plain(second)) == 0:
        return "where it ends and the style of letters"
    return "signs, the two as long within one sign" if abs(len(f) - len(s)) <= 1 else "signs, and one is longer"


def third_says(first, second, answer, outcome):
    """How a third typing stands to the first two."""
    import arbiter as AR
    if outcome in ("first", "second"):
        return f"the {outcome}, sign for sign"
    if outcome == "none typed":
        return "no formula typed"
    f, s, t = AR.norm(first), AR.norm(second), AR.norm(answer); a, b = fit(f, t), fit(s, t)
    inside = [w for w, d in (("the first", a), ("the second", b)) if d == 0]
    if inside:
        return "other ends, no sign changed against " + " and ".join(inside)
    return "signs changed against both, fewer against the first" if a < b else "signs changed against both, fewer against the second" if b < a else "signs changed against both alike"


def cmd_kinds(a):
    import arbiter as AR
    import marks as MK
    if os.path.exists(f"{a.dest}/host-only.json"):
        P, reader, sc = judge(a.dest); tab = collections.defaultdict(collections.Counter); n = has = 0
        for x in P:
            if x["kind"] == "asked":
                tab[(x["argument"], kind_of(x["first"], x["second"]))][third_says(x["first"], x["second"], x["answer"], x["outcome"])] += 1
                f, s, t = AR.norm(x["first"]), AR.norm(x["second"]), AR.norm(x["answer"])
                if fit(f, s) == 0 and len(f) > len(s):
                    n += 1; has += fit(f, t) == 0 and len(t) >= len(f)
        for (arg, k), c in sorted(tab.items()):
            print(f"the argument required the {arg}; the two typings differ in {k}: {sum(c.values())}")
            for t, v in sorted(c.items()):
                print(f"      third typing: {t}: {v}")
        print(f"the first has a run more than the second at {n} places; the third typing holds the whole first typing at {has}")
        C = [x for x in P if x["kind"] == "control" and x["outcome"] != "none typed"]
        d = collections.Counter(fit(AR.norm(x["key"]), AR.norm(x["answer"])) for x in C)
        print(f"controls: the key stands in the third typing without a sign changed at {d[0]} of {len(C)}, with one changed at {d[1]}")
    else:
        P = AR.asked_places(MK.load_lists(a.dest)); c = collections.Counter((p["sub"], kind_of(p["first"], p["second"])) for p in P)
        print(f"places where two typed formulas differ and nothing settled it: {len(P)}")
        for k, v in sorted(c.items()):
            print(f"   {k[0]}: {k[1]}: {v}")


def judge(dest):
    """(places with `answer`, `outcome` and `at_place`; reader name; score of the controls)."""
    import formula_check as FC
    host = json.load(open(f"{dest}/host-only.json", encoding="utf-8")); reader = host["reader"]
    P = [x for x in host["places"] if "skipped" not in x]; ans = {}; done = set()
    for k in range(1, host["sittings"] + 1):                    # a sitting not yet handed in is left out of every count
        if os.path.exists(f"{dest}/{reader}_{k}/answers.tsv"):
            ans.update(read_answers(f"{dest}/{reader}_{k}/answers.tsv", {x["name"] for x in P if x["sitting"] == k})); done.add(k)
    P = [x for x in P if x["sitting"] in done]
    for x in P:
        a = ans.get(x["name"]); x["answer"], x["certainty"], x["note"] = a if a else ("", "", "")
        f = x["answer"]; typed = f.startswith("$") and f.endswith("$") and len(f) > 2
        x["at_place"] = at_place(x, x["note"]) if typed else None
        if not typed:
            x["outcome"] = "none typed"
        elif x["kind"] == "control":
            x["outcome"] = "right" if FC.same_formula(f, x["key"]) else "another"
            x["letters"] = plain(f) == plain(x["key"])              # the same signs once the style of the letters is taken off
        else:
            x["outcome"] = "first" if FC.same_formula(f, x["first"]) else "second" if FC.same_formula(f, x["second"]) else "another"
            x["sides"] = sides(x["first"], x["second"], f) if x["outcome"] == "another" else None
            x["letters"] = [w for w in ("first", "second") if plain(f) == plain(x[w])]
    C = [x for x in P if x["kind"] == "control"]; styled = [x for x in C if x["style"] in ("german", "latin")]
    return P, reader, dict(model=MODELS.get(reader, reader), sittings=sorted(done), answers=len(ans), of=len(P), controls=len(C), controls_right=sum(x["outcome"] == "right" for x in C),
                           controls_at_another_place=sum(x["at_place"] is False for x in C), controls_missed=sorted(x["name"] for x in C if x["outcome"] != "right"),
                           styled_controls=len(styled), style_mistaken=sum(x["outcome"] != "right" and x.get("letters") is True for x in styled),
                           by_style={k: [sum(x["outcome"] == "right" for x in C if x["style"] == k), sum(x["style"] == k for x in C)] for k in ("german", "latin", "none")})


def cmd_score(a):
    import marks as MK
    P, reader, sc = judge(a.dest); A = [x for x in P if x["kind"] == "asked"]
    print(f"{reader} ({sc['model']}): answers {sc['answers']} of {sc['of']}; controls typed sign for sign as both earlier readers: {sc['controls_right']} of {sc['controls']}; "
          f"control answers at another place: {sc['controls_at_another_place']}")
    print(f"  controls right, by the style of their capitals: " + ", ".join(f"{k} {v[0]} of {v[1]}" for k, v in sc["by_style"].items()) +
          f"; right letters in another style: {sc['style_mistaken']} of the {sc['styled_controls']} with a capital")
    if a.controls:
        for x in P:
            if x["kind"] == "control":
                print(f"  {x['name']} ({x['signs']} signs, {x['style']}): key {x['key']} | typed {x['answer']} ({x['certainty']}) -> {x['outcome']}"
                      + ("" if x["outcome"] != "another" else ", the letters right, their style not" if x.get("letters") else "") + f"; at the place: {x['at_place']} | {x['note'][:140]}")
    grp = lambda x: f"{x['argument']}, " + ("80 or more" if (x["argument_certainty"] or 0) >= 80 else "below 80") if x["argument"] in ("first", "second") else x["argument"]
    cols = ("first", "second", "another", "none typed")
    print("| what the argument required | places | third typing = first | = second | another formula | none |"); print("|---|---|---|---|---|---|")
    for g in sorted({grp(x) for x in A}) + ["together"]:
        sel = [x for x in A if g == "together" or grp(x) == g]
        print(f"| {g} | {len(sel)} | " + " | ".join(str(sum(x["outcome"] == c for x in sel)) for c in cols) + " |")
    for lab, sel in (("on pages inside a held-back block", [x for x in A if x["page"] in MK.HELD]), ("on other pages", [x for x in A if x["page"] not in MK.HELD])):
        print(f"  {lab}: {len(sel)}: " + ", ".join(f"{c} {sum(x['outcome'] == c for x in sel)}" for c in cols))
    print("  answers given at another place than the stretch asked about:", sum(x["at_place"] is False for x in A), "; without a place:", sum(x["at_place"] is None and x["outcome"] != "none typed" for x in A))
    so = [x for x in A if x["style_only"]]
    print(f"  places where the first two differ in the style of letters alone: {len(so)}: " + ", ".join(f"{c} {sum(x['outcome'] == c for x in so)}" for c in cols))
    print("  another formula, but the signs of the first once the style of letters is taken off:", sum(x["outcome"] == "another" and "first" in x["letters"] for x in A if not x["style_only"]),
          "; of the second:", sum(x["outcome"] == "another" and "second" in x["letters"] for x in A if not x["style_only"]))
    oth = [x for x in A if x["outcome"] == "another"]
    print("  another formula: at the signs where the first two differ the third has", dict(collections.Counter(x["sides"] or "not the same number of signs" for x in oth)))
    cert = lambda sel: sorted(int(x["certainty"]) for x in sel if x["certainty"].isdigit())
    for c in cols[:3]:
        v = cert([x for x in A if x["outcome"] == c])
        if v:
            print(f"  the third reader's certainty where its typing is {c}: median {v[len(v) // 2]}, lowest {v[0]}, highest {v[-1]}")
    json.dump(dict(reader=reader, **sc, asked=[{k: x.get(k) for k in ("name", "page", "pname", "pg", "row", "ord", "first", "second", "argument", "argument_certainty", "answer", "certainty",
                                                                    "note", "outcome", "sides", "letters", "style_only", "at_place")} for x in A]),
              open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def decide(x, counting, styles_kept=True):
    """(decision, why) for an asked place.  `styles_kept`: on the controls the reader kept German and Latin letters apart."""
    if not counting:
        return "stays doubtful", "the reader did not pass the controls"
    if x.get("style_only") and x["outcome"] == "first" and not styles_kept:
        return "stays doubtful", "the two typings differ in the style of letters alone, and the reader did not keep the styles apart on the controls"
    if x["at_place"] is False:
        return "stays doubtful", "the third reader typed what stands at another place"
    if x["outcome"] == "first":
        return "doubt mark off", "the third reader typed the printed formula sign for sign"
    if x["outcome"] == "second":
        return "stays doubtful", "the third reader typed the second reading, and the two are one model"
    return "stays doubtful", "the third reader typed another formula" if x["outcome"] == "another" else "the third reader typed no formula"


def passes(sc, min_controls):
    """(the reader counts, it kept German and Latin letters apart): at least min_controls controls typed sign for sign
    and none at another place; at most one control with the right letters in another style."""
    return sc["controls_right"] >= min_controls and sc["controls_at_another_place"] == 0, sc["style_mistaken"] <= 1


def cmd_outcome(a):
    P, reader, sc = judge(a.dest); counting, kept = passes(sc, a.min_controls)
    out = []
    for x in P:
        if x["kind"] == "asked":
            d, why = decide(x, counting, kept)
            out.append({k: x.get(k) for k in ("name", "page", "pname", "pg", "row", "ord", "first", "second", "argument", "argument_certainty", "outcome", "sides", "letters", "style_only", "at_place")}
                       | dict(third=x["answer"], third_certainty=x["certainty"], decision=d, why=why))
    json.dump(dict(reader={reader: sc}, counting=counting, styles_kept=kept, places=out), open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"reader counts: {counting}; kept the styles of letters apart on the controls: {kept}; places {len(out)}: " + ", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(x["decision"] for x in out).items())))


def apply_outcome(tokens, pname, places, by=BY):
    """A page's token list with the outcome: every asked token gets `third_typing` = {text, same, clears, by}; with
    `clears` the edition prints the formula plain (collate.settled).  A place is found by its row and its number
    among the row's typed formulas, and only if the first reading still stands there.  -> (tokens, names found)."""
    import arbiter as AR
    out = [dict(t) for t in tokens]; done = []
    for x in places:
        if x["pname"] != pname:
            continue
        cand = [i for i, t in enumerate(tokens) if AR.formula_token(t) and (t.get("pg") or pname) == x["pg"] and t["row"] == x["row"] and AR.ordinal(tokens, pname, i) == x["ord"]]
        if len(cand) != 1 or AR.norm(tokens[cand[0]]["text"]) != AR.norm(x["first"]):
            continue
        out[cand[0]]["third_typing"] = dict(text=x["third"] or None, same=x["outcome"] if x["outcome"] in ("first", "second") else None, clears=x["decision"] == "doubt mark off",
                                            name=x["name"], by=by)
        done.append(x["name"])
    return out, done


def cmd_apply(a):
    out = json.load(open(a.outcome, encoding="utf-8")); n = m = 0; rd = out["reader"]
    for d in a.lists:
        for f in sorted(glob.glob(f"{d}/*.json")):
            A = json.load(open(f, encoding="utf-8")); pname = os.path.basename(f)[:-5]
            mine = [x for x in out["places"] if x["pname"] == pname]
            if not mine or "tokens" not in A:
                continue
            A["tokens"], done = apply_outcome(A["tokens"], pname, mine, by=a.by)
            A["third_typing"] = dict(by=a.by, reader=rd, places=[dict(x, found=x["name"] in done) for x in mine])
            json.dump(A, open(f, "w", encoding="utf-8"), ensure_ascii=False)
            n += len(done); m += sum(x["decision"] == "doubt mark off" for x in mine if x["name"] in done)
    print(f"{n} places entered in the lists, the doubt mark off at {m} ({sum(x['decision'] == 'doubt mark off' for x in out['places'])} to take off)")


def third_section(A):
    """The section of a page file on its formulas typed a third time (cmd_edition of collate.py)."""
    R = A.get("third_typing")
    if not R:
        return []
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    name, sc = next(iter(R["reader"].items())); P = R["places"]
    arg = lambda x: f"{x['argument']} ({x['argument_certainty']})" if x.get("argument") else ""
    rows = ["| row | first reading (printed) | second reading | third typing | the argument required | |", "|---|---|---|---|---|---|"]
    for x in P:
        third = "the first, sign for sign" if x["outcome"] == "first" else "the second, sign for sign" if x["outcome"] == "second" else cell(x["third"] or "no formula typed")
        rows.append(f"| l{x['row']:02d} | {cell(x['first'])} | {cell(x['second'])} | {third} | {arg(x)} | {'printed plain' if x['decision'] == 'doubt mark off' and x['found'] else 'doubtful'} |")
    return ["## Formulas that two readers typed differently, typed a third time", "",
            f"A third reader ({MODELS.get(name, name)}) who saw neither typing got the row's words with every formula taken out and the photograph of the row, the stretch with the "
            "formula enlarged twice, and typed the formula (`scripts/ms1927/third.py`, notebook H94).  Asked were the places where the reader of the argument had required one of the "
            "two typings (H92; tried on places with a known answer in H93).  **Where the third typing is the printed formula sign for sign, the doubt mark is taken off; everything "
            f"else stays as it was.**  On this page: {len(P)} place{'s' if len(P) != 1 else ''}, the mark taken off at {sum(x['decision'] == 'doubt mark off' and x['found'] for x in P)}.  "
            f"Hidden controls of the round: the reader typed {sc['controls_right']} of {sc['controls']} formulas that the first two readers had typed alike sign for sign as they had.", ""] + rows + [""]


def cmd_publish(a):
    """The round's text files, no pictures: the brief, the outcome, the controls with their keys; an asked row's typed
    words are not published (`rows.md` holds rows of pages inside held-back blocks)."""
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); P, reader, sc = judge(a.dest)
    os.makedirs(a.out, exist_ok=True)
    shutil.copy(f"{a.dest}/{reader}_1/TASK.md", f"{a.out}/TASK.md")
    for k in sc["sittings"]:
        shutil.copy(f"{a.dest}/{reader}_{k}/answers.tsv", f"{a.out}/answers_{k}.tsv")
    counting, kept = passes(sc, a.min_controls)
    rows = ["place\tpage\trow\tkind\tsigns\tfirst reading or key\tsecond reading\tthe argument required\tits certainty\tthird typing\tits certainty\toutcome\tat the place asked\tdecision\twhy"]
    for x in P:
        d, why = decide(x, counting, kept) if x["kind"] == "asked" else ("", "")
        rows.append("\t".join(str(v if v is not None else "") for v in (x["name"], x["page"], x["row"], x["kind"], x["signs"], x.get("first") or x.get("key"), x.get("second", ""),
                                                                      x.get("argument", ""), x.get("argument_certainty", ""), x["answer"], x["certainty"], x["outcome"], x["at_place"], d, why)))
    open(f"{a.out}/places.tsv", "w", encoding="utf-8").write("\n".join(rows) + "\n")
    A = [x for x in P if x["kind"] == "asked"]
    json.dump(dict(round="H94", reader={reader: sc}, counting=counting, styles_kept=kept, applied_to_the_edition=bool(a.applied), seed=host["seed"],
                   asked=len(A), outcomes=dict(collections.Counter(x["outcome"] for x in A)),
                   decisions=dict(collections.Counter(decide(x, counting, kept)[0] for x in A))), open(f"{a.out}/summary.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{a.out}: {len(P)} places")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers()
    p = sub.add_parser("packet"); p.add_argument("lists"); p.add_argument("dest"); p.add_argument("--verdicts", required=True); p.add_argument("--which", default="argued", choices=("argued", "all"))
    p.add_argument("--controls", type=int, default=12); p.add_argument("--seed", type=int, default=94); p.add_argument("--reader", default="sonnet"); p.add_argument("--sittings", type=int, default=2)
    p.add_argument("--zoom", type=float, default=1.5); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--controls", action="store_true"); p.set_defaults(f=cmd_score)
    p = sub.add_parser("outcome"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--min-controls", type=int, default=6); p.set_defaults(f=cmd_outcome)
    p = sub.add_parser("apply"); p.add_argument("outcome"); p.add_argument("lists", nargs="+"); p.add_argument("--by", default=BY); p.set_defaults(f=cmd_apply)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--applied", action="store_true"); p.add_argument("--min-controls", type=int, default=6)
    p.set_defaults(f=cmd_publish)
    p = sub.add_parser("kinds"); p.add_argument("dest"); p.set_defaults(f=cmd_kinds)
    a = ap.parse_args()
    if not hasattr(a, "f"):
        ap.print_help(); return 1
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
