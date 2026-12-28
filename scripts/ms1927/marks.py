#!/usr/bin/env python
"""Stage 8g of the scholar loop on the 1927 notebook: the formula marks that the collation left unread, typed by two
readers who have the row with the mark, the rows above and below as typed, and the photograph; no argument.

    marks.py packet LISTS DEST [--controls 8 --planted 6 --seed 90 --readers opus,sonnet]
    marks.py score DEST [--controls]            counts only; --controls prints the hidden controls row by row
    marks.py outcome DEST OUT.json              what the edition does at each mark (the rule of loop_marks.decide2)
    marks.py check DEST                         evaluator: the formula score of the held-back blocks before and after, sums only
    marks.py apply OUT.json LISTS [LISTS ...]   the outcome into collated token lists (rebuild_edition.sh, after letters.py)
    marks.py publish DEST OUT [--applied]       the round's tables without pictures

LISTS is a folder built by scripts/ms1927/rebuild_edition.sh: its v79 and v20 hold the collated token lists.

The pictures are cut from the page built 130 pixels wider on every side (scripts/edge_audit.py), so a row that
runs to the edge is whole.  The place of a mark along its row is known from the recogniser that set it (the frames
of its token); the reader gets the part of the row around it enlarged twice and the whole band reduced.

Hidden controls lie on pages outside the blocks that have a held-back transcription, so that the host can look at
them before the readers do: rows where the collator and the second formula reader typed the same short formula
(taken out, a mark in its place), and rows of plain words with a mark set between two of them (`nothing`).
Nothing here opens a transcription.  An asked row is never printed by `score`.
"""
import argparse, collections, glob, json, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{HERE}/scripts", f"{HERE}/src", HERE]

M = 130                                                          # the margin of the wide page
HELD = set(range(17, 20)) | set(range(22, 28)) | set(range(73, 79)) | set(range(81, 85)) | set(range(90, 100)) | {101, 102}
RUNS = (("v79", "N79"), ("v20", "N20"))
MARK, OTHER = "¤", "◌"
PUNCT = ".,;:!?()"
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6"}
is_mark = lambda t: MARK in t["text"]


def load_lists(build):
    """{page name: {run, page, tokens}} for the pages of the edition, each from the run it was read in."""
    by = {e["name"]: e for e in json.load(open(f"{HERE}/edition/ms1927/pages.json", encoding="utf-8"))}
    out = {}
    for v, run in RUNS:
        for f in sorted(glob.glob(f"{build}/{v}/*.json")):
            n = os.path.basename(f)[:-5]
            if n in by and by[n].get("run") == run:
                out[n] = dict(run=run, page=int(by[n]["page"]), tokens=json.load(open(f, encoding="utf-8"))["tokens"])
    return out


def line_of(run, pg, row, cache={}):
    """(the first reading's record of a row, its frame on the page)."""
    if (run, pg) not in cache:
        R = json.load(open(f"{HERE}/data/ms1927/{run}/readings_corrected/{pg}.json", encoding="utf-8"))
        fr = {int(l["line"]): l["bbox"] for l in json.load(open(f"{HERE}/data/ms1927/{run}/lines/{pg}.json"))["lines"] if l.get("bbox")}
        cache[(run, pg)] = ({int(l["line"]): l for l in R["lines"]}, fr)
    return cache[(run, pg)][0].get(row), cache[(run, pg)][1].get(row)


def along(line, frame, toks, k, gap=False):
    """(x0, x1, how): where word k (from 1) of a row stands, in page pixels; with `gap`, the space before it.
    The recogniser's frames are two strip pixels wide and the strip is the row's frame scaled, so a frame f lies at
    the share 2 f / w of the frame's width.  Without frames for the word: by the share of the letters before it."""
    x0, x1 = frame[0], frame[2]; W = x1 - x0
    px = lambda f: min(x1, max(x0, x0 + 2.0 * f / max(1, line.get("w") or 1) * W))
    eh = line.get("evidence_hyp") or []
    if not (k and 0 < k <= len(toks)):
        return x0, x1, "the whole row"
    if len(eh) == len(toks):
        if gap:
            return (px(eh[k - 2]["f1"]) if k > 1 else x0), px(eh[k - 1]["f0"]), "frames"
        return px(eh[k - 1]["f0"]), px(eh[k - 1]["f1"]), "frames"
    marks = [i for i, t in enumerate(toks) if t.strip("~") == MARK]; hm = [e for e in eh if e["tok"] == MARK]
    if not gap and (k - 1) in marks and len(hm) == len(marks):
        e = hm[marks.index(k - 1)]
        return px(e["f0"]), px(e["f1"]), "frames of the mark"
    import difflib
    sm = difflib.SequenceMatcher(a=[t.strip("~") for t in toks], b=[e["tok"] for e in eh], autojunk=False)
    at = {i: j for blk in sm.get_matching_blocks() for i, j in zip(range(blk.a, blk.a + blk.size), range(blk.b, blk.b + blk.size))}
    if (k - 1) in at and not gap:
        e = eh[at[k - 1]]
        return px(e["f0"]), px(e["f1"]), "frames, words aligned"
    left = [i for i in at if i < k - 1]; right = [i for i in at if i > k - 1 or (gap and i == k - 1)]
    if left or right:
        a = px(eh[at[max(left)]]["f1"]) if left else x0; c = px(eh[at[min(right)]]["f0"]) if right else x1
        far = (k - 1 - max(left) if left else k) + (min(right) - (k - 1) if right else len(toks) - k)
        return min(a, c), max(a, c), "between aligned words" if far <= 3 else "between aligned words, far apart"
    n = sum(len(t) + 1 for t in toks); a = sum(len(t) + 1 for t in toks[:k - 1]); c = a + len(toks[k - 1])
    if gap:
        a, c = max(0, a - 1), a
    return x0 + W * a / n, x0 + W * c / n, "share of the letters"


def where(run, pg, row, k, gap=False):
    import score1927 as S
    l, b = line_of(run, pg, row)
    if l is None or b is None:
        return None
    return along(l, b, S.row_text(l).split(), k, gap)


def row_indices(tokens, name, row):
    return [i for i, t in enumerate(tokens) if (t.get("pg") or name) == name and t["row"] == row]


def render(tokens, idx, ask=None, before=None):
    """A row as the reader gets it: the asked mark as ¤ (or a ¤ set before token `before`), any other unread mark as ◌,
    text struck out on the paper as ~~…~~, formulas as typed."""
    parts = []
    for i in idx:
        t = tokens[i]; x = t["text"]
        if i == before:
            parts.append((MARK, False))
        s = x.replace(MARK, MARK if i == ask else OTHER) if MARK in x else x
        if i == ask and MARK not in x:
            s = MARK                                              # a typed formula taken out
        parts.append((s, bool(t["struck"])))
    out = []
    for gone, group in __import__("itertools").groupby(parts, key=lambda p: p[1]):
        run = " ".join(p[0] for p in group)
        out.append(f"~~{run}~~" if gone else run)
    return " ".join(out)


def formula_signs(tokens, idx, skip=None):
    """The signs of the formulas typed in a row, in order, as one tuple."""
    import loop_marks as LM
    out = []
    for i in idx:
        x = tokens[i]["text"]
        if i != skip and x.startswith("$") and not tokens[i]["struck"]:
            n = LM.norm(x)
            out += list(n) if isinstance(n, tuple) else []
    return tuple(out)


def asked_places(lists):
    out = []
    for n, L in sorted(lists.items(), key=lambda kv: kv[1]["page"]):
        per = collections.Counter()
        for i, t in enumerate(L["tokens"]):
            if is_mark(t) and not t["struck"] and (t.get("pg") or n) == n:
                per[t["row"]] += 1
                out.append(dict(page=L["page"], pname=n, run=L["run"], row=t["row"], k=t.get("k"), i=i, kind="asked", key=None,
                                name=f"p{L['page']:03d}_l{t['row']:02d}" + ("" if per[t["row"]] == 1 else "abcdefgh"[per[t["row"]] - 1])))
    return out


def control_places(lists, n_formula, n_planted, rng, taken=()):
    """Hidden controls on pages outside the held-back blocks, at most one a page for each kind."""
    import loop_marks as LM
    import score1927 as S
    formula, planted = [], []
    for n, L in sorted(lists.items()):
        if L["page"] in HELD:
            continue
        T = L["tokens"]; rows = collections.defaultdict(list)
        for i, t in enumerate(T):
            if (t.get("pg") or n) == n:
                rows[t["row"]].append(i)
        for r, idx in sorted(rows.items()):
            if (n, r) in taken or any(T[i]["struck"] or MARK in T[i]["text"] or "⟨" in T[i]["text"] for i in idx):
                continue
            l, b = line_of(L["run"], n, r)
            if l is None or b is None or b[3] - b[1] > 260:
                continue
            toks = S.row_text(l).split()
            fs = [i for i in idx if T[i]["text"].startswith("$")]
            for i in fs:
                t = T[i]; nm = LM.norm(t["text"]) if t["text"].endswith("$") else None
                if (isinstance(nm, tuple) and 1 <= len(nm) <= 6 and (t.get("cert") or 0) >= 80 and (t.get("second") or {}).get("same") is True and t.get("k")
                        and sum(T[j]["text"] == t["text"] for j in fs) == 1):
                    w = along(l, b, toks, t["k"])
                    if w[2].startswith("frames"):
                        formula.append(dict(page=L["page"], pname=n, run=L["run"], row=r, k=t["k"], i=i, kind="control", key=t["text"]))
            plain = [i for i in idx if T[i].get("cert") is None and T[i].get("k") and re.fullmatch(r"[^\W\d_]+[.,;:]?", T[i]["text"])]
            if not fs and len(plain) == len(idx) >= 5 and len(toks) == len(idx) and [T[i]["k"] for i in idx] == list(range(1, len(idx) + 1)) \
                    and len(l.get("evidence_hyp") or []) == len(toks):
                j = rng.randrange(1, len(idx))
                w = along(l, b, toks, T[idx[j]]["k"], gap=True)
                planted.append(dict(page=L["page"], pname=n, run=L["run"], row=r, k=T[idx[j]]["k"], i=idx[j], kind="control", key="nothing", planted=True))
    out = []
    for cand, want in ((formula, n_formula), (planted, n_planted)):
        rng.shuffle(cand); seen = set()
        for c in cand:
            if len([o for o in out if bool(o.get("planted")) == bool(c.get("planted"))]) >= want:
                break
            if c["pname"] not in seen and not any(o["pname"] == c["pname"] and abs(o["row"] - c["row"]) <= 2 for o in out):
                c["name"] = f"p{c['page']:03d}_l{c['row']:02d}"; out.append(c); seen.add(c["pname"])
    return out


def wide_page(pname, cache={}):
    """(the page built M pixels wider on every side as a PIL image, the old page's width)."""
    if pname not in cache:
        import numpy as np
        from PIL import Image
        import edge_audit as E
        rec = next(r for r in E.records("1927") if r["name"] == pname)
        rgb = E.load_rgb(rec["photo"])
        if rec.get("rotate180"):
            rgb = np.ascontiguousarray(rgb[::-1, ::-1])
        ext, ok, pw = E.extended(rgb, rec, M)
        E.with_old(ext, rec, pw, M)
        cache.clear(); cache[pname] = (Image.fromarray(ext), pw)
    return cache[pname]


def picture(img, frame, at, half=330, above=110, below=110, out_w=1366):
    """One picture for a place: the row's band over the page's whole width, reduced (wedges at the sides for the row,
    two ticks on the upper edge for the part enlarged), and under it that part enlarged twice with rulers.  All
    coordinates are those of the wide page.  -> (picture, the part's box, the row's y range)."""
    from PIL import Image, ImageDraw
    import letter_locate as LL
    W, H = img.size
    y0, y1 = frame[1] + M, frame[3] + M
    band = (0, max(0, y0 - above), W, min(H, y1 + below))
    f = out_w / W
    ov = img.crop(band).convert("RGB").resize((out_w, max(1, round((band[3] - band[1]) * f))), Image.LANCZOS); d = ImageDraw.Draw(ov)
    a, b = (y0 - band[1]) * f, (y1 - band[1]) * f
    for xs in ((0, 14, 0), (out_w, out_w - 14, out_w)):
        d.polygon([(xs[0], a - 8), (xs[1], a), (xs[2], a + 8)], fill="black"); d.polygon([(xs[0], b - 8), (xs[1], b), (xs[2], b + 8)], fill="black")
    cx = int(round(at)) + M
    x0 = max(0, min(W - 2 * half, cx - half)); box = (x0, max(0, y0 - 60), min(W, x0 + 2 * half), min(H, y1 + 60))
    for x in (box[0], box[2]):
        d.line((x * f, 0, x * f, 12), fill=(200, 0, 0), width=3)
    tile = LL.draw_tile(img, box, [], False)
    out = Image.new("RGB", (max(out_w, tile.width), ov.height + 10 + tile.height), "white")
    out.paste(ov, (0, 0)); out.paste(tile, (0, ov.height + 10))
    return out, box, (y0, y1)


NOTE_1927 = """
## In this folder: what is different from the description above

* The notebook is of 1927.  Each row has **one picture**, `NAME.png`.  Its upper part is the row's band over the
  whole width of the page, reduced: the black wedges at the left and right mark the row, and the two red ticks on
  the upper edge mark the part that is enlarged.  Its lower part is that part of the row enlarged twice, with
  rulers at the top and at the left; give the place of what you type by these rulers.
* The place of the mark was found by a program and lies in the enlarged part, most likely near its middle; it can
  be off by a word.  Find it by what is typed before and after, as described.
* In the last column of `answers.tsv` begin with the place in the rulers' numbers: for a single sign one point,
  `(x, y)`; for a formula of several signs the x of its first and of its last sign, `(x1-x2, y)`; for `nothing`
  the x of the two typed items between which you looked, `(x1-x2, y)`.
* In a typed row `◌` is another place where a formula stands unread: not yours.  `~~…~~` is text struck out on the
  paper.  `⟨…⟩` is an outline nobody read.  A `[… ?]` is a doubtful reading.
"""


def cmd_packet(a):
    import loop_marks as LM
    rng = random.Random(a.seed); lists = load_lists(a.lists)
    asked = asked_places(lists)
    ctl = control_places(lists, a.controls, a.planted, rng, taken={(x["pname"], x["row"]) for x in asked})
    places = sorted(asked + ctl, key=lambda x: (x["page"], x["row"], x["name"]))
    os.makedirs(a.dest, exist_ok=False); names = a.readers.split(","); md = ["# The rows", ""]; hows = collections.Counter()
    for x in places:
        T = lists[x["pname"]]["tokens"]; idx = row_indices(T, x["pname"], x["row"])
        x["text"] = render(T, idx, before=x["i"]) if x.get("planted") else render(T, idx, ask=x["i"])
        _, fr = line_of(x["run"], x["pname"], x["row"])
        if fr is None:
            x["skipped"] = "no row frame"; continue
        w = where(x["run"], x["pname"], x["row"], x["k"], gap=bool(x.get("planted")))
        if not x["k"]:                                         # a mark the collator added: between its neighbours in the row
            pos = idx.index(x["i"]); ks = lambda ii: [where(x["run"], x["pname"], x["row"], T[i]["k"]) for i in ii if T[i].get("k")]
            lt, rt = ks(idx[:pos]), ks(idx[pos + 1:])
            if lt or rt:
                w = (lt[-1][1] if lt else fr[0], rt[0][0] if rt else fr[2], "between its neighbours")
                w = (min(w[0], w[1]), max(w[0], w[1]), w[2])
        x["how"] = w[2]; hows[(x["kind"], w[2])] += 1
        img, pw = wide_page(x["pname"])
        rough = not w[2].startswith("frames") and w[1] - w[0] > 250
        pic, box, (ry0, ry1) = picture(img, fr, (w[0] + w[1]) / 2, half=450 if rough else 330)
        x["x"] = [round(w[0] + M), round(w[1] + M)]; x["box"] = list(box); x["row_y"] = [ry0, ry1]
        rows = sorted({t["row"] for t in T if (t.get("pg") or x["pname"]) == x["pname"]})
        pos = rows.index(x["row"]); near = lambda rr: [f"    l{r:02d}: {render(T, row_indices(T, x['pname'], r))}" for r in rr]
        up, down = near(rows[max(0, pos - 2):pos]), near(rows[pos + 1:pos + 3])
        x["near"] = [list(formula_signs(T, idx, skip=x["i"] if not x.get("planted") else None))] + \
                    [list(formula_signs(T, row_indices(T, x["pname"], r))) for r in rows[max(0, pos - 1):pos] + rows[pos + 1:pos + 2]]
        md += [f"## {x['name']}", ""] + (["The rows above, as typed:", ""] + up + [""] if up else []) + \
              ["The row asked about (`¤` is the place):", "", f"    l{x['row']:02d}: {x['text']}", ""] + (["The rows below, as typed:", ""] + down + [""] if down else []) + \
              [f"Picture: `{x['name']}.png`.  The row's own ink lies between about y = {ry0} and y = {ry1}; the enlarged part shows x {box[0]} to {box[2]}, y {box[1]} to {box[3]}.", ""]
        for n in names:
            os.makedirs(f"{a.dest}/{n}", exist_ok=True); pic.save(f"{a.dest}/{n}/{x['name']}.png")
    for n in names:
        open(f"{a.dest}/{n}/rows.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
        brief = open(f"{HERE}/config/unread_mark.md", encoding="utf-8").read().replace("about 1930", "of the 1920s")
        open(f"{a.dest}/{n}/TASK.md", "w", encoding="utf-8").write(brief + LM.CONTEXT + NOTE_1927)
        for fn in ("notation.md", "notation_1.png", "notation_2.png"):
            shutil.copy(f"{HERE}/config/notation/{fn}", f"{a.dest}/{n}/{fn}")
    json.dump(dict(seed=a.seed, lists=os.path.abspath(a.lists), places=places), open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    A = [x for x in places if x["kind"] == "asked"]; C = [x for x in places if x["kind"] == "control"]
    print(f"places: {len(places)}: asked {len(A)} on {len({x['page'] for x in A})} pages ({sum(x['page'] in HELD for x in A)} on pages inside a held-back block), "
          f"hidden controls {len(C)}: {sum(not x.get('planted') for x in C)} with a formula taken out, {sum(bool(x.get('planted')) for x in C)} with a mark where nothing stands, "
          f"all on pages outside those blocks: {all(x['page'] not in HELD for x in C)}; skipped: {sum('skipped' in x for x in places)}")
    print("place along the row found by:", {f"{k[0]}: {k[1]}": v for k, v in sorted(hows.items())})
    from PIL import Image
    print("megapixels:", round(sum(Image.open(f).size[0] * Image.open(f).size[1] for f in glob.glob(f"{a.dest}/{names[0]}/p*.png")) / 1e6, 1))


UNDER = re.compile(r"\\underline\s*\{((?:[^{}]|\{[^{}]*\})*)\}")


def plain(answer):
    """An answer without the line a reader typed under it: `$\\underline{S(R)}$` is the formula `$S(R)$`, underlined on
    the paper for emphasis.  (The first reader of H90 typed one hidden control so; the key has no line.)"""
    prev = None
    while prev != answer:
        prev, answer = answer, UNDER.sub(r"\1", answer)
    return answer


def read_answers(path, names):
    import loop_marks as LM
    return LM.read_answers(path, names)


def wide_ink(pname):
    import cv2
    import numpy as np
    from ink import darkness, ink_mask
    img, _ = wide_page(pname)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink_mask(darkness(np.asarray(img))), connectivity=8)
    return lab, st


def judge_all(dest):
    """(host places, {reader: answers}, score) with every decision made; nothing printed."""
    import loop_marks as LM
    host = json.load(open(f"{dest}/host-only.json", encoding="utf-8")); places = [x for x in host["places"] if "skipped" not in x]
    names = {x["name"] for x in places}
    readers = sorted(n for n in os.listdir(dest) if os.path.isdir(f"{dest}/{n}") and os.path.exists(f"{dest}/{n}/answers.tsv"))
    ans = {n: read_answers(f"{dest}/{n}/answers.tsv", names) for n in readers}
    score = dict(readers={}, asked=[])
    for n in readers:
        ctl = [x for x in places if x["kind"] == "control"]
        right = {x["name"] for x in ctl if x["name"] in ans[n] and LM.norm(plain(ans[n][x["name"]][0])) == LM.norm(x["key"])}
        pl = [x for x in ctl if x.get("planted")]
        kinds = collections.Counter(("nothing" if LM.norm(v[0]) == "nothing" else "cannot read" if LM.norm(v[0]) == "cannot read" else "typed") for v in ans[n].values())
        score["readers"][n] = dict(model=MODELS.get(n, n), answers=len(ans[n]), of=len(places), formula_controls=len(ctl) - len(pl),
                                   formula_controls_right=sum(x["name"] in right for x in ctl if not x.get("planted")),
                                   planted_controls=len(pl), planted_controls_right=sum(x["name"] in right for x in pl),
                                   controls_missed=sorted(x["name"] for x in ctl if x["name"] not in right), **{k: kinds.get(k, 0) for k in ("typed", "nothing", "cannot read")})
    return places, ans, readers, score


def cmd_score(a):
    import loop_marks as LM
    places, ans, readers, score = judge_all(a.dest)
    lists = load_lists(json.load(open(f"{a.dest}/host-only.json", encoding="utf-8"))["lists"])
    for n in readers:
        v = score["readers"][n]
        print(f"{n}: answers {v['answers']} of {v['of']}; formula taken out, typed as it stood: {v['formula_controls_right']} of {v['formula_controls']}; "
              f"mark where nothing stands, answered nothing: {v['planted_controls_right']} of {v['planted_controls']}; typed {v['typed']}, nothing {v['nothing']}, cannot read {v['cannot read']}")
    passed = lambda v: v["formula_controls_right"] >= a.min_controls and v["planted_controls_right"] >= a.min_planted
    counting = [n for n in readers if passed(score["readers"][n])]
    print("counting readers:", ", ".join(counting) or "none")
    tally = collections.Counter(); inks = {}
    for x in places:
        if x["kind"] != "asked":
            continue
        got = {n: ans[n].get(x["name"], ("", "", "")) for n in readers}
        spots = [LM.place_of(v[2]) for v in got.values()]
        if len(spots) == 2 and None not in spots and x["pname"] not in inks:
            inks.clear(); inks[x["pname"]] = wide_ink(x["pname"])
        sp = LM.same_place(spots[0], spots[1], inks.get(x["pname"])) if len(spots) == 2 else None
        dec, printed, why = LM.decide2({n: plain(v[0]) for n, v in got.items()}, None, None, [tuple(s) for s in x.get("near", [])], counting, same_ink=sp)
        if dec == "printed as doubtful":                       # as the first counting reader typed it, a line under it included
            printed = f"[{got[sorted(counting)[0]][0].strip()}?]"
        group = "held-back block" if x["page"] in HELD else "other page"
        score["asked"].append(dict(name=x["name"], page=x["page"], pname=x["pname"], row=x["row"], k=x["k"], i=x["i"], ord=ordinal(lists[x["pname"]]["tokens"], x["pname"], x["i"]),
                                   group=group, same_place=sp, decision=dec, printed=printed, why=why,
                                   answers={n: dict(answer=v[0], certainty=v[1], note=v[2]) for n, v in got.items()}))
        tally[(group, dec)] += 1; tally[("all", dec)] += 1; tally[("all", "same place: " + str(sp))] += 1
    json.dump(score, open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("asked marks:", sum(x["kind"] == "asked" for x in places))
    for k, v in sorted(tally.items()):
        print(f"  {k[0]}: {k[1]}: {v}")
    if a.controls:
        for x in places:
            if x["kind"] == "control":
                print(f"  {x['name']} ({'mark where nothing stands' if x.get('planted') else 'formula taken out'}) key {x['key']} | " +
                      " | ".join(f"{n}: {ans[n].get(x['name'], ('-', '', ''))[0]} ({ans[n].get(x['name'], ('', '-', ''))[1]})" for n in readers))


BLOCKS = (12, 13, 14, 16, 20, 21, 73, 78, 81, 84, 90, 91, 101, 104, 105)      # the blocks with a held-back transcription
BY = "two blind readers"


def ordinal(tokens, pname, i):
    """Which unread mark of its row a token is (from 1), counted on the page's own unstruck tokens."""
    return sum(1 for j, t in enumerate(tokens[:i + 1]) if is_mark(t) and not t["struck"] and (t.get("pg") or pname) == pname and t["row"] == tokens[i]["row"])


def typed_of(printed):
    """`[$…$?]` as the rule prints it -> `$…$`."""
    m = re.fullmatch(r"\[(.*)\?\]", (printed or "").strip())
    return (m.group(1) if m else printed or "").strip()


def apply_outcome(tokens, pname, marks, by=BY):
    """A page's token list with the outcome at its marks: a mark printed as doubtful becomes the typed formula with
    certainty 70 (the edition prints `[$…$ ?]`), a mark taken out goes.  A mark is found by its row and its number
    among the row's unread marks, not by its place in the list.  -> (tokens, the marks that were found)."""
    out = [dict(t) for t in tokens]; drop = set(); done = []
    for x in marks:
        if x["pname"] != pname or x["decision"] not in ("printed as doubtful", "taken out"):
            continue
        idx = [i for i, t in enumerate(out) if is_mark(t) and not t["struck"] and (t.get("pg") or pname) == pname and t["row"] == x["row"] and i not in drop]
        cand = [i for i in idx if ordinal(tokens, pname, i) == x["ord"]]
        if len(cand) != 1:
            continue
        t = out[cand[0]]
        if x["decision"] == "taken out":
            t["text"] = t["text"].replace(MARK, "")
            if not t["text"].strip():
                drop.add(cand[0])
        else:
            t["text"] = t["text"].replace(MARK, typed_of(x["printed"])); t["cert"] = 70
        t["mark_read"] = dict(decision=x["decision"], name=x["name"], by=by); done.append(x["name"])
    return [t for i, t in enumerate(out) if i not in drop], done


def cmd_check(a):
    """check DEST: evaluator.  Opens the transcription; prints sums over the held-back blocks and nothing else."""
    sys.path.insert(0, f"{HERE}/scripts/ms1927")
    import collate as C
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    lists = load_lists(host["lists"]); marks = score["asked"]
    C.setup(f"{HERE}/data/ms1927/N79", f"{HERE}/annotations/ms1927/collation/edition_map.json", key=True)
    T = collections.Counter(); applied = 0
    for b in BLOCKS:
        if b not in C.a.nums or str(b) not in C.a.fkey:
            continue
        pg = C.block_pages(b); read = {n for n in pg if n in lists}
        if not read:
            continue
        A0 = {n: (lists[n]["tokens"] if n in lists else []) for n in pg}; A1 = {}
        for n in pg:
            A1[n], done = apply_outcome(A0[n], n, marks) if n in lists else ([], []); applied += len(done)
        f0, f1 = C.formulas(b, A0, read)[0], C.formulas(b, A1, read)[0]
        T["blocks"] += 1; T["pages"] += len(read)
        for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols"):
            T[f"{k} before"] += f0.get(k, 0); T[f"{k} after"] += f1.get(k, 0)
    on = [x for x in marks if x["group"] == "held-back block"]
    print(f"held-back blocks with pages of the edition: {T['blocks']} ({T['pages']} pages); marks on them: {len(on)}, of them changed by the outcome: {applied}")
    for k in ("n", "exact", "off", "unread", "extra", "wrong", "symbols"):
        print(f"  formulas, {k}: {T[k + ' before']} -> {T[k + ' after']}")
    ok = T["exact after"] >= T["exact before"] and (T["off after"] + T["extra after"]) - (T["off before"] + T["extra before"]) <= T["exact after"] - T["exact before"]
    print("rule (exact does not fall; wrong formulas and formulas read where the draft has none rise by no more than exact rises):", "met" if ok else "NOT met")
    json.dump(dict(T, rule_met=ok, marks_on_held_back_pages=len(on), changed=applied), open(f"{a.dest}/check.json", "w", encoding="utf-8"), indent=1)


def cmd_apply(a):
    out = json.load(open(a.outcome, encoding="utf-8")); n = 0
    for d in a.lists:
        for f in sorted(glob.glob(f"{d}/*.json")):
            A = json.load(open(f, encoding="utf-8")); pname = os.path.basename(f)[:-5]
            mine = [x for x in out["marks"] if x["pname"] == pname]
            if not mine or "tokens" not in A:
                continue
            A["tokens"], done = apply_outcome(A["tokens"], pname, mine, by=a.by)
            A["marks_read"] = dict(by=a.by, readers=out["readers"], argument_readers=out.get("argument_readers"),
                                   marks=[{k: x.get(k) for k in ("name", "row", "ord", "decision", "printed", "why", "answers", "argument")} | dict(found=x["name"] in done) for x in mine])
            json.dump(A, open(f, "w", encoding="utf-8"), ensure_ascii=False); n += len(done)
    print(f"{n} marks changed in the lists ({sum(x['decision'] in ('printed as doubtful', 'taken out') for x in out['marks'])} to change)")


def marks_section(A):
    """The section of a page file on its formula marks that went before readers (cmd_edition of collate.py): two
    readers of the ink alone and, where the outcome has one, a reader of the argument alone."""
    R = A.get("marks_read")
    if not R:
        return []
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    rd = R["readers"]; names = sorted(rd); ar = R.get("argument_readers") or {}; an = sorted(ar); M = lambda n: MODELS.get(n, n)
    rows = ["| row | outcome | printed | " + " | ".join(f"{M(n)}, from the ink" for n in names) + "".join(f" | {M(n)}, from the argument" for n in an) + " | why |",
            "|---|---|---|" + "---|" * (len(names) + len(an)) + "---|"]
    for x in R["marks"]:
        arg = "".join(f" | {cell((x.get('argument') or {}).get(n, {}).get('answer', ''))} ({(x.get('argument') or {}).get(n, {}).get('certainty', '')})" for n in an)
        rows.append(f"| l{x['row']:02d} | {x['decision']} | {cell(x['printed']) if x['printed'] else ''} | " +
                    " | ".join(f"{cell(x['answers'][n]['answer'])} ({x['answers'][n]['certainty']})" for n in names) + arg + f" | {cell(x['why'])} |")
    c = collections.Counter(x["decision"] for x in R["marks"])
    here = (f"On this page: {c.get('printed as doubtful', 0)} printed as doubtful, {c.get('taken out', 0)} taken out, "
            f"{sum(v for k, v in c.items() if k not in ('printed as doubtful', 'taken out'))} left.  ")
    ink = "; ".join(f"{M(n)} {rd[n]['formula_controls_right']} of {rd[n]['formula_controls']} formulas taken out typed as they stood, "
                    f"{rd[n]['planted_controls_right']} of {rd[n]['planted_controls']} marks set between words answered `nothing`" for n in names)
    if not an:
        return ["## Formula marks before two blind readers", "",
                f"The formula marks that the collation left on this page went before two readers ({', '.join(M(n) for n in names)}), each alone, with the row, "
                "the typed rows above and below and the photograph of the row from the page built wider, and no argument (`scripts/ms1927/marks.py`, notebook H90).  "
                "A mark is printed as a doubtful formula if both typed the same at the same place, taken out if both found only shorthand there, and left otherwise.  "
                + here + "Hidden controls of the round: " + ink + ".", ""] + rows + [""]
    arg = "; ".join(f"{M(n)} named a formula at {ar[n]['committed']} of {ar[n]['formula_controls']} formulas taken out, the one that stood there at {ar[n]['committed_right']}, "
                    f"and no formula at {ar[n]['planted_no_formula']} of {ar[n]['planted']} places set between words" for n in an)
    return ["## Formula marks before two readers of the ink and a reader of the argument", "",
            f"The formula marks that the collation left on this page went before two readers ({', '.join(M(n) for n in names)}), each alone, with the row, the typed rows "
            "above and below and the photograph of the row, and no argument (`scripts/ms1927/marks.py`, notebook H90); and, apart from them, before a reader "
            f"({', '.join(M(n) for n in an)}) who had the typed pages and no photograph and was asked what the sentence and the argument fix at the place "
            "(`scripts/ms1927/marks_argument.py`, notebook H91).  **A mark is printed as a doubtful formula only where both readers of the ink typed the same at the same "
            "place and the reader of the argument named that formula; it is taken out only where all three found nothing there; otherwise it stays.**  What the readers "
            "typed at a mark that stays is listed here as candidates and is no part of the text.  " + here +
            "Hidden controls, from the ink: " + ink + ".  From the argument: " + arg + ".", ""] + rows + [""]


def cmd_outcome(a):
    score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    out = dict(readers={n: {k: v[k] for k in ("model", "formula_controls", "formula_controls_right", "planted_controls", "planted_controls_right")} for n, v in score["readers"].items()},
               marks=[{k: x[k] for k in ("name", "page", "pname", "row", "k", "ord", "decision", "printed", "why", "same_place", "answers")} for x in score["asked"]])
    json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{a.out}: {len(out['marks'])} marks;", dict(collections.Counter(x["decision"] for x in out["marks"])))


def cmd_publish(a):
    """publish DEST OUT: the round without its pictures: what was asked, the answers, the outcome, the sums of the check."""
    os.makedirs(a.out, exist_ok=True)
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    with open(f"{a.out}/places.tsv", "w", encoding="utf-8") as f:
        f.write("name\tpage\tphoto side\trow\tkind\tkey\tplace found by\n")
        for x in host["places"]:
            f.write("\t".join(str(v) for v in (x["name"], x["page"], x["pname"], x["row"], ("mark where nothing stands" if x.get("planted") else "formula taken out") if x["kind"] == "control" else "asked",
                                               x["key"] if x["kind"] == "control" else "-", x.get("how", "-"))) + "\n")
    readers = sorted(score["readers"])
    for n in readers:
        os.makedirs(f"{a.out}/{n}", exist_ok=True); shutil.copy(f"{a.dest}/{n}/answers.tsv", f"{a.out}/{n}/answers.tsv")
    shutil.copy(f"{a.dest}/{readers[0]}/rows.md", f"{a.out}/rows.md"); shutil.copy(f"{a.dest}/{readers[0]}/TASK.md", f"{a.out}/TASK.md")
    out = dict(applied_to_the_edition=bool(a.applied), readers=score["readers"],
               marks=[{k: x[k] for k in ("name", "page", "pname", "row", "k", "ord", "decision", "printed", "why", "same_place", "answers")} for x in score["asked"]])
    json.dump(out, open(f"{a.out}/outcome.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if os.path.exists(f"{a.dest}/check.json"):
        shutil.copy(f"{a.dest}/check.json", f"{a.out}/check.json")
    print(f"{a.out}: {len(host['places'])} places, {len(readers)} readers, {len(out['marks'])} marks;", dict(collections.Counter(x["decision"] for x in out["marks"])), "| no pictures")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("lists"); p.add_argument("dest"); p.add_argument("--controls", type=int, default=8); p.add_argument("--planted", type=int, default=6)
    p.add_argument("--seed", type=int, default=90); p.add_argument("--readers", default="opus,sonnet"); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--controls", action="store_true"); p.add_argument("--min-controls", type=int, default=6)
    p.add_argument("--min-planted", type=int, default=5); p.set_defaults(f=cmd_score)
    p = sub.add_parser("outcome"); p.add_argument("dest"); p.add_argument("out"); p.set_defaults(f=cmd_outcome)
    p = sub.add_parser("check"); p.add_argument("dest"); p.set_defaults(f=cmd_check)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("out"); p.add_argument("--applied", action="store_true"); p.set_defaults(f=cmd_publish)
    p = sub.add_parser("apply"); p.add_argument("outcome"); p.add_argument("lists", nargs="+"); p.add_argument("--by", default=BY); p.set_defaults(f=cmd_apply)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
