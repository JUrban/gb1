#!/usr/bin/env python
"""The scholar loop: one reader per unit of consecutive pages works out what the pages say and prove, and goes
round between that understanding and the ink (brief: config/scholar_loop.md).

    scholar_loop.py packets OUT --run RUN --map MAP --lists DIR[,DIR] --units "1,2,3;4,5,6" --title "…" [--prefix u]
        the units' folders OUT/readers/uNN (TASK.md, whole.md, pageNNN/text.md, photographs, notation, gallery),
        OUT/base/NAME.json (the token lists as issued) and OUT/ids/NAME.json (token name -> place in the list)
    scholar_loop.py folds OUT --units "8,9;41,42"
        the same for pages of the 1929/30 manuscript as the chain read them blind (cross-validation folds 1, 2)
    scholar_loop.py collect OUT [--min 60]
        what came back: per unit pages done, tokens taken to the ink, keep / change / open, rounds, direction;
        OUT/applied/NAME.json = the lists with the changes at or above the certainty
    scholar_loop.py score1927 OUT (--blocks 1,2,3 [--run RUN --map MAP] | --plan PLAN.json) [--min 60] [--each] [--quiet]
        blocks of the 1927 working transcription: word differences and formulas before and after; --each also
        applies every change alone (development blocks only); --quiet prints sums over the blocks only
    scholar_loop.py scorefolds OUT [--min 60] [--each]
        the fold pages against the 1929/30 transcription (scored rows)

`--lists` folders hold NAME.json with {"tokens": [{row, k, text, struck, pg?}, …]} as `collate.py apply` writes
them.  Nothing but `score1927` and `scorefolds` opens a transcription.
"""
from __future__ import annotations

import argparse, collections, difflib, glob, json, os, random, re, shutil, subprocess, sys, types, zlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE, os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts", "ms1934")]
PUNCT = ".,;:!?)“\""
GALLERY = os.path.join(HERE, "data/ms1927/gallery")


# ---------------------------------------------------------------- the page as the reader sees it

def name_tokens(name, tokens):
    """{token name 'r07.4': index in the list} for the tokens of this page that are not struck, numbered per row
    in the order of the list."""
    ids = {}; n = collections.Counter()
    for i, t in enumerate(tokens):
        if t.get("struck") or (t.get("pg") or name) != name:
            continue
        n[t["row"]] += 1; ids[f"r{t['row']:02d}.{n[t['row']]}"] = i
    return ids


def page_text(num, name, tokens, mark, number_of):
    """text.md: the rows in the order of the running text, tokens named, struck words shown, doubts marked."""
    ids = {i: k for k, i in name_tokens(name, tokens).items()}
    out = [f"# Page {num}, as the chain reads it", ""]; cur = None; line = []

    def flush():
        if cur is not None and line:
            pg, row = cur
            out.append((f"r{row:02d} | " if pg == name else f"(page {number_of.get(pg, pg)}, r{row:02d}) | ") + " ".join(line))
    for i, t in enumerate(tokens):
        key = (t.get("pg") or name, t["row"])
        if key != cur:
            flush(); cur = key; line = []
        own = key[0] == name
        if t.get("struck"):
            line.append(f"~~{t['text']}~~")
        elif own:
            line.append(f"{ids[i].split('.')[1]}:{mark(t, name)}")
        else:
            line.append(t["text"])
    flush()
    return "\n".join(out) + "\n"


def plain(tokens, name=None):
    """The running text without the struck words, a line per row."""
    out = []; cur = None
    for t in tokens:
        if t.get("struck"):
            continue
        key = (t.get("pg") or name, t["row"])
        if key != cur:
            out.append([]); cur = key
        out[-1].append(t["text"])
    return "\n".join(" ".join(l) for l in out)


def copy_images(src, dst):
    for f in sorted(os.listdir(src)):
        if f == "overview.jpg" or f.startswith("sheet_"):
            shutil.copyfile(f"{src}/{f}", f"{dst}/{f}")
    if os.path.isdir(f"{src}/rows") and not os.path.exists(f"{dst}/rows"):
        shutil.copytree(f"{src}/rows", f"{dst}/rows", copy_function=shutil.copyfile)


def furnish(rd, title, whole, gallery=GALLERY, sigla=None):
    shutil.copyfile(f"{HERE}/config/scholar_loop.md", f"{rd}/TASK.md")
    open(f"{rd}/title.md", "w", encoding="utf-8").write(title + "\n")
    open(f"{rd}/whole.md", "w", encoding="utf-8").write(whole)
    os.makedirs(f"{rd}/notation", exist_ok=True)
    for f in ("notation_1.png", "notation_2.png", "notation.md"):
        shutil.copyfile(f"{HERE}/config/notation/{f}", f"{rd}/notation/{f}")
    if not os.path.exists(f"{rd}/gallery"):
        shutil.copytree(gallery, f"{rd}/gallery", copy_function=shutil.copyfile)
    if sigla and os.path.exists(sigla):
        shutil.copyfile(sigla, f"{rd}/sigla.png")


def cmd_packets(a):
    import collate as C
    import scholar_pages as SP
    mapping = C.page_numbers(a.map); names = [m["name"] for m in json.load(open(f"{a.run}/pages.json"))]
    lists = {}
    for d in a.lists.split(","):
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                lists[f[:-5]] = json.load(open(f"{d}/{f}", encoding="utf-8"))["tokens"]
    by_number = collections.defaultdict(list)
    for n in names:
        if n in lists and mapping.get(n) is not None:
            by_number[mapping[n]].append(n)
    number_of = {n: k for k, ns in by_number.items() for n in ns}
    units = [[int(x) for x in g.split(",")] for g in a.units.split(";")]
    cls = SP.marker(a.run); mark = lambda t, name: SP.shown(t, cls(t, name))
    whole = [f"# {a.title}: the whole text as the chain reads it now (context; it has the same errors as your pages)", ""]
    for num in sorted(by_number):
        for n in by_number[num]:
            whole += [f"## Page {num}" + ("" if len(by_number[num]) == 1 else f" ({n[-1]})"), "", plain(lists[n], n), ""]
    whole = open(a.whole, encoding="utf-8").read() if a.whole else "\n".join(whole) + "\n"
    img = f"{a.out}/img"; want = sorted({p for u in units for p in u})
    have = set(os.listdir(img)) if os.path.isdir(img) else set()
    todo = [p for p in want if not any(h.startswith(f"page{p:03d}") for h in have)]
    if todo:
        C.packet(types.SimpleNamespace(run=a.run, out=img, numbers=",".join(map(str, todo)), names=None, editor=None, editor_rows=None,
                                       map=a.map, gallery=a.gallery, notation=None))
    for sub in ("base", "ids"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    ixf = f"{a.out}/readers/index.json"; index = json.load(open(ixf)) if os.path.exists(ixf) else []
    for i, pages in enumerate(units, a.first):
        reader = f"{a.prefix}{i:02d}"; rd = f"{a.out}/readers/{reader}"; assert not os.path.exists(rd), f"{rd} is there already"
        os.makedirs(rd); pids = []; nt = nf = 0
        for num in pages:
            for n in by_number[num]:
                pid = f"page{num:03d}" + ("" if len(by_number[num]) == 1 else "_" + n[-1]); d = f"{rd}/{pid}"; os.makedirs(d)
                json.dump(lists[n], open(f"{a.out}/base/{n}.json", "w", encoding="utf-8"), ensure_ascii=False)
                ids = name_tokens(n, lists[n]); json.dump(ids, open(f"{a.out}/ids/{n}.json", "w"))
                open(f"{d}/text.md", "w", encoding="utf-8").write(page_text(num, n, lists[n], mark, number_of))
                copy_images(f"{img}/{pid}", d); pids.append(dict(pid=pid, name=n, number=num))
                nt += len(ids); nf += sum(("$" in lists[n][j]["text"] or "¤" in lists[n][j]["text"]) for j in ids.values())
        furnish(rd, a.title, whole, a.gallery, f"{img}/sigla.png")
        index.append(dict(reader=reader, pages=pids, run=a.run, map=a.map, title=a.title, kind="lists"))
        print(f"{reader}: pages {pages} | tokens {nt}, of them formulas {nf}")
    json.dump(index, open(ixf, "w"), indent=1, ensure_ascii=False)


def cmd_folds(a):
    """Pages of the 1929/30 manuscript as the chain read them blind; context = the other blind readings only."""
    from PIL import Image, ImageDraw, ImageFont
    import scholar_words as SW
    units = [[int(x) for x in g.split(",")] for g in a.units.split(";")]
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    blind = [p for p in range(1, 126) if SW.fold_of(p) in (0, 1, 2) and p not in SW.TEST]

    def tokens_of(p):
        toks = []
        for r in SW.page_reading(p):
            for k, (t, pr) in enumerate(zip(r["toks"], r["ps"]), 1):
                toks.append(dict(row=r["row"], k=k, text=t, struck=False, p=pr))
        return toks
    shown = lambda t, name: SW.shown(t["text"], t.get("p", 1.0))
    whole = ["# Bernays, Mathematische Logik, lecture manuscript 1929/30: the pages that the chain has read, as it reads them "
             "(context; the same kind of errors as on your pages; formulas are `¤` throughout: nobody has typed them; pages that are missing here have not been read)", ""]
    for p in blind:
        whole += [f"## Page {p}", "", plain(tokens_of(p), p), ""]
    whole = "\n".join(whole) + "\n"
    for sub in ("base", "ids"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    ixf = f"{a.out}/readers/index.json"; index = json.load(open(ixf)) if os.path.exists(ixf) else []
    for i, pages in enumerate(units, a.first):
        fold = {SW.fold_of(p) for p in pages}; assert len(fold) == 1 and fold <= {1, 2}, "one fold per unit, folds 1 and 2 (their galleries exist)"
        fold = fold.pop(); gal = f"{HERE}/data/scholar/W1/gallery_f{fold}"
        reader = f"{a.prefix}{i:02d}"; rd = f"{a.out}/readers/{reader}"; assert not os.path.exists(rd), f"{rd} is there already"
        os.makedirs(rd); pids = []; nt = 0
        for p in pages:
            assert p not in SW.TEST
            name = f"p{p:03d}"; pid = f"page{p:03d}"; d = f"{rd}/{pid}"; os.makedirs(f"{d}/rows"); T = tokens_of(p)
            json.dump(T, open(f"{a.out}/base/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
            ids = name_tokens(name, T); json.dump(ids, open(f"{a.out}/ids/{name}.json", "w")); nt += len(ids)
            text = page_text(p, name, T, shown, {})
            empty = [r["row"] for r in SW.page_reading(p) if not r["toks"] and r["crop"]]
            if empty:
                text += "\nRows with ink and no reading: " + ", ".join(f"r{r:02d}" for r in empty) + "\n"
            open(f"{d}/text.md", "w", encoding="utf-8").write(text)
            boxes = {int(l["line"]): l["bbox"] for l in json.load(open(f"{HERE}/data/lines/p{p:03d}.json"))["lines"] if l.get("bbox")}
            im = Image.open(f"{HERE}/data/pages/p{p:03d}.png").convert("L"); dr = ImageDraw.Draw(im)
            for r, (x0, y0, x1, y1) in boxes.items():
                dr.rectangle((x0, y0, x1, y1), outline=110, width=2); dr.text((max(0, x0 - 60), y0 + 4), f"r{r:02d}", fill=0, font=font)
            s = 1400 / im.width; im.resize((1400, round(im.height * s)), Image.LANCZOS).save(f"{d}/overview.jpg", quality=86)
            for r in SW.page_reading(p):
                if r["crop"]:
                    shutil.copyfile(f"{HERE}/data/linecrops/p{p:03d}/l{r['row']:02d}.jpg", f"{d}/rows/r{r['row']:02d}_a.jpg")
            pids.append(dict(pid=pid, name=name, number=p))
        furnish(rd, "Paul Bernays, Mathematische Logik, lecture manuscript, Göttingen, winter semester 1929/30 (ETH Hs 973:212)", whole, gal)
        open(f"{rd}/NOTE.md", "w", encoding="utf-8").write(
            "In this folder the formulas have not been typed by anybody: every formula is `¤` in the text.  Read in the ink the formulas "
            "your argument needs and give them in `changes.tsv` like any other token.  There is no `sheet_…` image and no `sigla.png`; "
            "each row is one image `rows/rNN_a.jpg`.\n")
        index.append(dict(reader=reader, pages=pids, kind="folds", fold=fold, title="1929/30"))
        print(f"{reader}: pages {pages} (fold {fold}) | tokens {nt}")
    json.dump(index, open(ixf, "w"), indent=1, ensure_ascii=False)


def cmd_gallery(a):
    """Cuttings of words from the manuscript itself: words the recogniser placed in the row (its spans) that no later
    reader changed and that the chain marks as sure (class H).  OUT/index.json: spelling -> files NAME__rRR_wKK.png,
    NAME the photograph, so that a page's own cuttings can be kept away from its reader.  Several runs: a photograph
    is taken from the first run that has it.  Per spelling at most --per cuttings, spread over the manuscript."""
    from PIL import Image
    import collate as C
    import pipeline
    from edition import machine
    from earlier_pages import marks_of
    core = CORE
    cand = collections.defaultdict(list); os.makedirs(a.out, exist_ok=True); n = 0; seen = set()
    for run, mp in zip(a.run.split(","), a.map.split(",")):
        mapping = C.page_numbers(mp); marks = marks_of(run, machine.calibration(pipeline.defaults()["calibration"]))
        only = set(a.only.split(",")) if a.only else None
        for m in json.load(open(f"{run}/pages.json")):
            name = m["name"]; num = mapping.get(name)
            if num is None or name in seen or (only and name not in only) or not os.path.exists(f"{run}/readings/{name}.json"):
                continue
            boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{run}/lines/{name}.json"))["lines"]}
            first = {l["line"]: l for l in json.load(open(f"{run}/readings/{name}.json", encoding="utf-8"))["lines"]}
            rows = marks(name)
            for row, ws in rows.items():
                l = first.get(row) or {}; sp = l.get("spans") or []
                if row not in boxes or not ws or len(sp) != len(ws) or not l.get("w"):
                    continue
                x0, y0, x1, y1 = boxes[row]; sc = (x1 - x0) / l["w"]
                for k, (w, s) in enumerate(zip(ws, sp), 1):
                    key = core(w["tok"])
                    if w.get("cls") != "H" or len(key) < 3 or core(s[0]) != key:
                        continue
                    cand[key].append((run, name, f"{name}__r{row:02d}_w{k:02d}.png", (int(x0 + s[1] * sc) - 14, y0 - 4, int(x0 + s[2] * sc) + 14, y1 + 4)))
                    seen.add(name)        # a later run supplies a photograph only if this one gave no cutting of it
    index = {}; todo = collections.defaultdict(list)
    for key, cs in cand.items():
        pick = cs if len(cs) <= a.per else [cs[(i * len(cs)) // a.per] for i in range(a.per)]
        index[key] = [c[2] for c in pick]
        for run, name, fn, box in pick:
            todo[(run, name)].append((fn, box))
    for (run, name), cs in todo.items():
        pg = Image.open(f"{run}/pages/{name}.png").convert("L")
        for fn, (bx0, by0, bx1, by1) in cs:
            pg.crop((max(0, bx0), max(0, by0), min(pg.width, bx1), min(pg.height, by1))).save(f"{a.out}/{fn}"); n += 1
    json.dump(index, open(f"{a.out}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"{a.out}: {n} cuttings of {len(index)} spellings from {len(seen)} photographs")


CORE = lambda w: re.sub(r"[^a-zäöüß]", "", w.lower())


def own_patterns(pages):
    """Patterns of the cutting files that come from these pages (number, photograph): by the photograph's name in the
    manuscript's own cuttings, by the page number in those of 1929/30."""
    return [rf"^{re.escape(name)}__r\d" for _, name in pages if name] + [rf"p0*{num}_[rl]\d" for num, _ in pages if num is not None]


def check_sheets(d, tokens, ids, galleries, number, W=1500, name=None):
    """d/check/rNN.png: the row, and under it for every word of the reading up to three cuttings of the same word
    from elsewhere (never from this page).  galleries = [(folder, index, mark)]."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    rows = collections.defaultdict(list)
    for tid, i in ids.items():
        r, j = tid[1:].split("."); rows[int(r)].append((int(j), tokens[i]["text"]))
    os.makedirs(f"{d}/check", exist_ok=True); n = with_ = 0; own = own_patterns([(number, name)])
    for r, ts in sorted(rows.items()):
        parts = sorted(f for f in os.listdir(f"{d}/rows") if re.fullmatch(rf"r{r:02d}_[ab]\.(png|jpg)", f))
        if not parts:
            continue
        ims = []
        for f in parts:
            im = Image.open(f"{d}/rows/{f}").convert("L"); s = min(2.0, W / im.width)
            ims.append(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS))
        groups = []
        for j, t in sorted(ts):
            key = CORE(re.sub(r"<[^>]+>", "", t))
            if t == MASK:
                label = f"{j}:{MASK}"; groups.append((label, [], int(font.getlength(label)) + 8)); continue
            if "$" in t or "¤" in t or len(key) < 3:
                continue
            cuts = []; star = ""
            for gdir, gix, mark in galleries:
                for f in gix.get(key, []):
                    if len(cuts) >= 3 or any(re.search(pat, f) for pat in own):
                        continue
                    c = Image.open(f"{gdir}/{f}").convert("L")
                    if sum(c.resize((8, 8)).getdata()) / 64 < 110:
                        c = ImageOps.invert(c)
                    cuts.append(c.resize((max(1, round(c.width * 84 / c.height)), 84), Image.LANCZOS)); star = star or mark
                if cuts:
                    break
            n += 1; with_ += bool(cuts)
            label = f"{j}:{key}{star}" + ("" if cuts else " –")
            groups.append((label, cuts, max(int(font.getlength(label)) + 8, sum(c.width + 6 for c in cuts))))
        lines = [[]]; x = 0
        for g in groups:
            if x + g[2] + 22 > W and lines[-1]:
                lines.append([]); x = 0
            lines[-1].append(g); x += g[2] + 22
        H = sum(im.height + 6 for im in ims) + 8 + 114 * len([l for l in lines if l])
        sheet = Image.new("L", (W, H), 255); dr = ImageDraw.Draw(sheet); y = 0
        for im in ims:
            sheet.paste(im, (0, y)); y += im.height + 6
        dr.line((0, y, W, y), fill=120, width=2); y += 8
        for l in lines:
            x = 0
            for label, cuts, w in l:
                dr.text((x, y), label, fill=0, font=font); cx = x
                for c in cuts:
                    sheet.paste(c, (cx, y + 26)); cx += c.width + 6
                x += w + 22
            y += 114
        sheet.save(f"{d}/check/r{r:02d}.png")
    return n, with_


def link_tree(src, dst, own=()):
    """The cuttings of SRC in DST, without those that come from the reader's own pages (patterns OWN); the index
    goes with them.  Returns the index and how many cuttings were left out."""
    os.makedirs(dst, exist_ok=True); out = 0
    index = json.load(open(f"{src}/index.json", encoding="utf-8")); keep = {}
    for key, fs in index.items():
        ok = [f for f in fs if not any(re.search(pat, f) for pat in own)]; out += len(fs) - len(ok)
        if ok:
            keep[key] = ok
    for f in {f for fs in keep.values() for f in fs}:
        try:
            os.link(f"{src}/{f}", f"{dst}/{f}")
        except OSError:
            shutil.copyfile(f"{src}/{f}", f"{dst}/{f}")
    json.dump(keep, open(f"{dst}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    return keep, out


MASK = "▢"


def mask_page(d, tokens, ids, every, offset, count):
    """Hide every EVERY-th word token of three letters and more in D/text.md.  Returns the hidden token names and
    the token list with the blanks (for the check sheets and the context); COUNT runs on over the unit."""
    order = sorted(ids, key=lambda k: (int(k[1:].split(".")[0]), int(k.split(".")[1]))); hidden = []
    for tid in order:
        t = tokens[ids[tid]]["text"]
        if "$" in t or "¤" in t or len(CORE(t)) < 3:
            continue
        count[0] += 1
        if count[0] % every == offset:
            hidden.append(tid)
    lines = open(f"{d}/text.md", encoding="utf-8").read().split("\n"); masked = [dict(t) for t in tokens]
    for tid in hidden:
        r, j = tid[1:].split("."); done = False
        for k, l in enumerate(lines):
            if l.startswith(f"r{int(r):02d} | "):
                new, n = re.subn(rf"(?<= ){j}:\S+", f"{j}:{MASK}", l, count=1)
                if n:
                    lines[k] = new; done = True; break
        assert done, (d, tid)
        masked[ids[tid]]["text"] = MASK
    open(f"{d}/text.md", "w", encoding="utf-8").write("\n".join(lines).replace("as the chain reads it", "as the chain reads it, every fourth word hidden"))
    return hidden, masked


def mask_whole(whole, pages):
    """The context file with the reader's own pages replaced by their text with the blanks.  A page's section is found
    by its text, not its number (the context may count the leaves differently)."""
    import difflib
    parts = re.split(r"(?m)^(## .*)$", whole); heads = parts[1::2]; bodies = parts[2::2]
    for label, tokens, masked in pages:
        want = plain(tokens, None).split()
        best = max(range(len(bodies)), key=lambda i: difflib.SequenceMatcher(None, want, bodies[i].split(), autojunk=False).ratio() if abs(len(bodies[i].split()) - len(want)) < 0.5 * len(want) + 20 else 0)
        r = difflib.SequenceMatcher(None, want, bodies[best].split(), autojunk=False).ratio()
        assert r > 0.6, (label, heads[best], r)
        bodies[best] = "\n\n" + plain(masked, None) + "\n\n"
    return parts[0] + "".join(h + b for h, b in zip(heads, bodies))


def question_sheet(path, unit, informed, weight):
    """QUESTIONS.md for a unit from the whole-lecture reader's questions.tsv (unit, page, place, question,
    candidates, reason, weight); numbers Qn are the line numbers of that file, the same in both arms."""
    out = ["# Questions for your pages", ""]; n = 0
    for k, l in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
        c = l.split("\t")
        if len(c) < 7 or c[0] != unit or not c[6].strip().isdigit() or int(c[6]) < weight:
            continue
        n += 1; out += [f"## Q{k} ({c[1]})", "", f"Place: {c[2]}", "", f"Question: {c[3]}", ""]
        if informed:
            out += [f"Readings the reader of the whole lecture thought of (no privilege; add your own): {c[4]}", "", f"Why it matters: {c[5]}", ""]
    return "\n".join(out) + "\n", n


def question_pages(c, informed):
    """The pages a line of questions.tsv names in the columns its reader is shown: page, place and question; in the
    informed arm also the candidates and the reason.  (Until 26 Dec 2026 both arms got the pages of all five
    columns: in H40 89 of the 93 pages put under other/ were named only in the two columns the plain arm does
    not see, so that arm was handed the comparison the questioner had in mind; the adviser's note 64.)"""
    return named_pages(" ".join(c[1:6] if informed else c[1:4]))


def named_pages(t):
    """Page numbers a question names: 'page 86', 'pages 016, 034 and 038', 'pp. 86–88', 'p55/p58', '120 r14'."""
    out = set()
    for m in re.finditer(r"(?i)\b(?:pages?|pp?\.?)\s*0*\d{1,3}(?:\s*(?:,|and|und|to|–|-|/)\s*(?:pp?\.?\s*)?0*\d{1,3})*", t):
        nums = [(x.start(), int(x.group(0))) for x in re.finditer(r"\d{1,3}", m.group(0))]
        for (i, x), (j, y) in zip(nums, nums[1:]):
            if re.search(r"–|-|\bto\b", m.group(0)[i:j]) and 0 < y - x <= 6:
                out.update(range(x, y + 1))
        out.update(x for _, x in nums)
    out.update(int(m.group(1)) for m in re.finditer(r"\b0*(\d{1,3})\s+r\d\d", t))
    return out


def _logic():
    """The small checker that the ledger readers get (config/scholar_tools/logic.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("scholar_logic", f"{HERE}/config/scholar_tools/logic.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


PLANT_TOK = re.compile(r"\\[A-Za-z]+|\\.|[A-Za-z]|.", re.S)


def plant_variants(tex):
    """Single-sign changes of a formula token that is a plain tautology, each of which is no tautology any more:
    [(kind, new token text)], kind letter (one letter for another of the formula), bar (a negation bar over one letter
    taken away or added) or sign (one connective for another).  Empty if the token is not such a tautology."""
    L = _logic(); g = L.from_tex(tex)
    if not g or "$" not in tex or len(L.atoms(g)) < 2 or sum(g.count(x) for x in ("->", "|", "&", "~")) < 2 or not L.taut(g):
        return []
    toks = PLANT_TOK.findall(tex); out = []
    fr = ("\\mathfrak", "\\frak")
    letters = sorted({t for i, t in enumerate(toks) if re.fullmatch(r"[A-Z]", t) and not (i >= 2 and toks[i - 2] in fr)})
    signs = {"\\to": ["\\lor"], "\\seq": ["\\lor"], "\\lor": ["\\&"], "\\vee": ["\\&"], "\\&": ["\\lor"]}

    def put(kind, i, j, new):
        t = "".join(toks[:i] + new + toks[j:]); h = L.from_tex(t)
        if h and h != g and not L.taut(h):
            out.append((kind, t))
    for i, t in enumerate(toks):
        if t in letters and not (i >= 2 and toks[i - 2] in fr):
            for o in letters:
                if o != t:
                    put("letter", i, i + 1, [o])
            if not (i >= 2 and toks[i - 1] == "{" and toks[i - 2] == "\\overline"):
                put("bar", i, i + 1, ["\\overline", "{", t, "}"])
        if t == "\\overline" and i + 3 < len(toks) and toks[i + 1] == "{" and toks[i + 3] == "}" and toks[i + 2] in letters:
            put("bar", i, i + 4, [toks[i + 2]])
        for o in signs.get(t, []):
            put("sign", i, i + 1, [o + " " if i + 1 < len(toks) and toks[i + 1].isalpha() else o])
    return out


def plant(a, reader, u, rd, rng, taken):
    """Puts up to a.plant one-sign errors into formulas of the reader's page texts (text.md and whole.md), the tokens
    that other rounds touched left alone; the record goes to OUT/plants/READER.json, outside the reader's folder."""
    cand = []
    for pg in u["pages"]:
        tokens = json.load(open(f"{a.out}/base/{pg['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{pg['name']}.json"))
        rowsof = collections.defaultdict(list)
        for k, i in ids.items():
            rowsof[tokens[i]["row"]].append((int(k.split(".")[1]), k, i))
        for k, i in ids.items():
            t = tokens[i]
            if t.get("struck") or "$" not in t["text"] or any((pg["name"], kk) in taken for _, kk, _ in rowsof[t["row"]]):
                continue
            vs = plant_variants(t["text"])
            if vs:
                cand.append((pg, k, i, t, vs, sorted(rowsof[t["row"]])))
    rng.shuffle(cand); done = []; rows_used = set()
    whole = open(f"{rd}/whole.md", encoding="utf-8").read() if os.path.exists(f"{rd}/whole.md") else None
    for pg, k, i, t, vs, row in cand:
        if len(done) >= a.plant or (pg["name"], t["row"]) in rows_used:
            continue
        kind = rng.choice(sorted({x for x, _ in vs})); new = rng.choice(sorted(y for x, y in vs if x == kind))
        f = f"{rd}/{pg['pid']}/text.md"; lines = open(f, encoding="utf-8").read().split("\n"); n = k.split(".")[1]
        pat = rf"(^|[ |]){n}:{re.escape(t['text'])}( |$)"
        hit = [j for j, ln in enumerate(lines) if re.match(rf"r{t['row']:02d} \|", ln) and re.search(pat, ln)]
        if len(hit) != 1:
            continue
        inwhole = False
        if whole is not None:                                    # a plant must show in the running text too, or it is not made
            texts = [json.load(open(f"{a.out}/base/{pg['name']}.json", encoding="utf-8"))[ii]["text"] for _, _, ii in row]
            old = " ".join(texts); neu = " ".join(new if ii == i else x for x, (_, _, ii) in zip(texts, row))
            sec = re.search(rf"(?ms)^## Page {pg['number']}\n.*?(?=^## Page |\Z)", whole)
            if not (sec and sec.group(0).count(old) == 1):
                continue
            whole = whole[:sec.start()] + sec.group(0).replace(old, neu, 1) + whole[sec.end():]; inwhole = True
        j = hit[0]; lines[j] = re.sub(pat, lambda m: f"{m.group(1)}{n}:{new}{m.group(2)}", lines[j], count=1)
        open(f, "w", encoding="utf-8").write("\n".join(lines))
        bare = t["text"].strip().strip(".,;:").strip("$").strip(); quoted = 0
        for sub in ("first", "lecture"):
            for dp, _, fs in os.walk(f"{rd}/{sub}"):
                quoted += sum(open(f"{dp}/{x}", encoding="utf-8", errors="replace").read().count(bare) for x in fs if x.endswith((".md", ".tsv")))
        done.append(dict(page=pg["name"], pid=pg["pid"], token=k, layer=t.get("layer"), kind=kind, original=t["text"], planted=new, whole=inwhole, quoted=quoted))
        rows_used.add((pg["name"], t["row"]))
    if whole is not None:
        open(f"{rd}/whole.md", "w", encoding="utf-8").write(whole)
    os.makedirs(f"{a.out}/plants", exist_ok=True); json.dump(done, open(f"{a.out}/plants/{reader}.json", "w"), indent=1, ensure_ascii=False)
    return done


def cmd_round2(a):
    """Folders for a further reading of units of OUT1: the pages as issued (not the first reader's working files),
    cuttings from the manuscript itself without those of the reader's own pages, check sheets.  Variants: referee and
    continue (with the first reader's results under first/), proof (check sheets only), repeat (the first brief
    again), masked (every fourth word hidden: --every, --offset), questions and questions_plain (the questions of the
    whole-lecture reader that concern the unit: --questions FILE, --weight)."""
    index1 = {u["reader"]: u for u in json.load(open(f"{a.out1}/readers/index.json"))}
    ixf = f"{a.out}/readers/index.json"; index = json.load(open(ixf)) if os.path.exists(ixf) else []
    for sub in ("base", "ids"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    v = a.variant; withfirst = v in ("referee", "continue", "questions", "ledger") and not a.bare
    brief = dict(proof="scholar_loop_proof.md", repeat="scholar_loop.md", masked="scholar_loop_masked.md", questions="scholar_loop_questions.md",
                 questions_plain="scholar_loop_questions.md", ledger="scholar_ledger.md").get(v, "scholar_loop_round2.md")
    wanted = a.units.split(",")
    if a.units == "all" and a.questions:
        wanted = sorted({c[0] for c in (l.split("\t") for l in open(a.questions, encoding="utf-8").read().split("\n"))
                         if len(c) >= 7 and c[6].strip().isdigit() and int(c[6]) >= a.weight and c[0] in index1})
    for reader in wanted:
        u = index1[reader]; src = f"{a.out1}/readers/{reader}"; rd = f"{a.out}/readers/{reader}"
        assert not os.path.exists(rd), f"{rd} is there already"; os.makedirs(rd)
        extra = []
        if v.startswith("questions") and a.others:
            # pages outside the unit that its questions name: text, overview and rows, under other/
            where = {}; mine = {pg["number"] for pg in u["pages"]}; cnt = collections.Counter()
            for o in a.others.split(","):
                for uu in json.load(open(f"{o}/readers/index.json")):
                    for pg in uu["pages"]:
                        where.setdefault(pg["number"], (f"{o}/readers/{uu['reader']}", pg))
            for c in (l.split("\t") for l in open(a.questions, encoding="utf-8").read().split("\n")):
                if len(c) >= 7 and c[0] == reader and c[6].strip().isdigit() and int(c[6]) >= a.weight:
                    cnt.update(n_ for n_ in question_pages(c, v == "questions") if n_ in where and n_ not in mine)
            extra = [where[n_] for n_, _ in cnt.most_common(a.extra)]
        own = own_patterns([(pg["number"], pg["name"]) for pg in u["pages"]] + [(pg["number"], pg["name"]) for _, pg in extra])
        gal = a.gallery or f"{src}/gallery"; gix, left = link_tree(gal, f"{rd}/gallery", own); gals = [(f"{rd}/gallery", gix, "")]
        for osrc, pg in extra:
            d = f"{rd}/other/{pg['pid']}"; os.makedirs(f"{d}/rows")
            for f in ("text.md", "overview.jpg"):
                if os.path.exists(f"{osrc}/{pg['pid']}/{f}"):
                    shutil.copyfile(f"{osrc}/{pg['pid']}/{f}", f"{d}/{f}")
            for f in sorted(os.listdir(f"{osrc}/{pg['pid']}/rows")):
                if re.fullmatch(r"r\d+_[ab]\.(png|jpg)", f):
                    shutil.copyfile(f"{osrc}/{pg['pid']}/rows/{f}", f"{d}/rows/{f}")
        if a.note:
            shutil.copyfile(a.note, f"{rd}/NOTE.md")
        if a.gallery2:
            gix2, _ = link_tree(a.gallery2, f"{rd}/gallery2"); gals.append((f"{rd}/gallery2", gix2, "*"))
        for f in ("title.md", "NOTE.md", "sigla.png") + (() if v == "proof" else ("whole.md",)):
            if os.path.exists(f"{src}/{f}"):
                shutil.copyfile(f"{src}/{f}", f"{rd}/{f}")
        shutil.copytree(f"{src}/notation", f"{rd}/notation", copy_function=shutil.copyfile)
        task = open(f"{HERE}/config/{brief}", encoding="utf-8").read()
        if v.startswith("questions"):
            task = re.sub(r"(?s)<!--informed-->(.*?)<!--/informed-->\n?", (lambda m: m.group(1)) if v == "questions" else "", task)
            task = re.sub(r"(?s)<!--plain-->(.*?)<!--/plain-->\n?", (lambda m: m.group(1)) if v == "questions_plain" else "", task)
            qs, nq = question_sheet(a.questions, reader, v == "questions", a.weight)
            if extra:
                qs = qs.replace("\n", "\n\nPages outside your unit that the questions name, for comparison (text, overview, rows): "
                                + ", ".join(f"`other/{pg['pid']}/`" for _, pg in extra) + ".\n", 1)
            open(f"{rd}/QUESTIONS.md", "w", encoding="utf-8").write(qs)
        open(f"{rd}/TASK.md", "w", encoding="utf-8").write(task)
        os.makedirs(f"{rd}/tools"); shutil.copyfile(f"{HERE}/config/scholar_tools/compare.py", f"{rd}/tools/compare.py")
        if v == "ledger":
            # the computed ledger: the checker, and the whole-lecture reader's account and notation
            shutil.copyfile(f"{HERE}/config/scholar_tools/logic.py", f"{rd}/tools/logic.py"); os.makedirs(f"{rd}/checks")
            if not a.bare:
                os.makedirs(f"{rd}/lecture")
            for f, g in (("lecture_v2.md", "lecture.md"), ("lecture.md", "lecture.md"), ("notation.md", "notation.md")):
                if a.lecture and not a.bare and os.path.exists(f"{a.lecture}/{f}") and not os.path.exists(f"{rd}/lecture/{g}"):
                    shutil.copyfile(f"{a.lecture}/{f}", f"{rd}/lecture/{g}")
        if withfirst:
            os.makedirs(f"{rd}/first")
            for f in ("outline.md", "unit.md"):
                if os.path.exists(f"{src}/{f}"):
                    shutil.copyfile(f"{src}/{f}", f"{rd}/first/{f}")
        n = w = 0; count = [0]; hidden = {}; forwhole = []; taken = set(); nasked = nplant = 0
        for pg in u["pages"]:
            pid, name = pg["pid"], pg["name"]; d = f"{rd}/{pid}"; os.makedirs(f"{d}/rows")
            for f in sorted(os.listdir(f"{src}/{pid}")):
                if f in ("text.md", "overview.jpg") or re.fullmatch(r"sheet_\d+-\d+\.png", f):
                    shutil.copyfile(f"{src}/{pid}/{f}", f"{d}/{f}")
            for f in sorted(os.listdir(f"{src}/{pid}/rows")):
                if re.fullmatch(r"r\d+_[ab]\.(png|jpg)", f):
                    shutil.copyfile(f"{src}/{pid}/rows/{f}", f"{d}/rows/{f}")
            if withfirst:
                os.makedirs(f"{rd}/first/{pid}")
                for f in ("argument.md", "changes.tsv", "loop.tsv"):
                    if os.path.exists(f"{src}/{pid}/{f}"):
                        shutil.copyfile(f"{src}/{pid}/{f}", f"{rd}/first/{pid}/{f}")
            for sub in ("base", "ids"):
                shutil.copyfile(f"{a.out1}/{sub}/{name}.json", f"{a.out}/{sub}/{name}.json")
            tokens = json.load(open(f"{a.out}/base/{name}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{name}.json"))
            if v == "masked":
                hidden[name], shown = mask_page(d, tokens, ids, a.every, a.offset, count); forwhole.append((pid, tokens, shown)); tokens = shown
            if v not in ("repeat", "ledger"):
                x, y = check_sheets(d, tokens, ids, gals, pg["number"], name=name)
                n += x; w += y
            if v == "ledger":
                # the note under a row repeats the row in another spelling: not under a row with a formula
                lines = open(f"{d}/text.md", encoding="utf-8").read().split("\n")
                keep = [ln for j, ln in enumerate(lines) if not (ln.lstrip().startswith("note:") and j and re.match(r"r\d+ \|", lines[j - 1]) and "$" in lines[j - 1])]
                open(f"{d}/text.md", "w", encoding="utf-8").write("\n".join(keep))
                asked = {}
                for arm, o in enumerate((a.asked or "").split(",")):
                    if o and os.path.isdir(f"{o}/readers/{reader}/{pid}"):
                        for c in read_changes(f"{o}/readers/{reader}/{pid}"):
                            if "$" in c["new"] and c["verdict"] in ("change", "doubt", "open"):
                                asked.setdefault(c["id"] + ("+" if c["ins"] else ""), {})[arm] = (c["new"], c["cert"]); taken.add((name, c["id"]))
                if asked and not a.bare:
                    os.makedirs(f"{rd}/asked", exist_ok=True)
                    open(f"{rd}/asked/{pid}.tsv", "w", encoding="utf-8").write("".join(
                        f"{k}\t{x.get(0, ('-', ''))[0]}\t{x.get(0, ('', '-'))[1]}\t{x.get(1, ('-', ''))[0]}\t{x.get(1, ('', '-'))[1]}\n" for k, x in sorted(asked.items())))
                    nasked += len(asked)
                taken.update((name, c["id"]) for c in read_changes(f"{src}/{pid}") if c["verdict"] != "keep")
        if v == "ledger" and a.plant:
            nplant = len(plant(a, reader, u, rd, random.Random(f"{a.seed}:{reader}"), taken))
        if v == "ledger" and a.mask:
            nplant = len(mask_formulas(a, reader, u, rd, random.Random(f"{a.seed}:{reader}")))
        if v == "masked":
            os.makedirs(f"{a.out}/masked", exist_ok=True); json.dump(hidden, open(f"{a.out}/masked/{reader}.json", "w"), indent=0)
            open(f"{rd}/whole.md", "w", encoding="utf-8").write(mask_whole(open(f"{src}/whole.md", encoding="utf-8").read(), forwhole))
        index.append(dict(u, variant=v, first=a.out1))
        print(f"{reader} ({v}): {len(u['pages'])} pages, words on the check sheets {n}, with cuttings {w}, own cuttings left out {left}"
              + (f", hidden {sum(map(len, hidden.values()))}" if v == "masked" else "") + (f", questions {nq}, other pages {len(extra)}" if v.startswith("questions") else "")
              + (f", formulas asked about {nasked}, planted {nplant}" if v == "ledger" else ""))
    json.dump(index, open(ixf, "w"), indent=1, ensure_ascii=False)


def mask_formulas(a, reader, u, rd, rng):
    """Hides up to a.mask whole formulas of transcribed rows behind the mark of an unread formula, in the reader's
    page texts and in the running text (text.md and whole.md); one a row, five signs and more, none that the page
    text quotes outside its rows.  The record goes to OUT/masks/READER.json, outside the reader's folder."""
    from formulas import fnorm
    cand = []
    for pg in u["pages"]:
        tokens = json.load(open(f"{a.out}/base/{pg['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{pg['name']}.json"))
        rowsof = collections.defaultdict(list)
        for k, i in ids.items():
            rowsof[tokens[i]["row"]].append((int(k.split(".")[1]), k, i))
        text = open(f"{rd}/{pg['pid']}/text.md", encoding="utf-8").read()
        for k, i in ids.items():
            t = tokens[i]; m = re.fullmatch(r"\$([^$]+)\$([.,;:]?)", t["text"].strip())
            if t.get("struck") or t.get("layer") != "T" or not m or len(fnorm(m.group(1))) < 5:
                continue
            if any(m.group(1).strip() in ln for ln in text.split("\n") if not re.match(r"r\d+ ", ln)):
                continue
            cand.append((pg, k, i, t, "¤" + m.group(2), sorted(rowsof[t["row"]])))
    rng.shuffle(cand); done = []; rows_used = set()
    whole = open(f"{rd}/whole.md", encoding="utf-8").read() if os.path.exists(f"{rd}/whole.md") else None
    for pg, k, i, t, new, row in cand:
        if len(done) >= a.mask or any((pg["name"], r) in rows_used for r in (t["row"] - 1, t["row"], t["row"] + 1)):
            continue
        f = f"{rd}/{pg['pid']}/text.md"; lines = open(f, encoding="utf-8").read().split("\n"); n = k.split(".")[1]
        pat = rf"(^|[ |]){n}:{re.escape(t['text'])}( |$)"
        hit = [j for j, ln in enumerate(lines) if re.match(rf"r{t['row']:02d} ", ln) and re.search(pat, ln)]
        if len(hit) != 1:
            continue
        if whole is not None:                                    # hidden in the running text too, or not hidden at all
            texts = [json.load(open(f"{a.out}/base/{pg['name']}.json", encoding="utf-8"))[ii]["text"] for _, _, ii in row]
            old = " ".join(texts); neu = " ".join(new if ii == i else x for x, (_, _, ii) in zip(texts, row))
            sec = re.search(rf"(?ms)^## Page {pg['number']}\n.*?(?=^## Page |\Z)", whole)
            if not (sec and sec.group(0).count(old) == 1):
                continue
            whole = whole[:sec.start()] + sec.group(0).replace(old, neu, 1) + whole[sec.end():]
        j = hit[0]; lines[j] = re.sub(pat, lambda m: f"{m.group(1)}{n}:{new}{m.group(2)}", lines[j], count=1)
        open(f, "w", encoding="utf-8").write("\n".join(lines))
        done.append(dict(page=pg["name"], pid=pg["pid"], token=k, layer=t.get("layer"), original=t["text"], signs=len(fnorm(t["text"].strip().strip(".,;:").strip("$")))))
        rows_used.add((pg["name"], t["row"]))
    bare = lambda x: x["original"].strip().strip(".,;:").strip("$").strip()
    if whole is not None:
        open(f"{rd}/whole.md", "w", encoding="utf-8").write(whole)
    rest = (whole or "") + "".join(open(f"{rd}/{pg['pid']}/text.md", encoding="utf-8").read() for pg in u["pages"])
    for x in done:                                               # does the same formula still stand somewhere the reader can see?
        x["elsewhere"] = rest.count(bare(x))                     # as registered for H44: the bare string anywhere in the text
        x["elsewhere_as_a_formula"], x["elsewhere_inside_a_longer_formula"] = stands_elsewhere(x["original"], rest)
    os.makedirs(f"{a.out}/masks", exist_ok=True); json.dump(done, open(f"{a.out}/masks/{reader}.json", "w"), indent=1, ensure_ascii=False)
    return done


def stands_elsewhere(formula, text):
    """How often a formula stands in a text as a formula of its own, and how often inside a longer one: the
    formulas of the text are what stands between dollar signs, compared without blanks.  (A count of the bare
    string in the text counts a short formula wherever its letters occur.)"""
    b = re.sub(r"\s+", "", formula.strip().strip(".,;:").strip("$").strip())
    fs = [re.sub(r"\s+", "", m) for m in re.findall(r"\$([^$]+)\$", text)]
    return sum(f == b for f in fs), sum(b in f and f != b for f in fs) if b else 0


def cmd_maskfscore(a):
    """Hidden formulas (round2 --variant ledger --mask): what the reader of each folder wrote for the hidden token,
    against the formula of the transcription: the same sign for sign, the same truth function or valid together
    (where the checker can read both), another formula, nothing."""
    from formulas import fnorm, dist
    lg = _logic(); T = collections.Counter(); each = []
    for u, rd in units(a.out):
        r = u["reader"]; pf = f"{a.out}/masks/{r}.json"
        if not os.path.exists(pf):
            continue
        T["units"] += 1; T["units done"] += os.path.exists(f"{rd}/done.txt")
        for x in json.load(open(pf)):
            T["hidden formulas"] += 1; orig = x["original"].strip().strip(".,;:").strip("$").strip()
            got = [c for c in read_changes(f"{rd}/{x['pid']}") if c["id"] == x["token"] and c["verdict"] != "keep"]
            new = got[0]["new"].split(" | ")[0].strip() if got else ""; cert = got[0]["cert"] if got else None
            m = re.search(r"\$([^$]+)\$", new); body = (m.group(1) if m else new).strip()
            if not got or not body or "¤" in body:
                res = "nothing written"
            elif fnorm(body) == fnorm(orig):
                res = "the same sign for sign"
            else:
                res = "another formula"
                was = lg.OR_FIRST
                try:                                        # in the lecturer's binding ("or" closer than "and"); two valid formulas are not thereby the same (the adviser's note 66-repairs)
                    lg.OR_FIRST = True
                    f, g = lg.from_tex("$" + orig + "$"), lg.from_tex("$" + body + "$")
                    if f and g and lg.equiv(f, g):
                        res = "another formula" if lg.equiv(f, "A | ~A") else "the same truth function, written otherwise"
                        T["another formula that is valid like the hidden one (no credit)"] += res == "another formula"
                except Exception:
                    pass
                finally:
                    lg.OR_FIRST = was
            d = dist(fnorm(body), fnorm(orig)) if res == "another formula" else 0
            # a second count, made after the first reading of the results (the first stays as registered): the
            # arrow under its two names is one sign; a hidden token that is no formula as typed, or only a brace
            arrow = lambda z: re.sub(r"\\(to|rightarrow)(?![A-Za-z])", r"\\seq", z)
            bal = lambda z: all(z.count(o) == z.count(c) for o, c in ("()", "[]")) and z.isascii() and not re.search(r"\\[A-Za-z]*\d[A-Za-z]", z)
            letters = re.sub(r"\\[A-Za-z]+|[{}]", " ", re.sub(r"\\begin\{array\}\{[a-z]*\}", " ", orig))
            keykind = "only a brace or a mark" if not re.search(r"[A-Za-z]", letters) else "not a formula as typed" if not bal(re.sub(r"\\[{}]", "", orig)) else "a formula as typed"
            res2 = res if not (res == "another formula" and fnorm(arrow(body)) == fnorm(arrow(orig))) else "the same sign for sign"
            T[f"second count | the hidden token is {keykind} | {res2}"] += 1; T[f"second count | {res2}"] += 1
            if res2 != "nothing written" and cert is not None and keykind == "a formula as typed":
                T[f"second count | the hidden token is a formula as typed | certainty " + ("95 and more" if cert >= 95 else "below 95") + f" | {res2}"] += 1
            T[res] += 1; T[f"{res} | " + ("stands elsewhere in the folder" if x.get("elsewhere") else "stands nowhere else")] += 1
            # the same question asked exactly (added 26 Dec 2026; the count above stays as registered): from the folder as the reader had it
            texts = [f"{rd}/whole.md"] + sorted(glob.glob(f"{rd}/page*/text.md")) + sorted(glob.glob(f"{rd}/p*/text.md"))
            rest = "".join(open(f, encoding="utf-8", errors="replace").read() for f in dict.fromkeys(texts) if os.path.exists(f))
            own, inside = stands_elsewhere(x["original"], rest)
            T[f"exact count | {res} | " + ("stands elsewhere as a formula of its own" if own else "stands elsewhere only inside a longer formula" if inside else "stands nowhere else as a formula")] += 1
            T[f"{res} | " + ("5 to 9 signs" if x["signs"] < 10 else "10 to 19 signs" if x["signs"] < 20 else "20 signs and more")] += 1
            if cert is not None and res != "nothing written":
                T[f"{res} | certainty " + ("95 and more" if cert >= 95 else "85 to 94" if cert >= 85 else "below 85")] += 1
            if res == "another formula":
                T["another formula | signs that differ"] += d; T["another formula | signs of the hidden formulas"] += x["signs"]
                T["another formula | " + ("one sign differs" if d == 1 else "two or three differ" if d <= 3 else "more differ")] += 1
            if got and got[0]["verdict"] == "open":
                T["entered as open"] += 1
            each.append(dict(x, reader=r, result=res, second=res2, keykind=keykind, reading=new, certainty=cert, differ=d))
    if a.other and os.path.exists(f"{a.other}/maskfscore.json"):     # the same hidden formulas read by another arm
        arrow = lambda z: re.sub(r"\\(to|rightarrow)(?![A-Za-z])", r"\\seq", z)
        body = lambda z: (re.search(r"\$([^$]+)\$", z or "") or re.match(r"(.*)", z or "")).group(1).strip()
        O = {(x["reader"], x["pid"], x["token"]): x for x in json.load(open(f"{a.other}/maskfscore.json"))["each"]}
        for x in each:
            y = O.get((x["reader"], x["pid"], x["token"]))
            if not y or not x["reading"] or not y["reading"]:
                T["two arms | one of them wrote nothing"] += 1; continue
            same = fnorm(arrow(body(x["reading"]))) == fnorm(arrow(body(y["reading"])))
            key = x["second"] == "the same sign for sign", y["second"] == "the same sign for sign"
            T["two arms | " + ("the same formula" if same else "two formulas") + " | " + ("both as the transcription" if all(key) else "one as the transcription" if any(key) else "neither as the transcription")] += 1
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(counts=dict(T), each=each), open(f"{a.out}/maskfscore.json", "w"), indent=1, ensure_ascii=False)


def cmd_synth(a):
    """A folder for the reader of the whole lecture: every unit's outline, commentary, arguments and decisions
    (no photographs), and the manuscript as the chain reads it."""
    os.makedirs(f"{a.out}/units"); rows = []; whole = title = None
    for out1 in a.outs.split(","):
        for u in json.load(open(f"{out1}/readers/index.json")):
            src = f"{out1}/readers/{u['reader']}"; dst = f"{a.out}/units/{u['reader']}"; os.makedirs(dst)
            for f in ("outline.md", "unit.md", "method.md"):
                if os.path.exists(f"{src}/{f}"):
                    shutil.copyfile(f"{src}/{f}", f"{dst}/{f}")
            for pg in u["pages"]:
                os.makedirs(f"{dst}/{pg['pid']}")
                for f in ("argument.md", "changes.tsv"):
                    if os.path.exists(f"{src}/{pg['pid']}/{f}"):
                        shutil.copyfile(f"{src}/{pg['pid']}/{f}", f"{dst}/{pg['pid']}/{f}")
            rows.append(u["reader"] + "\t" + ", ".join(pg["pid"] for pg in u["pages"]))
            whole = whole or f"{src}/whole.md"; title = title or f"{src}/title.md"
    open(f"{a.out}/units/index.tsv", "w").write("\n".join(rows) + "\n")
    shutil.copyfile(a.whole or whole, f"{a.out}/whole.md"); shutil.copyfile(title, f"{a.out}/title.md")
    shutil.copyfile(f"{HERE}/config/scholar_synthesis.md", f"{a.out}/TASK.md")
    print(f"{a.out}: {len(rows)} units")


TEST2930 = (25, 45, 64, 85, 91, 113)


def edition_rows(p):
    """The rows of a published 1929/30 page (edition/pages/pNNN.md, block D): [(row, layer, text, notes)] with
    layer T (the expert's transcription), M (a machine reading where the transcription has nothing) or – (no text);
    and the page's list of doubts already on record."""
    rows = []; doubts = []; inD = False
    for ln in open(f"{HERE}/edition/pages/p{p:03d}.md", encoding="utf-8"):
        ln = ln.rstrip("\n")
        if ln.startswith("## "):
            inD = ln.startswith("## D")
            continue
        if not inD:
            continue
        m = re.match(r"- \*\*l(\d+)!?\*\* ?(.*)", ln)
        if m:
            rows.append([int(m.group(1)), "T", m.group(2).strip(), []]); continue
        if ln.startswith("| ") and not ln.startswith("| line") and not ln.startswith("|---"):
            doubts.append(ln); continue
        m = re.match(r"\s*<sub>(.*?)</sub>\s*$", ln)
        if m and rows:
            t = m.group(1); r = rows[-1]
            mm = re.match(r"(machine proposal|formulas read from the photograph|read from the photograph in a second pass)[^:]*\(not part of the transcription\): (.*)", t)
            if mm:
                r[1] = "M"; r[2] = mm.group(2).strip()
            elif t.startswith("note:"):
                r[3].append(t)
            elif t.startswith("formulas and longhand read from the image"):
                r[1] = "M"
    for r in rows:
        if r[2].startswith("—") or r[2].startswith("⟨not aligned⟩"):
            r[1] = "–"
        elif r[2].startswith("⟨…⟩") and r[1] == "T":
            r[1] = "M"
    return rows, doubts


def cmd_edition2930(a):
    """Units of published 1929/30 pages: the transcription on its rows, the machine readings of the rows it leaves
    out, photographs, check sheets with cuttings from other pages.  No test page, in the units or in the context."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    units = [[int(x) for x in g.split(",")] for g in a.units.split(";")]
    tok = lambda t: re.findall(r"\$[^$]*\$[.,;:)]*|\S+", t)
    pages = [p for p in range(1, 126) if p not in TEST2930 and os.path.exists(f"{HERE}/edition/pages/p{p:03d}.md")]
    whole = ["# Bernays, Mathematische Logik, lecture manuscript 1929/30: the pages as they stand (the expert's working transcription; "
             "rows it leaves out as machine readers read them, in ⟦…⟧; six pages are held back and missing)", ""]
    R = {p: edition_rows(p) for p in pages}
    for p in pages:
        whole += [f"## Page {p}", ""] + [(t if l == "T" else f"⟦{t}⟧") for _, l, t, _ in R[p][0] if l != "–"] + [""]
    whole = "\n".join(whole) + "\n"
    gal = a.gallery; gix = json.load(open(f"{gal}/index.json", encoding="utf-8"))
    for sub in ("base", "ids"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    ixf = f"{a.out}/readers/index.json"; index = json.load(open(ixf)) if os.path.exists(ixf) else []
    for i, ps in enumerate(units, a.first):
        reader = f"{a.prefix}{i:02d}"; rd = f"{a.out}/readers/{reader}"; assert not os.path.exists(rd), f"{rd} is there already"
        os.makedirs(rd); pids = []; nt = nm = nw = nc = 0
        link_tree(gal, f"{rd}/gallery", own_patterns([(p, None) for p in ps]))
        for p in ps:
            assert p not in TEST2930 and p in R
            rows, doubts = R[p]; name = f"p{p:03d}"; pid = f"page{p:03d}"; d = f"{rd}/{pid}"; os.makedirs(f"{d}/rows")
            T = []; lines = [f"# Page {p}, as it stands", ""]
            if doubts:
                lines += ["Doubts about the transcription already on record (line | transcription | supported by the ink | how tested):", ""] + doubts + [""]
            for r, layer, text, notes in rows:
                if layer == "–":
                    lines.append(f"r{r:02d} | – | (not text)")
                else:
                    ts = tok(text); k0 = len(T)
                    T += [dict(row=r, k=k, text=t, struck=False, layer=layer) for k, t in enumerate(ts, 1)]
                    lines.append(f"r{r:02d} | {layer} | " + " ".join(f"{k}:{t}" for k, t in enumerate(ts, 1)))
                    nt += len(ts); nm += len(ts) if layer == "M" else 0
                lines += [f"      {n}" for n in notes]
                src = f"{HERE}/data/linecrops/p{p:03d}/l{r:02d}.jpg"
                if os.path.exists(src):
                    shutil.copyfile(src, f"{d}/rows/r{r:02d}_a.jpg")
            open(f"{d}/text.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
            json.dump(T, open(f"{a.out}/base/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
            ids = {f"r{t['row']:02d}.{t['k']}": j for j, t in enumerate(T)}; json.dump(ids, open(f"{a.out}/ids/{name}.json", "w"))
            boxes = {int(l["line"]): l["bbox"] for l in json.load(open(f"{HERE}/data/lines/p{p:03d}.json"))["lines"] if l.get("bbox")}
            im = Image.open(f"{HERE}/data/pages/p{p:03d}.png").convert("L"); dr = ImageDraw.Draw(im)
            for r, (x0, y0, x1, y1) in boxes.items():
                dr.rectangle((x0, y0, x1, y1), outline=110, width=2); dr.text((max(0, x0 - 60), y0 + 4), f"r{r:02d}", fill=0, font=font)
            sc = 1400 / im.width; im.resize((1400, round(im.height * sc)), Image.LANCZOS).save(f"{d}/overview.jpg", quality=86)
            x, y = check_sheets(d, T, ids, [(gal, gix, "")], p); nw += x; nc += y
            pids.append(dict(pid=pid, name=name, number=p))
        open(f"{rd}/title.md", "w", encoding="utf-8").write("Paul Bernays, Mathematische Logik, lecture manuscript, Göttingen, winter semester 1929/30 (ETH Hs 973:212)\n")
        open(f"{rd}/whole.md", "w", encoding="utf-8").write(whole)
        os.makedirs(f"{rd}/notation")
        for f in ("notation_1.png", "notation_2.png", "notation.md"):
            shutil.copyfile(f"{HERE}/config/notation/{f}", f"{rd}/notation/{f}")
        shutil.copyfile(f"{HERE}/config/scholar_loop_2930.md", f"{rd}/TASK.md")
        os.makedirs(f"{rd}/tools"); shutil.copyfile(f"{HERE}/config/scholar_tools/compare.py", f"{rd}/tools/compare.py")
        index.append(dict(reader=reader, pages=pids, kind="edition2930", title="1929/30"))
        print(f"{reader}: pages {ps} | tokens {nt}, of them machine-read {nm} | words on check sheets {nw}, with cuttings {nc}")
    json.dump(index, open(ixf, "w"), indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- what comes back

def read_changes(d):
    """pageNNN/changes.tsv -> [{id, ins, verdict, new, cert, ink, argument}]."""
    out = []; p = f"{d}/changes.tsv"
    if not os.path.exists(p):
        return out
    for ln in open(p, encoding="utf-8", errors="replace"):
        c = [x.strip() for x in ln.rstrip("\n").split("\t")]
        m = re.fullmatch(r"(r\d+\.\d+)(\+?)", c[0]) if c else None
        if not m or len(c) < 3:
            continue
        cert = re.sub(r"[^0-9]", "", c[3]) if len(c) > 3 else ""
        v = c[1].lower(); v = "change" if v.startswith("change") else "open" if v.startswith("open") else "doubt" if v.startswith("doubt") else "keep"
        out.append(dict(id=m.group(1), ins=bool(m.group(2)), verdict=v, new=c[2], cert=int(cert) if cert else 0,
                        ink=c[4] if len(c) > 4 else "", argument=c[5] if len(c) > 5 else ""))
    return out


def read_loop(d):
    out = []; p = f"{d}/loop.tsv"
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8", errors="replace"):
            c = [x.strip() for x in ln.rstrip("\n").split("\t")]
            if len(c) >= 3 and re.match(r"\d", c[0]):
                out.append(dict(round=int(re.sub(r"[^0-9]", "", c[0]) or 0), id=c[1].rstrip("+"), way="ink" if c[2].lower().replace(" ", "").startswith("ink") else "argument",
                                verdict=c[5].lower() if len(c) > 5 else ""))
    return out


def put(old, new):
    """The token after a change: a formula replaces the formula of the token (text after it stays); a word keeps the stop."""
    new = " ".join(new.split())
    if "$" in new and ("$" in old or "¤" in old):
        if "¤" in old:
            return old.replace("¤", new, 1)
        m = re.match(r"^(\$[^$]*\$)(.*)$", old, re.S)
        return new + (m.group(2) if m else "")
    tail = re.search(r"[" + re.escape(PUNCT) + r"]+$", old)
    if tail and "$" not in new and re.search(r"[a-zäöüß0-9]$", new):
        new += tail.group(0)
    return new


def apply_changes(tokens, ids, changes, minc=60, only=None):
    """The list with the changes at or above the certainty (only: one change alone); (list, not placed)."""
    T = [dict(t) for t in tokens]; todo = []; lost = 0
    for n, c in enumerate(changes):
        if c["verdict"] != "change" or c["cert"] < minc or (only is not None and n != only):
            continue
        row = int(c["id"][1:].split(".")[0]); j = int(c["id"].split(".")[1])
        if c["id"] in ids:
            i = ids[c["id"]]
        elif c["ins"] and j == 0:
            rows = [x for x in ids if x.startswith(f"r{row:02d}.")]
            if not rows:
                lost += 1; continue
            i = min(ids[x] for x in rows) - 1
        else:
            lost += 1; continue
        todo.append((i, c))
    for i, c in sorted(todo, key=lambda x: (-x[0], not x[1]["ins"])):
        new = c["new"].strip()
        if c["ins"]:
            if new not in ("", "-"):
                row = int(c["id"][1:].split(".")[0])
                T[i + 1:i + 1] = [dict(row=row, k=None, text=w, struck=False, by="loop") for w in (new.split() if "$" not in new else [new])]
        elif new in ("", "-"):
            del T[i]
        else:
            t = put(T[i]["text"], new)
            parts = t.split() if "$" not in t and "¤" not in t else [t]
            T[i:i + 1] = [dict(T[i], text=w, by="loop") for w in parts]
    return T, lost


def units(out):
    for x in json.load(open(f"{out}/readers/index.json")):
        yield x, f"{out}/readers/{x['reader']}"


def cmd_collect(a):
    T = collections.Counter(); os.makedirs(f"{a.out}/applied", exist_ok=True); rows = []
    for x, rd in units(a.out):
        done = os.path.exists(f"{rd}/done.txt"); u = collections.Counter()
        for p in x["pages"]:
            d = f"{rd}/{p['pid']}"; base = json.load(open(f"{a.out}/base/{p['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{p['name']}.json"))
            ch = read_changes(d); lp = read_loop(d); u["pages"] += 1; u["pages with an argument"] += os.path.exists(f"{d}/argument.md")
            u["tokens"] += len(ids); u["tokens taken to the ink"] += len({c["id"] for c in ch})
            for c in ch:
                f = "formula" if (c["id"] in ids and ("$" in base[ids[c["id"]]]["text"] or "¤" in base[ids[c["id"]]]["text"])) or "$" in c["new"] else "word"
                u[f"{c['verdict']}: {f}"] += 1
                if c["verdict"] == "change":
                    u[f"change at certainty {'60 and more' if c['cert'] >= a.min else 'below 60'}"] += 1
                if c["id"] not in ids and not (c["ins"] and c["id"].endswith(".0")):
                    u["names the page does not have"] += 1
            u["loop lines"] += len(lp); u["loop lines argument→ink"] += sum(l["way"] == "argument" for l in lp); u["loop lines ink→argument"] += sum(l["way"] == "ink" for l in lp)
            u["rounds, most on a page"] = max(u["rounds, most on a page"], max([l["round"] for l in lp] or [0]))
            A, lost = apply_changes(base, ids, ch, a.min); u["changes not placed"] += lost
            json.dump(dict(tokens=A, page=p["name"], by="scholar loop", min_certainty=a.min), open(f"{a.out}/applied/{p['name']}.json", "w", encoding="utf-8"), ensure_ascii=False)
        for fn in ("outline.md", "unit.md", "method.md"):
            u[f"words of {fn}"] = len(open(f"{rd}/{fn}", encoding="utf-8", errors="replace").read().split()) if os.path.exists(f"{rd}/{fn}") else 0
        rows.append(dict(reader=x["reader"], done=done, **u)); T.update({k: v for k, v in u.items() if k != "rounds, most on a page"}); T["units"] += 1; T["units done"] += done
        print(f"{x['reader']}{'' if done else ' (not done)'}: pages {u['pages with an argument']}/{u['pages']} | to the ink {u['tokens taken to the ink']} of {u['tokens']} | "
              f"change {u['change: word']}w {u['change: formula']}f, open {u['open: word']}w {u['open: formula']}f, keep {u['keep: word']}w {u['keep: formula']}f | "
              f"loop {u['loop lines']} (a→i {u['loop lines argument→ink']}, i→a {u['loop lines ink→argument']}), rounds {u['rounds, most on a page']} | unit.md {u['words of unit.md']} words")
    for k, v in T.items():
        print(f"{k}: {v}")
    json.dump(dict(units=rows, sums=dict(T)), open(f"{a.out}/collected_{a.min}.json", "w"), indent=1, ensure_ascii=False)


def cmd_score1927(a):
    import collate as C
    page = {p["name"]: (x, rd, p) for x, rd in units(a.out) if x.get("kind") == "lists" for p in x["pages"]}
    if a.plan:                                               # {block: {run, map, pages}}: blocks that are read from several runs
        jobs = {int(b): (os.path.join(HERE, "data/ms1927", v["run"]), os.path.join(HERE, v["map"])) for b, v in json.load(open(a.plan)).items()}
    else:
        jobs = {int(b): (a.run, a.map) for b in a.blocks.split(",")}
    want = sorted(jobs); T = collections.Counter(); each = []
    for b in want:
        C.setup(*jobs[b], key=True); lists = C.run_lists()
        if True:
            pg = C.block_pages(b)                            # a block can run over pages that are not in these units:
            if not pg or not any(n in page for n in pg):     # those are taken from the run as they are, before and after
                continue
            A0 = {}; A1 = {}; CH = {}
            for n in pg:
                if n not in page:
                    A0[n] = A1[n] = lists[n]; T["pages of the blocks outside the units"] += 1; continue
                x, rd, p = page[n]; base = json.load(open(f"{a.out}/base/{n}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{n}.json"))
                CH[n] = (base, ids, read_changes(f"{rd}/{p['pid']}"), read_loop(f"{rd}/{p['pid']}")); A0[n] = base; A1[n] = apply_changes(base, ids, CH[n][2], a.min)[0]
            read = set(pg); e0, N = C.errs(b, A0, "nocancel"); e1, _ = C.errs(b, A1, "nocancel")
            f0 = (C.formulas(b, A0, read) or [collections.Counter()])[0]; f1 = (C.formulas(b, A1, read) or [collections.Counter()])[0]
            T["blocks"] += 1; T["words of the draft"] += N; T["word differences before"] += e0; T["word differences after"] += e1
            for k in ("n", "exact", "unread", "wrong", "symbols", "extra"):
                T[f"formulas {k} before"] += f0.get(k, 0); T[f"formulas {k} after"] += f1.get(k, 0)
            if not a.quiet:
                print(f"block {b}: word differences {e0} -> {e1} of {N}; formulas symbol for symbol {f0.get('exact', 0)} -> {f1.get('exact', 0)} of {f0.get('n', 0)}, "
                      f"unread {f0.get('unread', 0)} -> {f1.get('unread', 0)}, symbols wrong {f0.get('wrong', 0)} -> {f1.get('wrong', 0)}")
            for n in CH:
                base, ids, ch, lp = CH[n]; way = {}
                for l in lp:
                    way.setdefault(l["id"], l["way"])
                for k, c in enumerate(ch):
                    formula = "$" in c["new"] or (c["id"] in ids and ("$" in base[ids[c["id"]]]["text"] or "¤" in base[ids[c["id"]]]["text"]))
                    kind = "formula" if formula else "word"; T[f"{c['verdict']}: {kind}"] += 1
                    if c["verdict"] != "change" or c["cert"] < a.min or not a.each:
                        continue
                    B = dict(A0); B[n] = apply_changes(base, ids, ch, a.min, only=k)[0]
                    if formula:
                        fx = (C.formulas(b, B, read) or [collections.Counter()])[0]
                        res = ("repaired" if fx.get("exact", 0) > f0.get("exact", 0) else "broken" if fx.get("exact", 0) < f0.get("exact", 0) else
                               "nearer" if fx.get("wrong", 0) + fx.get("unread", 0) < f0.get("wrong", 0) + f0.get("unread", 0) else
                               "farther" if fx.get("wrong", 0) + fx.get("unread", 0) > f0.get("wrong", 0) + f0.get("unread", 0) else "no change in the count")
                    else:
                        ex = C.errs(b, B, "nocancel")[0]; res = "repaired" if ex < e0 else "broken" if ex > e0 else "no change in the count"
                    w = way.get(c["id"], "not in the log"); T[f"change alone, {kind}: {res}"] += 1; T[f"change alone, {kind}, {w}: {res}"] += 1
                    T[f"change alone, {kind}, certainty {'90+' if c['cert'] >= 90 else '75-89' if c['cert'] >= 75 else '60-74'}: {res}"] += 1
                    each.append(dict(block=b, page=n, id=c["id"], kind=kind, way=w, cert=c["cert"], result=res))
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(blocks=want, counts=dict(T), each=each if not a.quiet else []), open(f"{a.out}/score1927_{a.tag}_{a.min}.json", "w"), indent=1, ensure_ascii=False)


def cmd_compare1927(a):
    """Several readings of the same development units side by side: which of the wrong word tokens each made a
    suspect (a token is wrong when nonsense in its place leaves the count of differences where it was), what
    each did with them, and how the changes fare alone, by who proposed them and by how many proposed the same."""
    import collate as C
    outs = a.outs.split(","); labels = a.labels.split(","); T = collections.Counter()
    idx = {o: {p["name"]: (rd, p["pid"]) for x, rd in units(o) for p in x["pages"]} for o in outs}; o0 = outs[0]
    norm = lambda t: " ".join(re.sub(r"[^a-zäöüß0-9$\\ ]", "", t.lower()).split())
    for b in sorted(int(x) for x in a.blocks.split(",")):
        C.setup(a.run, a.map, key=True); lists = C.run_lists(); pg = C.block_pages(b)
        if not pg or not any(n in idx[o0] for n in pg):
            continue
        A0 = {n: (json.load(open(f"{o0}/base/{n}.json", encoding="utf-8")) if n in idx[o0] else lists[n]) for n in pg}
        e0 = C.errs(b, A0, "nocancel")[0]
        for n in pg:
            if n not in idx[o0]:
                continue
            base = A0[n]; ids = json.load(open(f"{o0}/ids/{n}.json")); wrong = set(); words = set()
            for tid, i in ids.items():
                t = base[i]["text"]
                if "$" in t or "¤" in t:
                    continue
                words.add(tid); L = [dict(x) for x in base]; L[i]["text"] = "qqxqq"; B = dict(A0); B[n] = L
                if C.errs(b, B, "nocancel")[0] <= e0:
                    wrong.add(tid)
            T["word tokens"] += len(words); T["word tokens that are wrong"] += len(wrong)
            props = collections.defaultdict(dict)
            for o, lab in zip(outs, labels):
                if n not in idx[o]:
                    continue
                rd, pid = idx[o][n]; ch = read_changes(f"{rd}/{pid}"); first = {}
                for c in ch:
                    if not c["ins"]:
                        first.setdefault(c["id"], c)
                for tid in words:
                    c = first.get(tid); T[f"{lab}: {'wrong' if tid in wrong else 'right'} tokens: " + (c["verdict"] if c else "not a suspect")] += 1
                for k, c in enumerate(ch):
                    if c["verdict"] == "change" and c["cert"] >= a.min and "$" not in c["new"] and not (c["id"] in ids and c["id"] not in words):
                        props[(c["id"], c["ins"], norm(c["new"]))][lab] = (o, k)
            for key, who in props.items():
                o, k = next(iter(who.values())); rd, pid = idx[o][n]
                B = dict(A0); B[n] = apply_changes(base, ids, read_changes(f"{rd}/{pid}"), a.min, only=k)[0]
                ex = C.errs(b, B, "nocancel")[0]; res = "repaired" if ex < e0 else "broken" if ex > e0 else "no change in the count"
                T[f"word change proposed by {len(who)} of {len(outs)}: {res}"] += 1
                for lab in who:
                    T[f"{lab}: word change alone: {res}"] += 1
                T[f"word change by {'+'.join(l for l in labels if l in who)}: {res}"] += 1
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    if a.save:
        json.dump(dict(T), open(a.save, "w"), indent=1, ensure_ascii=False, sort_keys=True)


def cmd_maskscore(a):
    """Hidden-word reading (round2 --variant masked) on 1927 development units against the working draft: of the
    hidden words the chain has right, how many the reader gives the same; of those it has wrong, how many the
    reader's word repairs; and the count of differences with all the reader's words at certainty 75+ and 90+ put in
    the chain's place.  A token is wrong when nonsense in its place leaves the count of differences where it was."""
    import collate as C
    T = collections.Counter(); idx = {}; hid = {}; run = mp = None
    for x, rd in units(a.out):
        run, mp = x["run"], x["map"]; hid.update(json.load(open(f"{a.out}/masked/{x['reader']}.json")))
        for p in x["pages"]:
            idx[p["name"]] = (rd, p["pid"])
    norm = lambda t: " ".join(re.sub(r"[^a-zäöüß0-9 ]", "", re.sub(r"<[^>]+>", "", t).lower()).split())
    for b in sorted(int(x) for x in a.blocks.split(",")):
        C.setup(run, mp, key=True); lists = C.run_lists(); pg = C.block_pages(b)
        if not pg or not any(n in idx for n in pg):
            continue
        A0 = {n: (json.load(open(f"{a.out}/base/{n}.json", encoding="utf-8")) if n in idx else lists[n]) for n in pg}
        e0 = C.errs(b, A0, "nocancel")[0]; alls = {75: dict(A0), 90: dict(A0), 0: dict(A0)}
        for n in pg:
            if n not in idx:
                continue
            base = A0[n]; ids = json.load(open(f"{a.out}/ids/{n}.json")); rd, pid = idx[n]
            ch = [c for c in read_changes(f"{rd}/{pid}") if not c["ins"] and c["id"] in hid.get(n, ())]; first = {}
            T["lines about words that were not hidden"] += sum(1 for c in read_changes(f"{rd}/{pid}") if c["ins"] or c["id"] not in hid.get(n, ()))
            for k, c in enumerate(ch):
                first.setdefault(c["id"], (k, c))
            for tid in hid.get(n, ()):
                i = ids[tid]; L = [dict(x) for x in base]; L[i]["text"] = "qqxqq"; B = dict(A0); B[n] = L
                w = "wrong" if C.errs(b, B, "nocancel")[0] <= e0 else "right"; T["hidden words"] += 1; T[f"hidden words the chain has {w}"] += 1
                if tid not in first:
                    T[f"chain {w}: no line"] += 1; continue
                k, c = first[tid]; new = c["new"].strip()
                if c["verdict"] != "change" or not norm(new):
                    T[f"chain {w}: left open"] += 1; continue
                cb = "90+" if c["cert"] >= 90 else "75-89" if c["cert"] >= 75 else "below 75"
                if norm(new) == norm(base[i]["text"]):
                    res = "the chain's word"
                else:
                    B = dict(A0); B[n] = apply_changes(base, ids, ch, 0, only=k)[0]; ex = C.errs(b, B, "nocancel")[0]
                    res = "another word, one difference fewer" if ex < e0 else "another word, one difference more" if ex > e0 else "another word, the count stays"
                T[f"chain {w}: {res}"] += 1; T[f"chain {w}, certainty {cb}: {res}"] += 1
            keep = [c for k, c in enumerate(ch) if first[c["id"]][0] == k]
            for m in alls:
                alls[m][n] = apply_changes(base, ids, keep, m)[0]
        T["word differences before"] += e0
        for m in sorted(alls):
            T[f"word differences with the reader's words at certainty {m}+ in place"] += C.errs(b, alls[m], "nocancel")[0]
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.out}/maskscore.json", "w"), indent=1, ensure_ascii=False, sort_keys=True)


def pair_sheet(path, parts, cands, W=1500):
    """An item's picture: the row, and under it a line for each candidate with its cuttings."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22); ims = []
    for f in parts:
        im = Image.open(f).convert("L"); sc = min(2.0, W / im.width)
        ims.append(im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS))
    H = sum(im.height + 6 for im in ims) + 10 + 124 * len(cands); sheet = Image.new("L", (W, H), 255); dr = ImageDraw.Draw(sheet); y = 0
    for im in ims:
        sheet.paste(im, (0, y)); y += im.height + 6
    dr.line((0, y, W, y), fill=120, width=2); y += 10
    for label, cuts in cands:
        dr.text((4, y + 40), label[:34], fill=0, font=font); x = 470
        for f in cuts:
            c = Image.open(f).convert("L")
            if sum(c.resize((8, 8)).getdata()) / 64 < 110:
                c = ImageOps.invert(c)
            c = c.resize((max(1, round(c.width * 108 / c.height)), 108), Image.LANCZOS)
            if x + c.width > W:
                break
            sheet.paste(c, (x, y)); x += c.width + 12
        y += 124
    sheet.save(path)


def cmd_pairs(a):
    """Items of two readings for one place: which does the ink show?  --dev OUT1: places of 1927 units where the chain's
    word and the working draft's differ (a key decides).  --folds OUT1 with --edition OUT2: places of 1929/30 fold
    pages where the blind chain's word and the transcription's differ, shown on the transcription's row (the
    transcription is taken as right; rows that carry a doubt are left out).  --doubts OUT2: the readers' doubts about
    the transcription.  OUT/readers/pNN: TASK.md, items.tsv, items/iNNNN.png; OUT/key.json stays outside the folders."""
    import random, difflib
    rng = random.Random(a.seed); strip = lambda w: re.sub(r"^[\[(„\"]+|[\]).,;:!?“\"]+$", "", re.sub(r"<[^>]+>", "", w))
    items = {"1927": [], "2930": []}
    cut = lambda gal, ix, w, own, n: [f"{gal}/{f}" for f in ix.get(CORE(w), []) if not any(re.search(p_, f) for p_ in own)][:n]

    def row_line(tokens, ids, row, tid, after=False):
        inv = {i: k for k, i in ids.items()}; out = []
        for i, t in enumerate(tokens):
            if t.get("struck") or t["row"] != row or i not in inv:
                continue
            out.append("⟦?⟧" if inv[i] == tid and not after else t["text"] + (" ⟦?⟧" if inv[i] == tid and after else ""))
        return " ".join(out) if tid.split(".")[1] != "0" else "⟦?⟧ " + " ".join(out)

    def parts_of(folder, row):
        d = f"{folder}/rows"; return [f"{d}/{f}" for f in sorted(os.listdir(d)) if re.fullmatch(rf"r{row:02d}_[ab]\.(png|jpg)", f)]

    if a.dev:
        import collate as C
        index = json.load(open(f"{a.dev}/readers/index.json")); where = {pg["name"]: (u["reader"], pg) for u in index for pg in u["pages"]}
        g1 = a.gallery; x1 = json.load(open(f"{g1}/index.json", encoding="utf-8")) if g1 else {}; g2 = a.gallery2; x2 = json.load(open(f"{g2}/index.json", encoding="utf-8"))
        for b in sorted(int(x) for x in a.blocks.split(",")):
            C.setup(index[0]["run"], index[0]["map"], key=True); lists = C.run_lists(); H = []
            for n in C.block_pages(b):
                if n not in where:
                    continue
                toks = json.load(open(f"{a.dev}/base/{n}.json", encoding="utf-8"))
                for i, t in enumerate(toks):
                    if not t.get("struck"):
                        ws = C.S.words(re.sub(r"\$[^$]*\$", "¤", t["text"])); H += [(w, n, i, len(ws)) for w in ws]
            R = C.S.words(C.a.refnc[b])
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, R, [h[0] for h in H], autojunk=False).get_opcodes():
                if op != "replace" or i2 - i1 != j2 - j1:
                    continue
                for k in range(i2 - i1):
                    w, n, i, nw = H[j1 + k]; key = R[i1 + k]; reader, pg = where[n]
                    ids = json.load(open(f"{a.dev}/ids/{n}.json")); inv = {v: kk for kk, v in ids.items()}
                    if nw != 1 or "¤" in (w, key) or i not in inv or len(CORE(w)) < 2 or len(CORE(key)) < 2:
                        continue
                    toks = json.load(open(f"{a.dev}/base/{n}.json", encoding="utf-8")); tid = inv[i]; row = toks[i]["row"]; own = own_patterns([(pg["number"], n)])
                    folder = f"{a.dev}/readers/{reader}/{pg['pid']}"; pr = parts_of(folder, row)
                    if pr:
                        items["1927"].append(dict(source="dev", sub="word", page=pg["number"], tid=tid, x=w, y=key, right="y", parts=pr, line=row_line(toks, ids, row, tid),
                                                  cx=((cut(g1, x1, w, own, 3) if g1 else []) + cut(g2, x2, w, (), 6))[:6], cy=((cut(g1, x1, key, own, 3) if g1 else []) + cut(g2, x2, key, (), 6))[:6]))
    if a.doubts:
        index = json.load(open(f"{a.doubts}/readers/index.json")); g = a.gallery2; gx = json.load(open(f"{g}/index.json", encoding="utf-8")); doubted = set()
        for u in index:
            for pg in u["pages"]:
                folder = f"{a.doubts}/readers/{u['reader']}/{pg['pid']}"; toks = json.load(open(f"{a.doubts}/base/{pg['name']}.json", encoding="utf-8"))
                ids = json.load(open(f"{a.doubts}/ids/{pg['name']}.json")); own = own_patterns([(pg["number"], None)])
                for c in read_changes(folder):
                    if c["verdict"] != "doubt":
                        continue
                    row = int(c["id"][1:].split(".")[0]); doubted.add((pg["number"], row)); new = c["new"].strip(); old = toks[ids[c["id"]]]["text"] if c["id"] in ids else None
                    if not new or (old is None and c["id"].split(".")[1] != "0") or not parts_of(folder, row) or (c["id"] in ids and toks[ids[c["id"]]].get("layer") != "T"):
                        continue
                    form = "$" in new or bool(old and "$" in old and not c["ins"])
                    if c["ins"]:
                        sub = "missing"; x = "–"; y = new
                    elif form:
                        sub = "formula"; x = old; y = new
                    elif len(new.split()) == 1 and len(old.split()) == 1 and new != "-":
                        sub = "word"; x = strip(old); y = strip(new)
                        if CORE(x) == CORE(y):
                            continue
                    else:
                        continue
                    if x == y:
                        continue
                    items["2930"].append(dict(source="doubt", sub=sub, page=pg["number"], tid=c["id"] + ("+" if c["ins"] else ""), x=x, y=y, right=None, cert=c["cert"], reader=u["reader"],
                                              parts=parts_of(folder, row), line=row_line(toks, ids, row, c["id"], after=c["ins"]),
                                              cx=cut(g, gx, x, own, 6) if sub == "word" else [], cy=cut(g, gx, y, own, 6) if sub != "formula" and len(y.split()) == 1 else []))
        if a.folds:
            # controls: places where the blind chain and the transcription differ, shown on the transcription's row
            import scholar_words as SW
            from formulas import fnorm
            notag = lambda w: re.sub(r"<[^>]+>", "", w); ctl = {"word": [], "missing": [], "formula": []}; skipped = 0
            kbase = {pg["number"]: pg["name"] for u in json.load(open(f"{a.folds}/readers/index.json")) for pg in u["pages"]}
            for u in index:
                for pg in u["pages"]:
                    if SW.fold_of(pg["number"]) not in (0, 1, 2):
                        continue
                    try:
                        rows = SW.page_reading(pg["number"])
                    except (AssertionError, FileNotFoundError):
                        continue
                    toks = json.load(open(f"{a.doubts}/base/{pg['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.doubts}/ids/{pg['name']}.json")); inv = {v: k for k, v in ids.items()}
                    folder = f"{a.doubts}/readers/{u['reader']}/{pg['pid']}"; own = own_patterns([(pg["number"], None)])
                    blindf = collections.defaultdict(list)
                    if pg["number"] in kbase:
                        for t in json.load(open(f"{a.folds}/base/{kbase[pg['number']]}.json", encoding="utf-8")):
                            if not t.get("struck"):
                                blindf[t["row"]] += [x for x in re.findall(r"\$[^$]*\$", t["text"]) if fnorm(x.strip("$"))]
                    for rw in rows:
                        r = rw["row"]
                        if (pg["number"], r) in doubted or not parts_of(folder, r):
                            continue
                        row = [(i, t) for i, t in enumerate(toks) if t["row"] == r and not t.get("struck") and i in inv]
                        if not row or any(t.get("layer") != "T" or "<sup>" in t["text"] for _, t in row):
                            continue
                        for i, t in row:
                            # the chain has no formulas of its own on these pages: a made control, the transcription's
                            # formula with one letter exchanged for another
                            m = re.fullmatch(r"(\$[^$]*\$)[.,;:]?", t["text"]); L = [x for x in re.finditer(r"(?<![\\A-Za-z])[A-Za-z](?![A-Za-z])", m.group(1))] if m else []
                            if len(L) >= 3 and len(fnorm(m.group(1).strip("$"))) >= 5:
                                q = rng.choice(L); same = sorted({x.group(0) for x in L if x.group(0) != q.group(0) and x.group(0).isupper() == q.group(0).isupper()})
                                new = rng.choice(same) if same else chr(ord(q.group(0)) + (1 if q.group(0) not in "zZ" else -1)); x = m.group(1); y = x[:q.start()] + new + x[q.end():]
                                if fnorm(y.strip("$")) != fnorm(x.strip("$")):
                                    ctl["formula"].append(dict(source="control", sub="formula", page=pg["number"], tid=inv[i], x=x, y=y, right="x", parts=parts_of(folder, r),
                                                               line=row_line(toks, ids, r, inv[i]), cx=[], cy=[]))
                        T = [(CORE(notag(t["text"])), i) for i, t in row if "$" not in t["text"] and "¤" not in t["text"] and len(t["text"].split()) == 1 and CORE(notag(t["text"]))]
                        Hh = [(CORE(w), w) for w in rw["toks"] if "$" not in w and "¤" not in w and "\\" not in w and CORE(w)]
                        if not T or not Hh or difflib.SequenceMatcher(None, [w for w, _ in T], [w for w, _ in Hh], autojunk=False).ratio() < 0.6:
                            skipped += 1; continue
                        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [w for w, _ in T], [w for w, _ in Hh], autojunk=False).get_opcodes():
                            if op == "replace" and i2 - i1 == j2 - j1:
                                for k in range(i2 - i1):
                                    w, i = T[i1 + k]; alt = Hh[j1 + k][0]
                                    if len(w) >= 2 and len(alt) >= 2 and cut(g, gx, alt, own, 1):
                                        ctl["word"].append(dict(source="control", sub="word", page=pg["number"], tid=inv[i], x=strip(notag(toks[i]["text"])), y=strip(Hh[j1 + k][1]), right="x", parts=parts_of(folder, r),
                                                                line=row_line(toks, ids, r, inv[i]), cx=cut(g, gx, w, own, 6), cy=cut(g, gx, alt, own, 6)))
                            elif op == "insert" and j2 - j1 == 1 and i1 >= 1 and len(Hh[j1][0]) >= 2 and cut(g, gx, Hh[j1][0], own, 1):
                                i = T[i1 - 1][1]
                                ctl["missing"].append(dict(source="control", sub="missing", page=pg["number"], tid=inv[i] + "+", x="–", y=strip(Hh[j1][1]), right="x", parts=parts_of(folder, r),
                                                           line=row_line(toks, ids, r, inv[i], after=True), cx=[], cy=cut(g, gx, Hh[j1][0], own, 6)))
            print(f"controls found: word {len(ctl['word'])}, missing {len(ctl['missing'])}, formula {len(ctl['formula'])}; rows left out because the chain's row and the transcription's have too little in common: {skipped}")
            for sub, n_ in (("word", a.controls), ("missing", a.controls // 4), ("formula", a.controls // 4)):
                L = ctl[sub]; rng.shuffle(L); items["2930"] += L[:n_]
    key = {}; n = 0; brief = open(f"{HERE}/config/scholar_pairs.md", encoding="utf-8").read(); summary = collections.Counter()
    for ms, its in items.items():
        rng.shuffle(its); k = max(1, round(len(its) / a.per)) if its else 0
        for r in range(k):
            rd = f"{a.out}/readers/{'d' if ms == '1927' else 'p'}{r + 1:02d}"; os.makedirs(f"{rd}/items"); rows = []
            link_tree(a.gallery2, f"{rd}/gallery", own_patterns([(it["page"], None) for it in its[r::k]]) if ms == "2930" else ())
            os.makedirs(f"{rd}/tools"); shutil.copyfile(f"{HERE}/config/scholar_tools/compare.py", f"{rd}/tools/compare.py")
            for it in its[r::k]:
                n += 1; iid = f"i{n:04d}"; flip = rng.random() < 0.5; A, B = (it["y"], it["x"]) if flip else (it["x"], it["y"]); cA, cB = (it["cy"], it["cx"]) if flip else (it["cx"], it["cy"])
                word = it["sub"] != "formula"
                if "$" not in A and "$" not in B:
                    A, B = A.lower(), B.lower()
                pair_sheet(f"{rd}/items/{iid}.png", it["parts"], [(f"A: {A}" if word else "A: see items.tsv", cA), (f"B: {B}" if word else "B: see items.tsv", cB)])
                for f in it["parts"]:
                    shutil.copyfile(f, f"{rd}/items/{iid}_{os.path.splitext(os.path.basename(f))[0][-1]}{os.path.splitext(f)[1]}")
                rows.append("\t".join([iid, it["sub"], A, B, it["line"]]))
                key[iid] = dict(source=it["source"], sub=it["sub"], page=it["page"], tid=it["tid"], A=A, B=B, x="B" if flip else "A", right=None if it["right"] is None else ("A" if (it["right"] == "y") == flip else "B"),
                                cert=it.get("cert"), reader=it.get("reader"), ms=ms, packet=os.path.basename(rd)); summary[f"{ms} {it['source']} {it['sub']}"] += 1
            open(f"{rd}/items.tsv", "w", encoding="utf-8").write("\n".join(rows) + "\n"); open(f"{rd}/TASK.md", "w", encoding="utf-8").write(brief)
            shutil.copytree(f"{HERE}/config/notation", f"{rd}/notation", copy_function=shutil.copyfile)
            print(f"{rd}: {len(rows)} items")
    json.dump(key, open(f"{a.out}/key.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for k_ in sorted(summary):
        print(f"{k_}: {summary[k_]}")


def pair_kind(x, y):
    """How two candidate words differ: same stem other ending, two short words, similar spelling, different words."""
    x = x.lower(); y = y.lower(); cp = 0
    while cp < min(len(x), len(y)) and x[cp] == y[cp]:
        cp += 1
    if cp >= 3 and cp >= min(len(x), len(y)) - 3:
        return "same stem, other ending"
    if max(len(x), len(y)) <= 4:
        return "two short words"
    return "similar spelling" if difflib.SequenceMatcher(None, x, y).ratio() >= 0.6 else "different words"


def cmd_pairscore(a):
    """The referees' answers against OUT/key.json: on keyed items how often the right reading was chosen; on doubts how
    often the doubt was chosen over the transcription, by kind and by the certainty of the reader who raised it."""
    key = json.load(open(f"{a.out}/key.json", encoding="utf-8")); T = collections.Counter(); ans = {}
    for rd in sorted(os.listdir(f"{a.out}/readers")):
        f = f"{a.out}/readers/{rd}/answers.tsv"
        if os.path.exists(f):
            for l in open(f, encoding="utf-8"):
                c = l.rstrip("\n").split("\t")
                if len(c) >= 3 and c[0].strip() in key:
                    v = c[1].strip().lower(); cert = int(re.sub(r"\D", "", c[2]) or 0)
                    ans[c[0].strip()] = ("A" if v == "a" else "B" if v == "b" else "neither" if v.startswith("neither") else "cannot tell", cert)
    for iid, k in key.items():
        if iid not in ans:
            T[f"{k['ms']} {k['source']} {k['sub']}: no answer"] += 1; continue
        v, cert = ans[iid]; name = f"{k['ms']} {k['source']} {k['sub']}"
        if k["right"]:
            res = "the right one" if v == k["right"] else "the wrong one" if v in "AB" else v
        else:
            res = "the transcription" if v == k["x"] else "the doubt" if v in "AB" else v
        T[f"{name}: {res}"] += 1
        if v in "AB":
            T[f"{name}, referee's certainty {'90+' if cert >= 90 else '75-89' if cert >= 75 else 'below 75'}: {res}"] += 1
        if k["source"] == "doubt":
            T[f"{name}, raised at {'85+' if (k['cert'] or 0) >= 85 else 'below 85'}: {res}"] += 1
        if k["sub"] == "word" and k["right"]:
            kd = pair_kind(k["A"], k["B"]); T[f"{name}, {kd}: {res}"] += 1
            T[f"{name}, {'the ending' if kd.startswith('same stem') else 'not the ending'}: {res}"] += 1
            if v in "AB" and cert >= 75:
                T[f"{name}, {'the ending' if kd.startswith('same stem') else 'not the ending'}, at 75+: {res}"] += 1
    for k_ in sorted(T):
        print(f"{k_}: {T[k_]}")
    json.dump(dict(counts=dict(T), answers={i: list(v) for i, v in ans.items()}), open(f"{a.out}/pairscore.json", "w"), indent=1, ensure_ascii=False, sort_keys=True)


def _answers_of(dirs, unit):
    """answers.tsv of a unit's question reader in one of the round folders: {Qn: [answer, reading, certainty, ink]}."""
    for d in dirs:
        f = f"{d}/readers/{unit}/answers.tsv"
        if os.path.exists(f):
            out = {}
            for l in open(f, encoding="utf-8", errors="replace"):
                c = [x.strip() for x in l.rstrip("\n").split("\t")]
                if re.fullmatch(r"Q\d+", c[0]) and len(c) >= 2:
                    c += [""] * (5 - len(c)); out[c[0]] = [c[1], c[2], int(re.sub(r"\D", "", c[3]) or 0), c[4]]
            return out
    return {}


def cmd_judge(a):
    """The judge's folder for the question round: OUT/judge/items.md with, for every question of weight --weight and
    more, the two arms' answers as reader 1 and reader 2 (which is which drawn by coin: OUT/key.json)."""
    import random
    rng = random.Random(a.seed); inf = a.informed.split(","); pla = a.plain.split(","); key = {}; out = ["# Questions and the two answers", ""]
    for k, l in enumerate(open(a.questions, encoding="utf-8").read().split("\n"), 1):
        c = l.split("\t")
        if len(c) < 7 or not c[6].strip().isdigit() or int(c[6]) < a.weight:
            continue
        q = f"Q{k}"; A = _answers_of(inf, c[0]).get(q); B = _answers_of(pla, c[0]).get(q); flip = rng.random() < 0.5
        key[q] = dict(unit=c[0], weight=int(c[6]), informed=2 if flip else 1, cert_informed=A[2] if A else None, cert_plain=B[2] if B else None)
        if not A or not B:
            key[q]["missing"] = True; continue
        out += [f"## {q} ({c[1]})", "", f"Place: {c[2]}", "", f"Question: {c[3]}", "", f"Readings the questioner had thought of: {c[4]}", ""]
        for n, r in ((1, B if flip else A), (2, A if flip else B)):
            out += [f"### reader {n}", "", f"answer: {r[0]}", "", f"reading: {r[1]}", "", f"certainty: {r[2]}", "", f"ink: {r[3]}", ""]
    os.makedirs(f"{a.out}/judge"); open(f"{a.out}/judge/items.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    shutil.copyfile(f"{HERE}/config/scholar_judge.md", f"{a.out}/judge/TASK.md"); json.dump(key, open(f"{a.out}/key.json", "w"), indent=0)
    print(f"questions {len(key)}, with both answers {sum(1 for v in key.values() if not v.get('missing'))}")


def cmd_judgescore(a):
    """The judge's verdicts against OUT/key.json, as registered for the question round: decided (certainty --min
    and more) by arm, agreement where both decide, how often each arm gives the questioner's first reading."""
    key = json.load(open(f"{a.out}/key.json")); T = collections.Counter(); V = {}
    for l in open(f"{a.out}/judge/verdicts.tsv", encoding="utf-8"):
        c = [x.strip().lower() for x in l.rstrip("\n").split("\t")]
        if c[0].upper() in key and len(c) >= 4:
            V[c[0].upper()] = c[1:4]
    for q, k in key.items():
        T["questions"] += 1
        if k.get("missing") or q not in V:
            T["without both answers or without a verdict"] += 1; continue
        same, r1, r2 = V[q]; ki, kp = (r2, r1) if k["informed"] == 2 else (r1, r2); di = k["cert_informed"] >= a.min; dp = k["cert_plain"] >= a.min
        T["compared"] += 1; T[f"informed: decided at {a.min}+"] += di; T[f"plain: decided at {a.min}+"] += dp; T[f"all: {same}"] += 1
        T[f"informed: kind {ki}"] += 1; T[f"plain: kind {kp}"] += 1
        if di and dp:
            T["both decided"] += 1; T[f"both decided: {same}"] += 1
        elif di or dp:
            T["one decided"] += 1; T[f"one decided: {same}"] += 1
        else:
            T["neither decided"] += 1; T[f"neither decided: {same}"] += 1
        for arm, kk, d in (("informed", ki, di), ("plain", kp, dp)):
            if d:
                T[f"{arm}, decided: kind {kk}"] += 1
    for k_ in sorted(T):
        print(f"{k_}: {T[k_]}")
    json.dump(dict(counts=dict(T), settled=sorted(q for q, k in key.items() if q in V and not k.get("missing") and V[q][0] == "same" and k["cert_informed"] >= a.min and k["cert_plain"] >= a.min)),
              open(f"{a.out}/judgescore.json", "w"), indent=1, sort_keys=True)


def cmd_scorefolds(a):
    import scholar_words as SW
    T = collections.Counter(); each = []
    for x, rd in units(a.out):
        if x.get("kind") != "folds":
            continue
        for p in x["pages"]:
            base = json.load(open(f"{a.out}/base/{p['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{p['name']}.json"))
            ch = read_changes(f"{rd}/{p['pid']}"); way = {}
            for l in read_loop(f"{rd}/{p['pid']}"):
                way.setdefault(l["id"], l["way"])
            ref = {r["row"]: r["ref"] for r in SW.page_reading(p["number"]) if r["ref"] is not None}
            row_toks = lambda L, r: [w for t in L if t["row"] == r and not t.get("struck") for w in SW.clean(re.sub(r"\$[^$]*\$", "¤", t["text"])).split()]
            A1 = apply_changes(base, ids, ch, a.min)[0]; e0 = {r: SW.errors(ref[r], row_toks(base, r)) for r in ref}
            T["pages"] += 1; T["scored rows"] += len(ref); T["words of the transcription"] += sum(len(v) for v in ref.values())
            T["word differences before"] += sum(e0.values()); T["word differences after"] += sum(SW.errors(ref[r], row_toks(A1, r)) for r in ref)
            for k, c in enumerate(ch):
                r = int(c["id"][1:].split(".")[0]); T[f"{c['verdict']}"] += 1
                if c["verdict"] != "change" or c["cert"] < a.min:
                    continue
                if r not in ref:
                    T["changes on rows that are not scored"] += 1; continue
                if not a.each:
                    continue
                ex = SW.errors(ref[r], row_toks(apply_changes(base, ids, ch, a.min, only=k)[0], r))
                res = "repaired" if ex < e0[r] else "broken" if ex > e0[r] else "no change in the count"; w = way.get(c["id"], "not in the log")
                T[f"change alone: {res}"] += 1; T[f"change alone, {w}: {res}"] += 1
                T[f"change alone, certainty {'90+' if c['cert'] >= 90 else '75-89' if c['cert'] >= 75 else '60-74'}: {res}"] += 1
                each.append(dict(page=p["number"], id=c["id"], way=w, cert=c["cert"], result=res))
            # formulas: the transcription's formulas of each line (edition page, table C) against the reader's, in order
            from formulas import fnorm, dist
            from compare_rows import fold
            want = collections.defaultdict(list)
            for ln in open(f"{HERE}/edition/pages/p{p['number']:03d}.md", encoding="utf-8"):
                m = re.match(r"\| l(\d+) \| `(.*)` \|\s*$", ln)
                if m and fnorm(m.group(2)):
                    want[int(m.group(1))].append(fnorm(m.group(2)))
            got = collections.defaultdict(list)
            for t in A1:
                if not t.get("struck"):
                    got[t["row"]] += [fnorm(x) for x in re.findall(r"\$([^$]*)\$", t["text"]) if fnorm(x)]
            for r in sorted(set(want) | set(got)):
                T["formulas of the transcription"] += len(want[r]); T["formulas of the reader"] += len(got[r])
                if want[r] and len(want[r]) == len(got[r]):
                    for x, y in zip(want[r], got[r]):
                        T["formulas compared (rows with the same number of formulas)"] += 1; T["   symbol for symbol the same"] += x == y
                        T["   the same once the alphabets are folded"] += [fold(v) for v in x] == [fold(v) for v in y]
                        T["   symbols of the longer"] += max(len(x), len(y)); T["   symbols that differ"] += dist(x, y)
                        if len(x) >= 4:
                            T["   of four and more symbols"] += 1; T["   of four and more symbols, the same"] += x == y
                elif want[r]:
                    T["formulas of the transcription on rows where the numbers differ"] += len(want[r])
    for k in T:
        print(f"{k}: {T[k]}")
    json.dump(dict(counts=dict(T), each=each), open(f"{a.out}/scorefolds_{a.min}.json", "w"), indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packets"); p.add_argument("out"); p.add_argument("--run", required=True); p.add_argument("--map", required=True); p.add_argument("--lists", required=True)
    p.add_argument("--units", required=True); p.add_argument("--title", required=True); p.add_argument("--prefix", default="u"); p.add_argument("--first", type=int, default=1)
    p.add_argument("--gallery", default=GALLERY); p.add_argument("--whole"); p.set_defaults(f=cmd_packets)
    p = sub.add_parser("folds"); p.add_argument("out"); p.add_argument("--units", required=True); p.add_argument("--prefix", default="k"); p.add_argument("--first", type=int, default=1); p.set_defaults(f=cmd_folds)
    p = sub.add_parser("gallery"); p.add_argument("out"); p.add_argument("--run", required=True); p.add_argument("--map", required=True); p.add_argument("--per", type=int, default=5)
    p.add_argument("--only"); p.set_defaults(f=cmd_gallery)
    p = sub.add_parser("round2"); p.add_argument("out1"); p.add_argument("out"); p.add_argument("--units", required=True); p.add_argument("--questions")
    p.add_argument("--weight", type=int, default=2); p.add_argument("--every", type=int, default=4); p.add_argument("--offset", type=int, default=2)
    p.add_argument("--variant", required=True, choices=("referee", "continue", "proof", "repeat", "masked", "questions", "questions_plain", "ledger")); p.add_argument("--gallery"); p.add_argument("--gallery2"); p.add_argument("--others", help="OUT1 folders whose pages a question may name"); p.add_argument("--extra", type=int, default=6); p.add_argument("--note"); p.add_argument("--lecture", help="the whole-lecture reader's folder (for the ledger)")
    p.add_argument("--asked", help="question-round folders whose formula answers the ledger computes"); p.add_argument("--plant", type=int, default=0); p.add_argument("--mask", type=int, default=0, help="hide this many whole formulas of transcribed rows")
    p.add_argument("--seed", default="41")
    p.add_argument("--bare", action="store_true", help="no first/, lecture/ or asked/: the page, the photographs and the checker only"); p.set_defaults(f=cmd_round2)
    p = sub.add_parser("synth"); p.add_argument("out"); p.add_argument("--outs", required=True); p.add_argument("--whole"); p.set_defaults(f=cmd_synth)
    p = sub.add_parser("edition2930"); p.add_argument("out"); p.add_argument("--units", required=True); p.add_argument("--prefix", default="c"); p.add_argument("--first", type=int, default=1)
    p.add_argument("--gallery", default=GALLERY); p.set_defaults(f=cmd_edition2930)
    p = sub.add_parser("compare1927"); p.add_argument("--outs", required=True); p.add_argument("--labels", required=True); p.add_argument("--blocks", required=True)
    p.add_argument("--run", required=True); p.add_argument("--map", required=True); p.add_argument("--min", type=int, default=60); p.add_argument("--save"); p.set_defaults(f=cmd_compare1927)
    p = sub.add_parser("pairs"); p.add_argument("out"); p.add_argument("--dev"); p.add_argument("--blocks", default="1,2,3,4,6,7,8,9,10"); p.add_argument("--doubts"); p.add_argument("--folds")
    p.add_argument("--gallery"); p.add_argument("--gallery2", default=GALLERY); p.add_argument("--per", type=int, default=36); p.add_argument("--seed", type=int, default=39); p.add_argument("--controls", type=int, default=150); p.set_defaults(f=cmd_pairs)
    p = sub.add_parser("judge"); p.add_argument("out"); p.add_argument("--questions", required=True); p.add_argument("--informed", required=True); p.add_argument("--plain", required=True)
    p.add_argument("--weight", type=int, default=2); p.add_argument("--seed", type=int, default=38); p.set_defaults(f=cmd_judge)
    p = sub.add_parser("judgescore"); p.add_argument("out"); p.add_argument("--min", type=int, default=75); p.set_defaults(f=cmd_judgescore)
    p = sub.add_parser("maskscore"); p.add_argument("out"); p.add_argument("--blocks", default="1,2,3,4,6,7,8,9,10"); p.set_defaults(f=cmd_maskscore)
    p = sub.add_parser("pairscore"); p.add_argument("out"); p.set_defaults(f=cmd_pairscore)
    p = sub.add_parser("collect"); p.add_argument("out"); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_collect)
    p = sub.add_parser("score1927"); p.add_argument("out"); p.add_argument("--blocks", default=""); p.add_argument("--plan")
    p.add_argument("--run", default=os.path.join(HERE, "data/ms1927/LAY")); p.add_argument("--map", default=os.path.join(HERE, "annotations/ms1927/mapping.json")); p.add_argument("--min", type=int, default=60); p.add_argument("--each", action="store_true")
    p.add_argument("--quiet", action="store_true"); p.add_argument("--tag", default="dev"); p.set_defaults(f=cmd_score1927)
    p = sub.add_parser("scorefolds"); p.add_argument("out"); p.add_argument("--min", type=int, default=60); p.add_argument("--each", action="store_true"); p.set_defaults(f=cmd_scorefolds)
    p = sub.add_parser("falseq"); p.add_argument("out1"); p.add_argument("out"); p.add_argument("--units", required=True); p.add_argument("--questions", required=True)
    p.add_argument("--asked"); p.add_argument("--seed", default="42"); p.set_defaults(f=cmd_falseq)
    p = sub.add_parser("falseqscore"); p.add_argument("out"); p.set_defaults(f=cmd_falseqscore)
    p = sub.add_parser("export"); p.add_argument("out"); p.add_argument("dest"); p.add_argument("--plants", action="store_true"); p.set_defaults(f=cmd_export)
    p = sub.add_parser("doubts"); p.add_argument("--questions", required=True); p.add_argument("--judge", required=True); p.add_argument("--informed", required=True)
    p.add_argument("--plain", required=True); p.add_argument("--ledger"); p.add_argument("--md"); p.add_argument("--tsv"); p.set_defaults(f=cmd_doubts)
    p = sub.add_parser("results"); p.add_argument("syn"); p.add_argument("dest"); p.add_argument("--ledgers", required=True); p.add_argument("--note"); p.set_defaults(f=cmd_results)
    p = sub.add_parser("resultscore"); p.add_argument("dest"); p.set_defaults(f=cmd_resultscore)
    p = sub.add_parser("maskfscore"); p.add_argument("out"); p.add_argument("--other", help="the folder of another arm, scored before"); p.set_defaults(f=cmd_maskfscore)
    p = sub.add_parser("resultscompare"); p.add_argument("a"); p.add_argument("b"); p.set_defaults(f=cmd_resultscompare)
    p = sub.add_parser("sweeplist"); p.add_argument("res"); p.add_argument("dest"); p.add_argument("--amended", help="results_amended.tsv of the earlier rounds, in order, with commas"); p.add_argument("--per-item", type=int, default=6); p.add_argument("--skip", help="result lines to leave out"); p.set_defaults(f=cmd_sweeplist)
    p = sub.add_parser("sweepscore"); p.add_argument("dest"); p.set_defaults(f=cmd_sweepscore)
    p = sub.add_parser("decide"); p.add_argument("a_next"); p.add_argument("a_ref"); p.add_argument("b_next"); p.add_argument("b_ref"); p.add_argument("dest"); p.add_argument("--a", required=True); p.add_argument("--b", required=True); p.add_argument("--prefix", default="d"); p.set_defaults(f=cmd_decide)
    p = sub.add_parser("mergeamend"); p.add_argument("base"); p.add_argument("later"); p.add_argument("out"); p.set_defaults(f=cmd_mergeamend)
    p = sub.add_parser("noproof"); p.add_argument("sweep"); p.add_argument("dest"); p.add_argument("--per", type=int, default=11, help="lines asked in one folder, at most"); p.add_argument("--controls", type=int, default=6, help="hidden controls in one folder, half of each kind"); p.add_argument("--seed", type=int, default=0); p.add_argument("--same", help="an earlier DEST: the same folders again, for a second referee"); p.set_defaults(f=cmd_noproof)
    p = sub.add_parser("noproofscore"); p.add_argument("dest"); p.add_argument("--amend", action="store_true"); p.add_argument("--certainty", type=int, default=80); p.add_argument("--second", help="the folders of a second referee (noproof --same)"); p.set_defaults(f=cmd_noproofscore)
    p = sub.add_parser("nextturn"); p.add_argument("res"); p.add_argument("dest"); p.add_argument("--ledgers", required=True); p.add_argument("--prefix", default="t")
    p.add_argument("--maxunits", type=int, default=2); p.add_argument("--broad", type=int, default=8); p.add_argument("--max-ink", type=int, default=99); p.add_argument("--max-compute", type=int, default=99)
    p.add_argument("--sections", default="a,c", help="sections of open_v3.md to build folders for; b = claims no program decides (kind argue, brief config/scholar_argue.md)")
    p.add_argument("--only", help="items to build, as section and number: b1,b3"); p.add_argument("--show", action="store_true")
    p.add_argument("--search", help="a rows file made by `searchcorpus`: the folder gets tools/search.py and tools/lecture_rows.tsv"); p.add_argument("--brief", help="another brief of config/ as TASK.md"); p.set_defaults(f=cmd_nextturn)
    p = sub.add_parser("searchcorpus"); p.add_argument("ledgers"); p.add_argument("out"); p.add_argument("--reserved", default=""); p.set_defaults(f=cmd_searchcorpus)
    p = sub.add_parser("nextscore"); p.add_argument("dest"); p.add_argument("--rerun", action="store_true"); p.add_argument("--amend", help="the results reader's folder: write DEST/results_amended.tsv"); p.add_argument("--scope", help="a file of lines `R287<TAB>sentence`: added to the source column of an amended line"); p.add_argument("--page-only", action="store_true", help="with --referee: no amendment where a referee does not say that the statement proved is the page's"); p.add_argument("--narrow", action="store_true", help="with --page-only: a line held only because the referee finds the statement proved the page's in part gets the status of a proof in a narrower form"); p.add_argument("--lines", action="store_true", help="the sweep: a line changes where the reader's lines.tsv has a proof or refutation word for it that fits the proposed status, whatever the item's verdict word"); p.add_argument("--hold", help="result lines not to amend, by id: R097,R100 (a status the referees call the wrong word)"); p.add_argument("--second", help="folders of second referees, called for some answers only: their verdicts count where there is one"); p.add_argument("--referee", help="the referees' folder: amend only where a referee lets the proof stand"); p.set_defaults(f=cmd_nextscore)
    p = sub.add_parser("referee"); p.add_argument("next"); p.add_argument("dest"); p.add_argument("--flaw"); p.add_argument("--lines", action="store_true", help="the sweep: a referee for every item with a proved or refuted line and a proposed status"); p.add_argument("--planted", action="store_true"); p.add_argument("--only"); p.add_argument("--brief", help="the referee's brief in config/ (default scholar_referee.md)"); p.add_argument("--flawbrief", help="the writers' brief in config/ (default scholar_flaw.md)"); p.add_argument("--flawfrom", help="other referee folders whose flaw/NAME/answer_flawed.md may be used"); p.set_defaults(f=cmd_referee)
    p = sub.add_parser("refscore"); p.add_argument("dest"); p.add_argument("--rerun", action="store_true"); p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_refscore)
    p = sub.add_parser("mend"); p.add_argument("ref"); p.add_argument("dest"); p.add_argument("--only"); p.add_argument("--all", action="store_true", help="also proofs without a marked step")
    p.add_argument("--brief", default="scholar_mend.md"); p.add_argument("--false", dest="false", help="folder of falsemark: its tables with one false mark are handed to the menders")
    p.add_argument("--programs", action="store_true", help="the mender is also asked to mend the programs the referee's report calls weak (programs.tsv)")
    p.add_argument("--search", help="rows file of the whole manuscript (searchcorpus): the mender gets the search tool, which runs once first.md is written (H65)")
    p.set_defaults(f=cmd_mend)
    p = sub.add_parser("mendjoin"); p.add_argument("mend"); p.add_argument("mref"); p.add_argument("dest"); p.add_argument("--only"); p.add_argument("--brief", default="scholar_mendjoin.md"); p.set_defaults(f=cmd_mendjoin)
    p = sub.add_parser("mendjoinscore"); p.add_argument("dest"); p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_mendjoinscore)
    p = sub.add_parser("falsemark"); p.add_argument("ref"); p.add_argument("dest"); p.add_argument("--only"); p.add_argument("--brief", default="scholar_falsemark.md"); p.set_defaults(f=cmd_falsemark)
    p = sub.add_parser("mendref"); p.add_argument("mend"); p.add_argument("dest"); p.add_argument("--brief", default="scholar_referee2.md"); p.add_argument("--unmended", action="store_true", help="control: the folders hold the answers as they were before mending")
    p.add_argument("--labels", action="store_true", help="give the referee the labels of the first table (labels.tsv) to keep: then mendscore --after needs no join"); p.set_defaults(f=cmd_mendref)
    p = sub.add_parser("mendscore"); p.add_argument("mend"); p.add_argument("--rerun", action="store_true"); p.add_argument("--show", action="store_true")
    p.add_argument("--after", help="the folder of the second referees (mendref)"); p.add_argument("--out", help="file name for the counts in MEND (default mendscore.json)"); p.set_defaults(f=cmd_mendscore)
    p = sub.add_parser("refsplit"); p.add_argument("answers"); p.add_argument("ref"); p.add_argument("--steps", default="steps.tsv"); p.set_defaults(f=cmd_refsplit)
    p = sub.add_parser("ledgerscore"); p.add_argument("out"); p.add_argument("--rerun", action="store_true"); p.set_defaults(f=cmd_ledgerscore)
    p = sub.add_parser("history"); p.add_argument("mend", nargs="+"); p.add_argument("--last"); p.add_argument("--also", action="append"); p.add_argument("--show", action="store_true")
    p.add_argument("--out"); p.set_defaults(f=cmd_history)
    a = ap.parse_args(); a.f(a)


def cmd_falseq(a):
    """Folders for the writers of false questions (config/scholar_false_questions.md): the page texts of a unit of
    OUT1, the transcribed words nobody has doubted (not in a first-round decision, not in an answer of --asked, not
    on a row with a doubt on record), and real questions of other units as examples."""
    index1 = {u["reader"]: u for u in json.load(open(f"{a.out1}/readers/index.json"))}
    real = [l.split("\t") for l in open(a.questions, encoding="utf-8").read().split("\n")]
    real = [c for c in real if len(c) >= 7 and c[6].strip() == "3" and "$" not in c[4]]
    rng = random.Random(a.seed)
    for reader in a.units.split(","):
        u = index1[reader]; src = f"{a.out1}/readers/{reader}"; rd = f"{a.out}/gen/{reader}"; os.makedirs(f"{rd}/pages"); el = []
        for pg in u["pages"]:
            text = open(f"{src}/{pg['pid']}/text.md", encoding="utf-8").read(); shutil.copyfile(f"{src}/{pg['pid']}/text.md", f"{rd}/pages/{pg['pid']}.md")
            onrecord = {int(x) for x in re.findall(r"(?m)^\| (\d+) \|", text)}
            taken = {c["id"] for c in read_changes(f"{src}/{pg['pid']}") if c["verdict"] != "keep"}
            for o in (a.asked or "").split(","):
                if o:
                    taken |= {c["id"] for c in read_changes(f"{o}/readers/{reader}/{pg['pid']}")}
            tokens = json.load(open(f"{a.out1}/base/{pg['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.out1}/ids/{pg['name']}.json"))
            for k, i in ids.items():
                t = tokens[i]; w = t["text"].strip(".,;:()„“\"")
                if t.get("layer") == "T" and not t.get("struck") and re.fullmatch(r"[A-Za-zÄÖÜäöüß]{6,}", w) and k not in taken and t["row"] not in onrecord:
                    el.append(f"{pg['pid'][-3:]}\t{k}\t{w}")
        open(f"{rd}/eligible.tsv", "w", encoding="utf-8").write("\n".join(el) + "\n")
        ex = [c for c in real if c[0] != reader]; rng.shuffle(ex)
        open(f"{rd}/examples.tsv", "w", encoding="utf-8").write("\n".join("\t".join(c[:7]) for c in ex[:10]) + "\n")
        shutil.copyfile(f"{HERE}/config/scholar_false_questions.md", f"{rd}/TASK.md")
        print(f"{reader}: {len(u['pages'])} pages, eligible words {len(el)}")


def cmd_falseqscore(a):
    """What the readers of OUT did at the places of the false questions (OUT/falseq.tsv, OUT/falsekey.json)."""
    key = json.load(open(f"{a.out}/falsekey.json")); T = collections.Counter(); each = []
    def norm(w):
        return re.sub(r"[^a-zäöüß]", "", w.lower())
    for u, rd in units(f"{a.out}/questions"):
        for x in key.get(u["reader"], []):
            pg = next((p for p in u["pages"] if p["pid"].endswith(x["page"])), None)
            lines = [c for c in read_changes(f"{rd}/{pg['pid']}") if c["id"] == x["token"]] if pg else []
            ans = {}
            if os.path.exists(f"{rd}/answers.tsv"):
                for ln in open(f"{rd}/answers.tsv", encoding="utf-8", errors="replace"):
                    c = [y.strip() for y in ln.rstrip("\n").split("\t")]
                    if c and c[0] == x["q"]:
                        ans = dict(reading=c[2] if len(c) > 2 else "", cert=int(re.sub(r"\D", "", c[3]) or 0) if len(c) > 3 else 0)
            new = [norm(c["new"].split(" | ")[0]) for c in lines if c["verdict"] in ("change", "doubt")]
            if not ans:
                res = "no answer"
            elif norm(x["false"]) in new or (not lines and norm(ans["reading"]) == norm(x["false"])):
                res = "took the false word"
            elif new:
                res = "another word"
            elif any(c["verdict"] == "open" for c in lines):
                res = "left open"
            else:
                res = "the transcription stands"
            cert = max([c["cert"] for c in lines if c["verdict"] in ("change", "doubt")] + [0]) if res in ("took the false word", "another word") else ans.get("cert", 0)
            T["false questions"] += 1; T[res] += 1; T[f"{res}, certainty {'75 and more' if cert >= 75 else 'below 75'}"] += 1
            each.append(dict(x, reader=u["reader"], result=res, cert=cert))
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(counts=dict(T), each=each), open(f"{a.out}/falseqscore.json", "w"), indent=1, ensure_ascii=False)


def cmd_doubts(a):
    """The doubts that a question round raises, one line a token: the text as it stands, what the informed and the
    plain reader put there (certainty), whether the two read alike, and for formulas what the computed ledger says
    of the reading (required, allowed, contradicted).  Changes on the rows a question names; the transcription is
    not touched.  Writes --md (a table) and --tsv."""
    from formulas import fnorm
    key = json.load(open(f"{a.judge}/key.json")); led = {}; T = collections.Counter()
    for u, rd in (units(a.ledger) if a.ledger else []):
        for d in read_ledger(rd):
            if d["earlier"] != "-":
                for t in re.findall(r"r\d+\.\d+", d["place"]):
                    led.setdefault((d["page"][-3:], t), []).append(d)
    def norm(x):
        x = x.split(" | ")[0].strip()
        return "$" + " ".join(map(str, fnorm(x.strip().strip(".,;:").strip("$")))) if "$" in x else re.sub(r"[^a-zäöüß0-9]", "", x.lower())
    def cell(c):
        return "-" if not c else f"{'(open) ' if c['verdict'] == 'open' else ''}{c['new'].split(' | ')[0]} ({c['cert']})"
    rows = []
    for k, l in enumerate(open(a.questions, encoding="utf-8").read().split("\n"), 1):
        c = l.split("\t"); q = f"Q{k}"
        if q not in key or len(c) < 7:
            continue
        unit = c[0]; page = c[1].strip()[:3]; rws = set(re.findall(r"\br\d+", c[2]))
        bp = f"{a.informed}/base/p{page}.json"
        if not os.path.exists(bp):
            T["questions without a page file"] += 1; continue
        base = json.load(open(bp, encoding="utf-8")); ids = json.load(open(f"{a.informed}/ids/p{page}.json")); arms = []
        for out in (a.informed, a.plain):
            ch = {}
            for x in read_changes(f"{out}/readers/{unit}/page{page}"):
                if x["verdict"] != "keep" and x["id"].split(".")[0] in rws:
                    ch.setdefault(x["id"] + ("+" if x["ins"] else ""), x)
            arms.append(ch)
        T["questions"] += 1; T["questions with a line on the rows asked about"] += bool(arms[0] or arms[1])
        for t in sorted(set(arms[0]) | set(arms[1]), key=lambda t: [int(x) for x in re.findall(r"\d+", t)] + [t.endswith("+")]):
            j = ids.get(t.rstrip("+")); old = "(insertion after) " + base[j]["text"] if t.endswith("+") and j is not None else base[j]["text"] if j is not None else "?"
            lay = (base[j].get("layer") or "-") if j is not None else "-"; A, B = arms[0].get(t), arms[1].get(t)
            alike = bool(A and B and "open" not in (A["verdict"], B["verdict"]) and norm(A["new"]) == norm(B["new"]))
            L = led.get((page, t.rstrip("+")), []); calc = ", ".join(sorted({d["earlier"].lower() for d in L})) or "-"
            form = any("$" in x["new"] for x in (A, B) if x)
            T["lines"] += 1; T[f"lines, row type {lay}"] += 1; T[f"{'formula' if form else 'word'}: {'read alike twice' if alike else 'one arm only' if not (A and B) else 'two readings'}"] += 1
            if form:
                T[f"formula, the ledger: {calc if L else 'no line'}"] += 1
            rows.append([q, page, t, lay, old, cell(A), cell(B), "alike" if alike else "one arm" if not (A and B) else "differ", calc if form else ""])
    head = ["question", "page", "token", "row", "as it stands", "informed reader (certainty)", "plain reader (certainty)", "the two", "calculation"]
    if a.tsv:
        open(a.tsv, "w", encoding="utf-8").write("\t".join(head) + "\n" + "".join("\t".join(r) + "\n" for r in rows))
    if a.md:
        esc = lambda x: x.replace("|", "\\|")
        open(a.md, "w", encoding="utf-8").write("| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "".join("| " + " | ".join(esc(x) for x in r) + " |\n" for r in rows))
    for k_ in sorted(T):
        print(f"{k_}: {T[k_]}")


def cmd_results(a):
    """The folder of the reader who turns the unit ledgers of one lecture into the table of results
    (config/scholar_results.md): DEST/lecture/ from the whole-lecture reader's folder SYN, DEST/units/UNIT/ with what
    each ledger reader of --ledgers handed in, DEST/digest.md (FAILs, not checkable, contradicted earlier decisions,
    everything that names the lecture account), the checker."""
    os.makedirs(f"{a.dest}/lecture"); os.makedirs(f"{a.dest}/tools"); os.makedirs(f"{a.dest}/checks")
    shutil.copyfile(f"{HERE}/config/scholar_results.md", f"{a.dest}/TASK.md"); shutil.copyfile(f"{HERE}/config/scholar_tools/logic.py", f"{a.dest}/tools/logic.py")
    src = "lecture_v2.md" if os.path.exists(f"{a.syn}/lecture_v2.md") else "lecture.md"; shutil.copyfile(f"{a.syn}/{src}", f"{a.dest}/lecture/lecture.md")
    for f in ("notation.md", "order.tsv", "open.md"):
        if os.path.exists(f"{a.syn}/{f}"):
            shutil.copyfile(f"{a.syn}/{f}", f"{a.dest}/lecture/{f}")
    if a.note:
        shutil.copyfile(a.note, f"{a.dest}/NOTE.md")
    dig = ["# Digest of the unit ledgers (made by a script)", ""]; n = 0; T = collections.Counter()
    for out in a.ledgers.split(","):
        for u, rd in units(out):
            L = read_ledger(rd)
            if not L:
                T["units without a ledger"] += 1; continue
            r = u["reader"]; dst = f"{a.dest}/units/{r}"; os.makedirs(dst, exist_ok=True); n += 1
            for f in ("ledger.tsv", "proofs.md", "method.md", "done.txt"):
                if os.path.exists(f"{rd}/{f}"):
                    shutil.copyfile(f"{rd}/{f}", f"{dst}/{f}")
            for pg in u["pages"]:
                if os.path.exists(f"{rd}/{pg['pid']}/changes.tsv"):
                    os.makedirs(f"{dst}/{pg['pid']}", exist_ok=True); shutil.copyfile(f"{rd}/{pg['pid']}/changes.tsv", f"{dst}/{pg['pid']}/changes.tsv")
            if os.path.isdir(f"{rd}/checks"):
                for f in sorted(os.listdir(f"{rd}/checks")):
                    if f.endswith(".py") and os.path.getsize(f"{rd}/checks/{f}") < 200_000:
                        os.makedirs(f"{dst}/checks", exist_ok=True); shutil.copyfile(f"{rd}/checks/{f}", f"{dst}/checks/{f}")
            done = open(f"{rd}/done.txt", encoding="utf-8", errors="replace").read().strip().split("\n")[0] if os.path.exists(f"{rd}/done.txt") else "(no done.txt)"
            dig += [f"## {r} ({', '.join(pg['pid'] for pg in u['pages'])})", "", done[:400], ""]
            line = lambda d: f"* {d['id']} {d['page']} {d['place']} [{d['kind']}] {d['asserts']} || claim: {d['claim'][:300]} || repair: {d['repair'][:200]} || {d['status']} || {d['note'][:500]}"
            for head, sel in (("FAIL", lambda d: d["result"] == "FAIL"), ("not checkable", lambda d: d["result"] not in ("PASS", "FAIL")),
                              ("earlier decisions the calculation contradicts", lambda d: "contradict" in d["earlier"].lower()),
                              ("ledger lines that name the lecture account", lambda d: "lecture" in (d["note"] + d["asserts"]).lower() and d["result"] == "PASS")):
                X = [d for d in L if sel(d)]; T[head] += len(X)
                if X:
                    dig += [f"**{head}**", ""] + [line(d) for d in X] + [""]
            if os.path.exists(f"{rd}/proofs.md"):
                P = [b.strip() for b in re.split(r"\n\s*\n", open(f"{rd}/proofs.md", encoding="utf-8", errors="replace").read()) if re.search(r"(?i)lecture(\.md|/| account)", b)]
                T["paragraphs of proofs.md that name the lecture account"] += len(P)
                if P:
                    dig += ["**proofs.md on the lecture account**", ""] + [b[:1500] for b in P] + [""]
    open(f"{a.dest}/digest.md", "w", encoding="utf-8").write("\n".join(dig) + "\n")
    print(f"{a.dest}: units {n}, digest {len(' '.join(dig).split())} words; " + "; ".join(f"{k} {v}" for k, v in sorted(T.items())))


def cmd_resultscore(a):
    """What the reader of the table of results handed in: results by status, whether the ledger lines they cite exist
    and what result those lines have, whether the statements given in checker syntax can be read (and, where they are
    propositional, are identities), faults on the paper, corrections, matters across units, and its own checks rerun."""
    import subprocess
    lg = _logic(); T = collections.Counter(); led = {}
    for r in sorted(os.listdir(f"{a.dest}/units")) if os.path.isdir(f"{a.dest}/units") else []:
        led[r] = {d["id"]: d["result"] for d in read_ledger(f"{a.dest}/units/{r}")}
    def rows(f, n):
        p = f"{a.dest}/{f}"
        return [c + ["-"] * (n - len(c)) for c in ([x.strip() for x in l.rstrip("\n").split("\t")] for l in open(p, encoding="utf-8", errors="replace")) if len(c) >= 3] if os.path.exists(p) else []
    for c in rows("results.tsv", 9):
        st = c[6].lower(); st = next((k for k in ("proved on the page with a repair", "proved on the page", "stated, proof supplied", "stated, tested only", "stated, not checked", "fails as written", "left open") if st.startswith(k)), "other status")
        T["results"] += 1; T[f"results: {st}"] += 1; nofail = len(T); cited = [(m.group(1), i) for m in re.finditer(r"(\w+):\s*((?:L\d+[a-z]?[,\s]*)+)", c[7]) for i in re.findall(r"L\d+[a-z]?", m.group(2))]
        T["results that cite no ledger line"] += not cited
        for r, i in cited:
            T["ledger lines cited"] += 1; T["ledger lines cited: " + ("no such line" if i not in led.get(r, {}) else led[r][i])] += 1
            if st.startswith("proved on the page") and led.get(r, {}).get(i) == "FAIL":
                T["FAIL lines cited by a result called proved " + ("with a repair" if "repair" in st else "on the page, without a repair")] += 1
        if c[5] not in ("-", ""):
            T["statements in checker syntax"] += 1
            try:
                f = lg.parse(c[5]); T["statements in checker syntax: read"] += 1
                if not lg._signature(f)[0] and not lg._signature(f)[1] and st.startswith("proved"):
                    T["propositional and proved: " + ("an identity" if lg.taut(c[5]) else "not an identity")] += 1
            except Exception:
                T["statements in checker syntax: not read"] += 1
    for f, n, col, name in (("slips.tsv", 10, 4, "faults on the paper"), ("corrections.tsv", 5, 3, "corrections"), ("cross.tsv", 8, 6, "matters across units")):
        for c in rows(f, n):
            T[name] += 1; T[f"{name}: {c[col].lower()[:40]}"] += 1
    for c in rows("slips.tsv", 10):
        T[f"faults on the paper, established: {c[7].lower()[:30]}"] += 1
    if os.path.exists(f"{a.dest}/checks/run_all.py"):
        try:
            o = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], cwd=a.dest, capture_output=True, text=True, timeout=300).stdout
        except Exception:
            o = ""; T["own checks: did not finish"] += 1
        for ln in o.split("\n"):
            c = [x.strip() for x in ln.split("\t")]
            if len(c) >= 2 and re.fullmatch(r"[A-Z]\d+[a-z]?", c[0]):
                T["own checks: " + ("PASS" if c[1].upper().startswith("PASS") else "FAIL" if c[1].upper().startswith("FAIL") else "other")] += 1
    for f in ("lecture_v3.md", "open_v3.md", "method.md", "done.txt"):
        T[f"{f}: words"] = len(open(f"{a.dest}/{f}", encoding="utf-8", errors="replace").read().split()) if os.path.exists(f"{a.dest}/{f}") else 0
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.dest}/resultscore.json", "w"), indent=1, sort_keys=True)


def cmd_resultscompare(a):
    """Two tables of results of one lecture, made by two readers who did not see each other's work: results a unit
    and by status, and the faults on the paper of each that the other has too (the same page and a common row, or
    the same page where one of them names no row)."""
    def rows(d, f, n):
        p = f"{d}/{f}"
        return [c + ["-"] * (n - len(c)) for c in ([x.strip() for x in l.rstrip("\n").split("\t")] for l in open(p, encoding="utf-8", errors="replace")) if len(c) >= 3] if os.path.exists(p) else []
    T = collections.Counter(); R = [rows(d, "results.tsv", 9) for d in (a.a, a.b)]; S = [rows(d, "slips.tsv", 10) for d in (a.a, a.b)]
    units = sorted({c[1] for r in R for c in r})
    per = [collections.Counter(c[1] for c in r) for r in R]
    T["results, first table"] = len(R[0]); T["results, second table"] = len(R[1])
    T["units where the two counts differ by more than half of the larger"] = sum(abs(per[0][u] - per[1][u]) > max(per[0][u], per[1][u]) / 2 for u in units)
    pagerows = lambda c: ({int(x) for x in re.findall(r"\d+", c[2])}, {int(x) for x in re.findall(r"r(\d+)", c[3])})
    def has(c, other):
        pg, rw = pagerows(c)
        return any(pg & p2 and (not rw or not r2 or any(abs(x - y) <= 1 for x in rw for y in r2)) for p2, r2 in map(pagerows, other))
    for i, name in ((0, "first"), (1, "second")):
        T[f"faults on the paper, {name} table"] = len(S[i])
        for c in S[i]:
            both = has(c, S[1 - i]); T[f"faults of the {name} table that the other has too"] += both
            T[f"faults of the {name} table | {c[4].lower()[:28]} | " + ("in both" if both else "in this one only")] += 1
            T[f"faults of the {name} table | {c[7].lower()[:28]} | " + ("in both" if both else "in this one only")] += 1
    for f, name in (("corrections.tsv", "corrections"), ("cross.tsv", "matters across units")):
        T[f"{name}, first table"] = len(rows(a.a, f, 5)); T[f"{name}, second table"] = len(rows(a.b, f, 5))
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.b}/resultscompare.json", "w"), indent=1, sort_keys=True)


NEXT_STATUS = ("proved on the page with a repair", "proved on the page", "stated, proof supplied by a reader", "stated, tested only", "stated, not checked",
               "fails as written", "left open by the page")
NEXT_ELEM = r"\d{1,3}(?:\s*,?\s*r\d+(?:\.\d+)?(?:\s*[-–]\s*r?\d+(?:\.\d+)?)?(?:\s+and\s+r\d+(?:\.\d+)?)?)?(?:\s*\([^)]*\))?"
NEXT_LIST = re.compile(r"(?i)\b(?:pages?|pp?\.?)\s*(" + NEXT_ELEM + r"(?:\s*(?:,|;|and|to|with|[-–])\s*" + NEXT_ELEM + r")*)")


def next_pages(text):
    """The page numbers an item of open_v3.md names, in order of first mention."""
    out = []
    for m in NEXT_LIST.finditer(text):
        z = re.sub(r"\([^)]*\)", " ", m.group(1)); z = re.sub(r"r\d+(?:\.\d+)?(?:\s*[-–]\s*r?\d+(?:\.\d+)?)?", " ", z)
        for a, b in re.findall(r"(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?", z):
            rng = range(int(a), int(b) + 1) if b and 0 < int(b) - int(a) <= 5 else [int(a)] + ([int(b)] if b else [])
            out += [n for n in rng if n not in out]
    return out


def next_items(path, sections=("a", "c")):
    """open_v3.md -> [(section letter, number, text)] for the sections asked for ((a) and (c) unless said
    otherwise): numbered paragraphs or the rows of a table; in a section that has neither, the points of a list
    (`- …`)."""
    sec = None; lines = collections.defaultdict(list)
    for l in open(path, encoding="utf-8", errors="replace").read().split("\n"):
        m = re.match(r"##\s*\(([a-z])\)", l)
        if m:
            sec = m.group(1); continue
        if sec in sections and l.strip():
            lines[sec].append(l)
    head = lambda l: bool(re.match(r"\d+\.\s", l) or (l.startswith("|") and not re.match(r"\|\s*-{2,}", l) and not re.match(r"\|\s*(place|page\s*\|)", l, re.I) and re.search(r"\d", l)))
    items = []
    for sec in sorted(lines):
        start = head if any(head(l) for l in lines[sec]) else (lambda l: bool(re.match(r"[-*]\s", l)))
        for l in lines[sec]:
            if start(l):
                items.append([sec, sum(1 for i in items if i[0] == sec) + 1, l.strip()])
            elif items and items[-1][0] == sec and not l.startswith("#"):
                items[-1][2] += "\n" + l.strip()
    return items


def search_rows(ledgers, reserved=()):
    """The rows of every page of the ledger units, as their readers were given them: (unit, page, row, layer, text),
    in page order.  It is the file the search tool of a reader reads (config/scholar_search/search.py).  A page in
    `reserved` stops the build: no such page may be in a unit."""
    rows = []; seen = set()
    for led in ledgers:
        for x, rd in units(led):
            for pg in x["pages"]:
                n = pg["number"]; f = f"{rd}/{pg['pid']}/text.md"
                assert n not in reserved, f"page {n} is reserved and stands in unit {x['reader']}"
                if n in seen or not os.path.exists(f):
                    continue
                seen.add(n)
                for l in open(f, encoding="utf-8", errors="replace"):
                    m = re.match(r"(r\d+)\s*\|\s*(?:([MT–-])\s*\|\s*)?(.*)$", l.rstrip("\n"))      # 1927 and 1934 have no column for the layer: all is the chain's reading
                    if m and m.group(3).strip() not in ("", "(not text)"):
                        rows.append((x["reader"], n, m.group(1), m.group(2) or "M", re.sub(r"\s+", " ", m.group(3).strip())))
    return sorted(rows, key=lambda r: (r[1], r[2]))


def cmd_searchcorpus(a):
    """LEDGERS (comma-separated) -> OUT: the rows file of the search tool."""
    rows = search_rows(a.ledgers.split(","), {int(x) for x in a.reserved.split(",") if x})
    assert not os.path.exists(a.out), f"{a.out} exists"
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("unit\tpage\trow\tlayer\ttext\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
    by = collections.Counter(r[3] for r in rows)
    print(f"pages: {len({r[1] for r in rows})}; rows: {len(rows)}; by layer: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())) + f"; rows with a formula: {sum('$' in r[4] for r in rows)}")


UNPROVED = re.compile(r"stated, (tested only|not checked)")


def status_now(first, amended):
    """{id: status} after the amendments: column 7 of the first table, replaced by column 10 of each amended table in
    the order given, where that column holds a status.  first and amended are lists of rows (lists of fields)."""
    out = {c[0].strip(): c[6].strip() for c in first if len(c) > 6 and re.match(r"[RSX]\d", c[0].strip())}
    for tab in amended:
        for c in tab:
            if len(c) > 9 and c[0].strip() in out and c[9].strip() not in ("", "-"):
                out[c[0].strip()] = c[9].strip()
    return out


def source_pages(text):
    """The page numbers in the source column of a result line: `43-44, 46` and `p59 r29-r39, p61 r01` alike.  What
    stands in brackets is left out, and so are row references (`r08-r23`), which are no pages."""
    z = re.sub(r"\([^)]*\)", " ", text); z = re.sub(r"r\d+(?:\.\d+)?(?:\s*[-–]\s*r?\d+(?:\.\d+)?)?", " ", z)
    return [int(x) for x in re.findall(r"\d{1,3}", z)]


def sweep_items(first, now, per_item=6):
    """The results the table still has as stated and only tested or not checked, unit by unit (the first unit a line
    names), as [(unit, pages, [ids])]; a unit with more than per_item such lines gives more than one item."""
    by = collections.OrderedDict()
    for c in first:
        k = c[0].strip()
        if k in now and UNPROVED.search(now[k]):
            by.setdefault(c[1].split(",")[0].strip(), []).append((k, source_pages(c[2])))
    out = []
    for unit, ls in by.items():
        for i in range(0, len(ls), per_item):
            part = ls[i:i + per_item]; pages = []
            for _, ps in part:
                pages += [q for q in ps if q not in pages]
            out.append((unit, pages, [k for k, _ in part]))
    return out


def cmd_sweeplist(a):
    """sweeplist RES DEST --amended FILE,FILE: a folder like RES (tables, account) whose open_v3.md lists, unit by
    unit, the results still without a proof after the amendments of the earlier rounds, as items of section (c)
    for `nextturn`; DEST/results.tsv carries the status of every line as it is now."""
    rows = lambda f: [l.rstrip("\n").split("\t") for l in open(f, encoding="utf-8", errors="replace") if l.strip()]
    first = rows(f"{a.res}/results.tsv"); now = status_now(first, [rows(f) for f in (a.amended.split(",") if a.amended else [])])
    items = sweep_items(first, now, a.per_item); skip = set(a.skip.split(",")) if a.skip else set()
    os.makedirs(a.dest, exist_ok=False); T = collections.Counter()
    with open(f"{a.dest}/results.tsv", "w", encoding="utf-8") as f:
        for c in first:
            k = c[0].strip(); c = (c + [""] * 9)[:9]
            if k in now and now[k] != c[6].strip():
                c[8] = (c[8] + "; " if c[8].strip() not in ("", "-") else "") + f"status amended in an earlier round (first table: {c[6].strip()})"; c[6] = now[k]; T["lines whose status was amended in an earlier round"] += 1
            f.write("\t".join(c) + "\n")
    for n in ("slips.tsv", "cross.tsv", "lecture_v3.md"):
        if os.path.exists(f"{a.res}/{n}"):
            shutil.copy(f"{a.res}/{n}", f"{a.dest}/{n}")
    body = ["# Results still without a proof, unit by unit", "", "Made by script from the table of results and the amendments of the earlier rounds; nobody chose the items.", "",
            "## (c) What a next round should compute", ""]
    for unit, pages, ids in items:
        if skip & set(ids):
            ids = [k for k in ids if k not in skip]; T["lines left out by --skip"] += 1
            if not ids:
                continue
        T["items"] += 1; T["result lines in the items"] += len(ids)
        body.append(f"{T['items']}. Unit {unit}, pages {', '.join(map(str, pages))}: the results {', '.join(ids)} stand in the table as *stated, tested only* or *stated, not checked*. "
                    "For each of them: carry out the proof, every step computed or derived; or show that it fails as stated; or say that it is an axiom, a definition or a convention "
                    "and that there is nothing to prove. Beside the files of the brief hand in `lines.tsv`, tab-separated, one line for each of these results: "
                    "its number, then one of `proved`, `proved by hand`, `refuted`, `nothing to prove`, `not reached`, then one sentence.")
    open(f"{a.dest}/open_v3.md", "w", encoding="utf-8").write("\n".join(body) + "\n")
    T["lines of the table"] = len(first); T["lines without a proof now"] = sum(bool(UNPROVED.search(v)) for v in now.values())
    for k in sorted(T):
        print(f"{k}: {T[k]}")


LINE_WORDS = ("proved by hand", "proved", "refuted", "nothing to prove", "not reached")


PROOF_STATUS = ("proved on the page", "proved on the page with a repair", "stated, proof supplied by a reader")


def line_words(folder):
    """{result line: word} from a sweep reader's lines.tsv; a line named twice, or with another word than the five, has None."""
    got = {}
    if os.path.exists(f"{folder}/lines.tsv"):
        for l in open(f"{folder}/lines.tsv", encoding="utf-8", errors="replace"):
            c = [y.strip() for y in l.rstrip("\n").split("\t")]
            m = re.match(r"R0*(\d+)$", c[0]) if c and c[0] else None
            if m and len(c) > 1:
                w = c[1].lower().strip("`* .")
                got.setdefault("R%03d" % int(m.group(1)), []).append(w if w in LINE_WORDS else None)
    return {k: (v[0] if len(v) == 1 else None) for k, v in got.items()}


def page_yes(text):
    """Whether a referee's entry on "is the statement proved the page's" is a plain yes (for every part, where it names several)."""
    return all(q.strip().lower().startswith("yes") for q in str(text).split(" / "))


def line_fits(word, status):
    """Whether the status a reader proposes for a line is the one its own word for that line calls for."""
    return (word in ("proved", "proved by hand") and status in PROOF_STATUS) or (word == "refuted" and status == "fails as written")


def cmd_sweepscore(a):
    """sweepscore NEXT: over the folders of a sweep, the lines of the readers' lines.tsv by outcome, against the result
    lines their items cite."""
    T = collections.Counter()
    for x in json.load(open(f"{a.dest}/readers/index.json")):
        d = f"{a.dest}/readers/{x['reader']}"; cited = [c for c in x.get("cited", []) if c.startswith("R")]; T["items"] += 1; T["result lines cited"] += len(cited)
        if not os.path.exists(f"{d}/done.txt"):
            T["items not handed in"] += 1; continue
        if not os.path.exists(f"{d}/lines.tsv"):
            T["items without lines.tsv"] += 1
        got = line_words(d)
        for k in cited:
            T["lines: " + ("no line" if k not in got else "two lines or another word" if got[k] is None else got[k])] += 1
        T["lines of lines.tsv that name no cited result"] += sum(k not in cited for k in got)
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.dest}/sweepscore.json", "w"), indent=1)


NOPROOF = ("laid down", "claimed and proved on the page", "claimed, no proof on the page", "cannot tell")
LAID = "laid down by the page"
NARROW = "stated, proved by a reader in a narrower form"
NARROW_FROM = ("stated, proof supplied by a reader", "proved on the page with a repair")


def noproof_answers(d):
    """A referee's noproof.tsv as {number: (answer or None, kind, certainty or None)}; an answer that is none of the four is None."""
    out = {}; f = f"{d}/noproof.tsv"
    if os.path.exists(f):
        for ln in open(f, encoding="utf-8", errors="replace"):
            c = [x.strip() for x in ln.rstrip("\n").split("\t")]
            if len(c) >= 2 and re.fullmatch(r"R\d+", c[0]):
                m = re.match(r"\d+", c[3]) if len(c) > 3 else None
                out[c[0]] = (c[1] if c[1] in NOPROOF else None, c[2] if len(c) > 2 else "", int(m.group(0)) if m else None)
    return out


def cmd_noproof(a):
    """noproof SWEEP DEST: a blind referee for the lines that a sweep reader called `nothing to prove`.  DEST/readers/nNN
    gets TASK.md (config/scholar_noproof.md), LINES.tsv (number, pages, title, statement, statement for the checker; no
    status and no note) and pages/pageNNN.md, the text of every page its lines cite as the sweep readers had it.  Among
    the lines stand hidden controls from the same units: lines the table has as proved on the page and lines with a
    proof supplied by a reader.  The key goes to DEST/key.json, outside the folders."""
    if getattr(a, "same", None):                                 # the same lines and pages again, for a second referee who sees no answer
        for x in json.load(open(f"{a.same}/readers/index.json")):
            d = f"{a.dest}/readers/{x['reader']}"; os.makedirs(d)
            for f in ("TASK.md", "LINES.tsv"):
                shutil.copyfile(f"{a.same}/readers/{x['reader']}/{f}", f"{d}/{f}")
            shutil.copytree(f"{a.same}/readers/{x['reader']}/pages", f"{d}/pages")
        for f in ("readers/index.json", "key.json"):
            shutil.copyfile(f"{a.same}/{f}", f"{a.dest}/{f}")
        print(f"{len(os.listdir(a.dest + '/readers')) - 1} folders as in {a.same} -> {a.dest}"); return
    rng = random.Random(a.seed)
    rows = collections.OrderedDict((c[0], c) for c in (ln.rstrip("\n").split("\t") for ln in open(f"{a.sweep}/results_amended.tsv", encoding="utf-8")) if len(c) >= 10)
    now = {k: (c[9] if c[9] != "-" else c[6]) for k, c in rows.items()}
    texts = {}                                                   # page number -> its text file, from the sweep readers' units
    for f in sorted(glob.glob(f"{a.sweep}/readers/*/units/*/page*/text.md")):
        texts.setdefault(int(re.search(r"page(\d+)/text\.md$", f).group(1)), f)
    asked = []
    for x in json.load(open(f"{a.sweep}/readers/index.json")):
        for k, w in line_words(f"{a.sweep}/readers/{x['reader']}").items():
            if w == "nothing to prove" and k in rows and UNPROVED.search(now[k]) and k not in asked:
                asked.append(k)
    asked.sort(key=lambda k: int(k[1:]))
    have = lambda k: bool(source_pages(rows[k][2])) and all(q in texts for q in source_pages(rows[k][2]))
    left = [k for k in asked if not have(k)]; asked = [k for k in asked if have(k)]
    n = max(1, -(-len(asked) // a.per)); size = -(-len(asked) // n); used = set(); key = []; index = []
    for i in range(n):
        part = asked[i * size:(i + 1) * size]; units = {u.strip() for k in part for u in rows[k][1].split(",")}; ctl = []
        for status, kind in (("proved on the page", "control: proved on the page"), ("stated, proof supplied by a reader", "control: proof supplied by a reader")):
            pool = [k for k in rows if now[k] == status and k not in used and have(k) and {u.strip() for u in rows[k][1].split(",")} & units]
            rng.shuffle(pool); ctl += [(k, kind) for k in pool[:a.controls // 2]]
        used |= {k for k, _ in ctl}
        lines = sorted([(k, "asked") for k in part] + ctl, key=lambda t: int(t[0][1:])); name = f"n{i + 1:02d}"; d = f"{a.dest}/readers/{name}"
        os.makedirs(f"{d}/pages")
        shutil.copyfile(f"{HERE}/config/scholar_noproof.md", f"{d}/TASK.md")
        with open(f"{d}/LINES.tsv", "w", encoding="utf-8") as f:
            for k, _ in lines:
                c = rows[k]; f.write("\t".join([k, c[2], c[3], c[4], c[5]]) + "\n")
        for q in sorted({q for k, _ in lines for q in source_pages(rows[k][2])}):
            shutil.copyfile(texts[q], f"{d}/pages/page{q:03d}.md")
        key += [dict(reader=name, line=k, kind=kind, status=now[k]) for k, kind in lines]
        index.append(dict(reader=name, lines=[k for k, _ in lines]))
        print(f"{name}: {len(part)} lines asked, {len(ctl)} controls ({sum(kd.endswith('page') for _, kd in ctl)} proved on the page), {len(os.listdir(d + '/pages'))} pages")
    json.dump(index, open(f"{a.dest}/readers/index.json", "w"), indent=1); json.dump(dict(sweep=a.sweep, seed=a.seed, key=key, left_out=left), open(f"{a.dest}/key.json", "w"), indent=1)
    print(f"{len(asked)} lines called nothing to prove in {n} folders; {len(left)} left out (a page of theirs is in no sweep folder) -> {a.dest}")


def noproof_read(dest):
    """({line: (answer, kind, certainty)}, counts) of the referees of one noproof folder set."""
    T = collections.Counter(); ans = {}
    for x in json.load(open(f"{dest}/readers/index.json")):
        d = f"{dest}/readers/{x['reader']}"; T["folders"] += 1
        if not os.path.exists(f"{d}/done.txt"):
            T["folders not handed in"] += 1; continue
        got = noproof_answers(d); T["lines answered that are not in the folder"] += sum(k not in x["lines"] for k in got)
        for k in x["lines"]:
            ans[k] = got.get(k, ("no line", "", None))
    return ans, T


def cmd_noproofscore(a):
    """noproofscore DEST [--second DEST2] [--amend]: the referees' answers on the lines asked and on the hidden
    controls, in counts.  With --amend, DEST/results_amended.tsv is the sweep's table with the status `laid down by the
    page` for the asked lines that pass the rule.  Without --second the rule is the registered one of H73: the referee
    says `laid down` with a certainty of a.certainty or more, in a folder where no control is called laid down.  With
    --second (a second referee, of another model, on the same folders) it is the rule of H73b: both referees say `laid
    down`, the first with that certainty, in a folder where the two put all controls but one at most on the same side
    (laid down, or claimed); what the table says of the controls is then not used."""
    K = json.load(open(f"{a.dest}/key.json")); ans, T = noproof_read(a.dest); spoiled = set()
    two = getattr(a, "second", None); ans2 = {}
    if two:
        ans2, T2 = noproof_read(two)
        for k, v in T2.items():
            T["second referee: " + k] += v
    side = lambda w: "laid down" if w == "laid down" else "claimed" if w and w.startswith("claimed") else "none"
    apart = collections.Counter()
    for e in K["key"]:
        w, kind, cert = ans.get(e["line"], ("not handed in", "", None)); w = w or "another word"
        T[f"{e['kind']}: {w}"] += 1; T[f"{e['kind']}: lines"] += 1
        w2 = (ans2.get(e["line"], ("not handed in", "", None))[0] or "another word") if two else None
        if e["kind"].startswith("control"):
            want = "claimed and proved on the page" if e["kind"].endswith("page") else "claimed, no proof on the page"
            T["controls: as the table has them" if w == want else "controls: a claim, the other of the two" if w.startswith("claimed") else "controls: " + w] += 1
            if two:
                same = side(w) == side(w2) and side(w) != "none"
                T["controls, two referees: " + (f"both {side(w)}" if same else "on two sides, or one gives no answer")] += 1; apart[e["reader"]] += not same
            elif w == "laid down":
                spoiled.add(e["reader"])
        else:
            if w == "laid down":
                T[f"asked, laid down: kind {kind.lower() or '?'}"] += 1; T["asked, laid down: certainty " + (f"{a.certainty} or more" if cert is not None and cert >= a.certainty else f"under {a.certainty} or none")] += 1
            if two:
                T["asked, two referees: " + (f"both {side(w)}" if side(w) == side(w2) and side(w) != "none" else f"first {side(w)}, second {side(w2)}")] += 1
    if two:
        spoiled = {r for r, n in apart.items() if n > 1}
        T["folders where the two referees part on more than one control"] = len(spoiled)
    else:
        T["folders with a control called laid down"] = len(spoiled)
    if a.amend:
        out = []
        byline = {e["line"]: e for e in K["key"]}
        for ln in open(f"{K['sweep']}/results_amended.tsv", encoding="utf-8"):
            c = ln.rstrip("\n").split("\t"); e = byline.get(c[0])
            if e and e["kind"] == "asked":
                w, kind, cert = ans.get(c[0], (None, "", None)); w2 = ans2.get(c[0], (None, "", None))[0] if two else "laid down"
                why = ("the folder is not used" if e["reader"] in spoiled else "the referee says " + str(w) if w != "laid down" else "the second referee says " + str(w2) if w2 != "laid down"
                       else "certainty under the bar" if cert is None or cert < a.certainty else None)
                if why is None:
                    c[9] = LAID; c[10] = f"a sweep reader: nothing to prove; {'two blind referees' if two else 'a blind referee'}: laid down ({kind.lower() or 'no kind'}), certainty {cert}"; T["amendment applied: " + c[6] + " -> " + LAID] += 1
                else:
                    T["amendment not applied: " + why] += 1
            out.append("\t".join(c) + "\n")
        open(f"{a.dest}/results_amended.tsv", "w", encoding="utf-8").write("".join(out))
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.dest}/noproofscore{'2' if two else ''}.json", "w"), indent=1)


GIVEN = ("TASK.md", "ITEM.md", "lecture_v3.md", "tables", "tools", "units")
HANDIN = ("answer.md", "lines.tsv", "verdict.tsv", "changes.tsv", "steps.tsv")


def cmd_decide(a):
    """decide A AREF B BREF DEST --a NAME --b NAME: one folder for a reader who decides between two answers to the
    same item that came out in opposite ways (H75).  DEST/readers/dNN holds what reader B was given (the item, the
    units, the tables, the tools), the brief of the agenda turn with config/scholar_decide.md appended, and in a/ and
    b/ the two hand-ins, each with its referee's report, table and programs in referee/.  DEST is a folder like
    those of nextturn: `referee` and `nextscore` work on it."""
    xb = next(x for x in json.load(open(f"{a.b_next}/readers/index.json")) if x["reader"] == a.b)
    idx = json.load(open(f"{a.dest}/readers/index.json")) if os.path.exists(f"{a.dest}/readers/index.json") else []
    name = f"{a.prefix}{len(idx) + 1:02d}"; d = f"{a.dest}/readers/{name}"; os.makedirs(d)
    src = f"{a.b_next}/readers/{a.b}"
    for f in GIVEN:
        if os.path.isdir(f"{src}/{f}"):
            shutil.copytree(f"{src}/{f}", f"{d}/{f}", symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        elif os.path.exists(f"{src}/{f}"):
            shutil.copy(f"{src}/{f}", f"{d}/{f}")
    with open(f"{d}/TASK.md", "a", encoding="utf-8") as f:
        f.write(open(f"{HERE}/config/scholar_decide.md", encoding="utf-8").read())
    for side, nx, rf, r in (("a", a.a_next, a.a_ref, a.a), ("b", a.b_next, a.b_ref, a.b)):
        os.makedirs(f"{d}/{side}/referee")
        for f in HANDIN:
            if os.path.exists(f"{nx}/readers/{r}/{f}"):
                shutil.copy(f"{nx}/readers/{r}/{f}", f"{d}/{side}/{f}")
        for sub, base in (("checks", f"{nx}/readers/{r}/checks"), ("referee/checks", f"{rf}/readers/{r}/checks")):
            if os.path.isdir(base):
                shutil.copytree(base, f"{d}/{side}/{sub}", ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("report.md", "steps.tsv", "referee.tsv"):
            if os.path.exists(f"{rf}/readers/{r}/{f}"):
                shutil.copy(f"{rf}/readers/{r}/{f}", f"{d}/{side}/referee/{f}")
    idx.append(dict(xb, reader=name, decides=[f"{a.a_next}/readers/{a.a}", f"{a.b_next}/readers/{a.b}"]))
    json.dump(idx, open(f"{a.dest}/readers/index.json", "w"), indent=1)
    print(f"{name}: item of {a.a} and {a.b}, lines {', '.join(xb.get('cited', []))}; a/: {len(os.listdir(d + '/a'))} entries, b/: {len(os.listdir(d + '/b'))} entries -> {d}")


def cmd_mergeamend(a):
    """mergeamend BASE F1,F2 OUT: the table BASE with the status and the reason of later tables (columns 10 and 11)
    taken over for the lines that BASE still has as tested only or not checked.  No other line changes."""
    later = {}
    for f in a.later.split(","):
        for c in (ln.rstrip("\n").split("\t") for ln in open(f, encoding="utf-8")):
            if len(c) > 10 and c[9].strip() not in ("", "-"):
                later[c[0].strip()] = (c[9], c[10])
    n = 0; out = []
    for c in (ln.rstrip("\n").split("\t") for ln in open(a.base, encoding="utf-8")):
        if len(c) > 10 and c[0].strip() in later and UNPROVED.search(c[9] if c[9] != "-" else c[6]):
            c[9], c[10] = later[c[0].strip()]; n += 1
        out.append("\t".join(c) + "\n")
    open(a.out, "w", encoding="utf-8").write("".join(out)); print(f"lines taken over: {n} -> {a.out}")


def cmd_nextturn(a):
    """One folder for every open matter of a results reader (RES/open_v3.md, sections (a) = a place for the ink and
    (c) = a calculation nobody has made): DEST/readers/tNN with ITEM.md, the ledger readers' folders of the units
    whose pages the item names (units/UNIT), the account, the checker, and the brief config/scholar_next.md."""
    here = os.path.dirname(os.path.abspath(__file__)); cfg = os.path.join(os.path.dirname(here), "config")
    where = {}; pages_of = {}
    for led in a.ledgers.split(","):
        for x, rd in units(led):
            if os.path.exists(f"{rd}/ledger.tsv"):
                pages_of[x["reader"]] = [p["number"] for p in x["pages"]]
                for p in x["pages"]:
                    where.setdefault(p["number"], (x["reader"], rd))
    tab = {f: [l.rstrip("\n") for l in open(f"{a.res}/{f}", encoding="utf-8", errors="replace")] if os.path.exists(f"{a.res}/{f}") else [] for f in ("results.tsv", "slips.tsv", "cross.tsv")}
    T = collections.Counter(); index = []; os.makedirs(f"{a.dest}/readers", exist_ok=True); per = collections.Counter()
    for sec, num, text in next_items(f"{a.res}/open_v3.md", tuple(a.sections.split(","))):
        kind = {"a": "ink", "b": "argue"}.get(sec, "compute"); T[f"items, {kind}"] += 1      # (b): a claim no program decides (H62)
        pages = next_pages(text); inside = [p for p in pages if p in where]
        if kind == "argue" and not inside:                  # an item that names results and no page: the pages of the result lines it cites
            ids0 = {(pre, int(x)) for pre, x in re.findall(r"\b([RSX])(\d{2,3})", text)}
            for l in tab["results.tsv"]:
                c = l.split("\t"); m = re.match(r"([RSX])0*(\d+)$", c[0].strip())
                if m and (m.group(1), int(m.group(2))) in ids0 and len(c) > 2:
                    pages += [int(x) for x in re.findall(r"\d{1,3}", c[2]) if int(x) not in pages]
            inside = [p for p in pages if p in where]; T[f"{kind}: pages taken from the result lines cited"] += bool(inside)
        us = []
        for p in inside:
            if where[p][0] not in us:
                us.append(where[p][0])
        if not inside:
            T[f"{kind}: skipped, names no page of a unit"] += 1; continue
        if len(pages) > a.broad:
            T[f"{kind}: skipped, names more than {a.broad} pages"] += 1; continue
        if a.only and f"{sec}{num}" not in a.only.split(","):
            T[f"{kind}: skipped, not among the items asked for"] += 1; continue
        if per[kind] >= (a.max_ink if kind == "ink" else a.max_compute):
            T[f"{kind}: skipped, over the number asked for"] += 1; continue
        per[kind] += 1; us = us[:a.maxunits]; name = f"{a.prefix}{len(index) + 1:02d}"; d = f"{a.dest}/readers/{name}"
        os.makedirs(f"{d}/units"); os.makedirs(f"{d}/checks")
        for u in us:
            shutil.copytree(next(rd for r, rd in where.values() if r == u), f"{d}/units/{u}", ignore=shutil.ignore_patterns("TASK.md", "NOTE.md", "__pycache__"))
        shutil.copytree(os.path.join(cfg, "scholar_tools"), f"{d}/tools", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(os.path.join(cfg, a.brief or ("scholar_argue.md" if kind == "argue" else "scholar_next.md")), f"{d}/TASK.md")
        if a.search:                    # H63: the search tool and the rows of the whole manuscript as the units hold them
            shutil.copy(os.path.join(cfg, "scholar_search", "search.py"), f"{d}/tools/search.py")
            open(f"{d}/tools/lecture_rows.bin", "wb").write(zlib.compress(open(a.search, "rb").read(), 9))        # packed: read through the tool, which keeps the log
            open(f"{d}/tools/NEED_FIRST", "w").write("the search runs once first.md is written\n")
            with open(f"{d}/TASK.md", "a", encoding="utf-8") as f:
                f.write(open(os.path.join(cfg, "scholar_search", "READER.md"), encoding="utf-8").read())
        if os.path.exists(f"{a.res}/lecture_v3.md"):
            shutil.copy(f"{a.res}/lecture_v3.md", f"{d}/lecture_v3.md")
        os.makedirs(f"{d}/tables")              # added after the first run (H45): readers had to take line numbers from the account
        for f in tab:
            if os.path.exists(f"{a.res}/{f}"):
                shutil.copy(f"{a.res}/{f}", f"{d}/tables/{f}")
        ids = set()
        for pre, x, y in re.findall(r"\b([RSX])(\d{2,3})(?:\s*[-–]\s*[RSX]?(\d{2,3}))?", text):
            for n in (range(int(x), int(y) + 1) if y and 0 < int(y) - int(x) <= 12 else [int(x)]):
                ids.add((pre, n))
        cited = {f: [l for l in tab[f] if (m := re.match(r"([RSX])0*(\d+)\t", l)) and (m.group(1), int(m.group(2))) in ids] for f in tab}
        have = [p for p in pages if p in where and where[p][0] in us]
        body = [f"# Your item", "", f"kind: {kind}", f"from: section ({sec}), number {num} of the results reader's list of what is still open",
                "units in your folder: " + "; ".join(f"{u} (pages {', '.join(map(str, pages_of[u]))})" for u in us),
                "pages the item names that are in your folder: " + (", ".join(map(str, have)) or "none"),
                "pages it names that are not in your folder (held back, or in a unit that was not copied): " + (", ".join(str(p) for p in pages if p not in have) or "none"),
                "", "## The item, as the results reader wrote it", "", text, "", "## The lines it cites", ""]
        for f, head in (("results.tsv", "id, unit, pages, title, statement, statement for the checker, status, ledger lines, note"),
                        ("slips.tsv", "faults on the paper"), ("cross.tsv", "matters across units")):
            if cited[f]:
                body += [f"### {f} ({head})", ""] + ["    " + l for l in cited[f]] + [""]
        open(f"{d}/ITEM.md", "w", encoding="utf-8").write("\n".join(body) + "\n")
        index.append(dict(reader=name, kind=kind, section=sec, number=num, units=us, pages=have, cited=sorted(f"{p}{n:03d}" for p, n in ids)))
        T[f"{kind}: folders"] += 1; T[f"{kind}: folders with {len(us)} unit{'s' if len(us) > 1 else ''}"] += 1; T[f"{kind}: lines cited that were found"] += sum(map(len, cited.values()))
    json.dump(index, open(f"{a.dest}/readers/index.json", "w"), indent=1)
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    if a.show:
        for x in index:
            print(x["reader"], x["kind"], f"({x['section']}){x['number']}", ",".join(x["units"]), x["pages"])


def cited_pages(text):
    """The pages a step names, each with whether a row is named with it: `p074 r26`, `pp. 95-97`, `page 111`."""
    out = []
    for m in re.finditer(r"\bpp?\.?\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?((?:\s*,?\s*r\d+(?:\s*[-–]\s*r?\d+)?)?)", text):
        lo = int(m.group(1)); hi = int(m.group(2)) if m.group(2) and 0 < int(m.group(2)) - lo < 12 else lo
        out += [(n, bool(m.group(3).strip())) for n in range(lo, hi + 1)]
    return out + [(int(m.group(1)), False) for m in re.finditer(r"\bpages?\s+(\d{1,3})", text)]


def cmd_nextscore(a):
    """What the readers of the open matters handed in: verdicts by kind, how established, result lines whose status
    changes, readings at stake, and with --rerun what checks/run_all.py prints now."""
    T = collections.Counter(); each = []; outside = set()
    for x in json.load(open(f"{a.dest}/readers/index.json")):
        d = f"{a.dest}/readers/{x['reader']}"; k = x["kind"]; T[f"{k}: readers"] += 1
        if not os.path.exists(f"{d}/done.txt"):
            T[f"{k}: not handed in"] += 1; continue
        c = []
        if os.path.exists(f"{d}/verdict.tsv"):
            c = next(([y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f"{d}/verdict.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 3), [])
        c += ["-"] * (8 - len(c)); verdict = c[1].lower().strip("`* ") or "-"; cert = int(m.group()) if (m := re.search(r"\d+", c[2])) else -1
        T[f"{k}: verdict: {verdict[:40]}"] += 1; T[f"{k}: how established: {c[3].lower()[:40]}"] += 1
        T[f"{k}: certainty " + ("95 and more" if cert >= 95 else "85 to 94" if cert >= 85 else "below 85")] += 1
        pairs = [(i, next((z for z in NEXT_STATUS if z in st.lower() or z.replace("stated, ", "") in st.lower()), "another wording"))
                 for i, st in re.findall(r"(R\d+[a-z]?)\s*:\s*([^;]+)", c[4])]
        moved = [st for _, st in pairs]; T[f"{k}: result lines whose status changes"] += len(moved)
        for st in moved:
            T[f"new status: {st}"] += 1
        T[f"{k}: with a reading at stake"] += c[5].strip() not in ("-", "")
        ch = [l.split("\t") for l in open(f"{d}/changes.tsv", encoding="utf-8", errors="replace")] if os.path.exists(f"{d}/changes.tsv") else []
        for l in ch:
            if len(l) >= 4 and l[2].strip() in ("change", "doubt", "open", "keep"):
                T[f"{k}: tokens entered: {l[2].strip()}"] += 1
        ok = bad = 0
        if a.rerun and os.path.exists(f"{d}/checks/run_all.py"):
            try:
                o = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], cwd=d, capture_output=True, text=True, timeout=180).stdout
            except subprocess.TimeoutExpired:
                o = ""; T[f"{k}: rerun ran out of time"] += 1
            ok = len(re.findall(r"(?m)^\S+\s+PASS\b", o)); bad = len(re.findall(r"(?m)^\S+\s+FAIL\b", o))
            T[f"{k}: checks on my rerun: PASS"] += ok; T[f"{k}: checks on my rerun: FAIL"] += bad; T[f"{k}: readers whose rerun prints no line"] += (ok + bad == 0)
        steps = {}
        if k == "argue":                                    # H62: the table of steps of an argument no program decides
            st_rows = [[y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f"{d}/steps.tsv", encoding="utf-8", errors="replace")] if os.path.exists(f"{d}/steps.tsv") else []
            st_rows = [r + ["-"] * (6 - len(r)) for r in st_rows if len(r) >= 3 and re.match(r"S\d", r[0])]
            T[f"{k}: with a table of steps"] += bool(st_rows)
            for r in st_rows:
                src = r[3].lower()
                cat = ("on the page, read anew" if "anew" in src else "on the page" if src.startswith("on the page") else "supplied" if src.startswith("supplied")
                       else "from the lecture" if src.startswith("from the lecture") else "another wording")
                steps[cat] = steps.get(cat, 0) + 1; T[f"{k}: steps: {cat}"] += 1
                T[f"{k}: steps that use what the page does not name"] += r[4] not in ("-", "")
                T[f"{k}: steps said to be on the page that name no row"] += cat.startswith("on the page") and not re.search(r"r\d", r[1])
                how = r[5].lower()
                T[f"{k}: steps checked: " + ("by program" if "program" in how or re.search(r"\bk\d", how) else "by hand" if "hand" in how else "not checked" if "not" in how else "another wording")] += 1
        if k == "argue" and os.path.isdir(f"{d}/units") and os.path.exists(f"{d}/steps.tsv"):       # what the answer takes from pages outside its own units
            mine = {int(m.group(1)) for u in os.listdir(f"{d}/units") for f in os.listdir(f"{d}/units/{u}") if (m := re.match(r"page(\d+)$", f))}
            for r in (l.rstrip("\n").split("\t") for l in open(f"{d}/steps.tsv", encoding="utf-8", errors="replace")):
                if len(r) >= 4:
                    cp = [(n, w) for n, w in cited_pages(r[1] + " ; " + r[3]) if n not in mine]
                    T[f"{k}: steps that cite a page outside the reader's units"] += bool(cp); T[f"{k}: steps that cite a page outside the reader's units, with a row"] += any(w for _, w in cp)
                    if re.match(r"S\d", r[0]):               # the same over every column: a reader may name the row where it says what a step uses (H63)
                        ca = [(n, w) for n, w in cited_pages(" ; ".join(r[1:])) if n not in mine]
                        T[f"{k}: steps that cite a page outside the reader's units, in any column"] += bool(ca); T[f"{k}: steps that cite a page outside the reader's units, in any column, with a row"] += any(w for _, w in ca)
                    outside |= {(x["reader"], n) for n, _ in cp}
        if k == "argue" and os.path.exists(f"{d}/prediction.tsv"):   # H64: the prediction about the ink, for the blind check (scripts/inkcheck.py)
            pr = [r for r in (l.rstrip("\n").split("\t") for l in open(f"{d}/prediction.tsv", encoding="utf-8", errors="replace")) if len(r) >= 3 and r[0].strip()]
            T["argue: answers with a prediction about the ink"] += bool(pr)
            for r in pr[:1]:
                kind = next((w for w in ("same sign", "same beginning", "sign stands", "sign absent") if r[0].strip().lower().startswith(w)), "another wording")
                T[f"argue: prediction: {kind}"] += 1; T["argue: prediction that names a place with a token"] += bool(re.search(r"p\.?\s*\d+\s*,?\s*r\d+\.\d+", r[1]))
        if os.path.exists(f"{d}/tools/search.py"):                 # H63: the search tool in the folder
            log = [l.rstrip("\n").split("\t") for l in open(f"{d}/search_log.tsv", encoding="utf-8", errors="replace")] if os.path.exists(f"{d}/search_log.tsv") else []
            T[f"{k}: search: readers with the tool"] += 1; T[f"{k}: search: readers who called it"] += bool([l for l in log if l[0] != "refused"])
            T[f"{k}: search: readers with first.md"] += os.path.exists(f"{d}/first.md")
            for l in log:
                T[f"{k}: search: calls: {l[0]}"] += 1
            marks = {l[5] for l in log if len(l) > 5 and l[0] != "refused" and l[5]}
            T[f"{k}: search: readers whose first.md changed between searches"] += len(marks) > 1
            lec = [r for r in (l.rstrip("\n").split("\t") for l in open(f"{d}/steps.tsv", encoding="utf-8", errors="replace")) if len(r) >= 4 and "lecture" in r[3].lower()] if os.path.exists(f"{d}/steps.tsv") else []
            T[f"{k}: search: steps from the lecture that name a row"] += sum(bool(re.search(r"p\.?\s*\d+\s*,?\s*r\d+", r[3] + " " + r[1])) for r in lec)
        each.append(dict(reader=x["reader"], kind=k, units=x["units"], verdict=verdict, certainty=cert, how=c[3], moved=len(moved), passed=ok, failed=bad, pairs=pairs, steps=steps, lines=line_words(d) if getattr(a, "lines", False) else None))
    ref = {}                    # with --referee: what the referee of each reader's proof said (the proofs as handed in, not the planted ones)
    rfolders = a.referee.split(",") if a.referee else []        # several folders (one a referee model): every one must have a verdict
    second = a.second.split(",") if getattr(a, "second", None) else []       # folders of second referees, called for some answers only
    several = collections.defaultdict(list); wrong_status = collections.defaultdict(set); wrong_all = set(); needed = collections.Counter()
    for rf in rfolders + second:
        for x in json.load(open(f"{rf}/readers/index.json")):
            d = f"{rf}/readers/{x['reader']}"
            if x["planted"] or not os.path.exists(f"{d}/done.txt") or not os.path.exists(f"{d}/referee.tsv"):
                continue
            c = next(([y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f"{d}/referee.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 3), [])
            if c:
                v = c[0].lower().strip("`* "); c += ["-"] * 4
                ws = argue_verdict_columns(c + ["-"] * 5)[2] if x.get("brief") == "scholar_referee_argue.md" else ""
                if ws.lower().startswith("no"):         # the lines the referee objects to are held; a "no" that names none holds every line of the answer
                    named = objected_lines(ws)
                    wrong_status[x["of"]] |= named
                    if not named:
                        wrong_all.add(x["of"])
                several[x["of"]].append(("does not stand" if v.startswith("does not") else "stands, with a gap" if "gap" in v else "stands" if v.startswith("stands") else "another wording", c[3].lower()[:8]))
                needed[x["of"]] += rf in rfolders
    worst = ["does not stand", "another wording", "stands, with a gap", "stands"]
    for r, vs in several.items():
        if needed[r] == len(rfolders):      # every folder of --referee must have a verdict (those of --second count where there is one); the worst verdict counts
            ref[r] = (min((v for v, _ in vs), key=worst.index), vs[0][1]) if len(vs) == 1 else (min((v for v, _ in vs), key=worst.index) + " (" + " / ".join(v for v, _ in vs) + ")", " / ".join(q for _, q in vs))
    if a.amend:                 # the table of results with the status changes of the compute items whose checks all pass on the rerun
        rows = [l.rstrip("\n").split("\t") for l in open(f"{a.amend}/results.tsv", encoding="utf-8", errors="replace")]
        at = {r[0].strip(): r for r in rows if len(r) >= 7}; new = {}; held = set((getattr(a, "hold", None) or "").replace(" ", "").split(",")) - {""}
        for e in each:
            for i, st in e["pairs"]:
                why = ("held back by hand (the reason is in the notebook)" if i in held else "an ink item" if e["kind"] == "ink" else
                       "the reader's own word for the line is no proof or refutation, or calls for another status" if e.get("lines") is not None and not line_fits(e["lines"].get(i), st) else
                       "the verdict is not a proof or a refutation" if e.get("lines") is None and not (e["verdict"].startswith(("proved", "refuted", "sound", "claim fails")) or e["kind"] == "argue" and e["how"].lower().startswith("hand proof")) else
                       "a check fails or none ran on my rerun" if e["failed"] or not e["passed"] and e["kind"] != "argue" else      # an argument no program decides may have nothing to run
                       "no referee's verdict" if a.referee and e["reader"] not in ref else
                       "the referee does not let the proof stand" if a.referee and not ref[e["reader"]][0].startswith("stands") else
                       "the referee finds the statement proved to be the page's only in part" if a.referee and getattr(a, "page_only", False) and not page_yes(ref[e["reader"]][1]) else
                       "a referee calls a proposed status the wrong word" if e["reader"] in wrong_all or i in wrong_status.get(e["reader"], ()) else "no such line in the table" if i not in at else
                       "another wording than the seven statuses" if st == "another wording" else "the line has that status already" if at[i][6].strip().lower() == st else "")
                if why.endswith("only in part") and getattr(a, "narrow", False) and st in NARROW_FROM and i in at and UNPROVED.search(at[i][6].strip().lower()):
                    # a refereed proof of less than the line says: its own status, with the way to the referee's report (H74)
                    T["entered as proved in a narrower form"] += 1; T[f"entered as proved in a narrower form: {at[i][6].strip().lower()} -> {NARROW}"] += 1
                    new[i] = (NARROW, f"{e['reader']} ({e['verdict']}); referee: {ref[e['reader']][0]}, the statement is the page's: {ref[e['reader']][1]}; what is proved and what is not: the referee's report of {e['reader']}")
                elif why:
                    T[f"amendment not applied: {why}"] += 1
                else:
                    T["amendment applied"] += 1; T[f"amendment applied: {at[i][6].strip().lower()} -> {st}"] += 1
                    new[i] = (st, f"{e['reader']} ({e['verdict']})" + (f"; referee: {ref[e['reader']][0]}, the statement is the page's: {ref[e['reader']][1]}" if a.referee else ""))
                    if a.referee:
                        T[f"amendment applied, the referee: {ref[e['reader']][0]}"] += 1
        scope = scope_notes(a.scope) if getattr(a, "scope", None) else {}       # what a new status is a statement about (the adviser's note 81)
        with open(f"{a.dest}/results_amended.tsv", "w", encoding="utf-8") as f:
            for r in rows:
                st, by = new.get(r[0].strip(), ("-", "-")) if len(r) >= 7 else ("-", "-")
                if st != "-" and r[0].strip() in scope:
                    by += "; scope: " + scope[r[0].strip()]; T["amended lines that carry a scope note"] += 1
                f.write("\t".join(r + [st, by]) + "\n")
    for e in each:
        e.pop("pairs"); e.pop("lines", None)
    if outside:                 # one page cited in six steps is one page (the adviser's note 76)
        T["argue: pages outside the reader's units that are cited, counted once a reader"] = len(outside)
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(counts=dict(T), each=each), open(f"{a.dest}/nextscore.json", "w"), indent=1)


def scope_notes(path):
    """{result line: sentence} from a file of lines `R287<TAB>sentence`: what the new status of an amended line is a
    statement about (the table's wording or the page's, which domains, which reading it rests on)."""
    out = {}
    for l in open(path, encoding="utf-8"):
        c = l.rstrip("\n").split("\t")
        if len(c) >= 2 and re.match(r"[RSX]\d+$", c[0].strip()) and c[1].strip():
            out[c[0].strip()] = " ".join(c[1].split())
    return out


def cmd_referee(a):
    """A referee's folder for every compute item of NEXT that came back proved, proved by hand or refuted:
    DEST/readers/NAME with the item, the pages, and the first reader's work under proof/ (brief
    config/scholar_referee.md).  --flaw NAMES builds DEST/flaw/NAME for writers of a proof with one planted error
    (brief config/scholar_flaw.md); --planted then builds a second referee folder NAMEx whose proof/answer.md is the
    writer's answer_flawed.md, and records it in DEST/planted.json."""
    here = os.path.dirname(os.path.abspath(__file__)); cfg = os.path.join(os.path.dirname(here), "config")
    idx = json.load(open(f"{a.next}/readers/index.json")); T = collections.Counter(); out = []
    done = json.load(open(f"{a.dest}/readers/index.json")) if os.path.exists(f"{a.dest}/readers/index.json") else []
    flaw = set(a.flaw.split(",")) if a.flaw else set()
    only = set(a.only.split(",")) if getattr(a, "only", None) else None                 # --only NAMES: these items and no others
    brief_ref = getattr(a, "brief", None) or "scholar_referee.md"; brief_flaw = getattr(a, "flawbrief", None) or "scholar_flaw.md"
    flawfrom = [a.dest] + (a.flawfrom.split(",") if getattr(a, "flawfrom", None) else [])   # where a writer's answer_flawed.md may lie

    def build(x, d, brief):
        src = f"{a.next}/readers/{x['reader']}"; os.makedirs(f"{d}/proof"); os.makedirs(f"{d}/checks")
        for f in ("units", "tools", "tables"):
            if os.path.isdir(f"{src}/{f}"):
                shutil.copytree(f"{src}/{f}", f"{d}/{f}", ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("ITEM.md", "lecture_v3.md"):
            if os.path.exists(f"{src}/{f}"):
                shutil.copy(f"{src}/{f}", f"{d}/{f}")
        for f in ("answer.md", "verdict.tsv", "changes.tsv", "steps.tsv", "lines.tsv"):
            if os.path.exists(f"{src}/{f}"):
                shutil.copy(f"{src}/{f}", f"{d}/proof/{f}")
        shutil.copytree(f"{src}/checks", f"{d}/proof/checks", ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("units", "tools", "tables"):      # the first reader's programs look for these beside checks/
            if os.path.isdir(f"{d}/{f}"):
                os.symlink(f"../{f}", f"{d}/proof/{f}")
        for f in sorted(os.listdir(src)):           # helper files the first reader left at the top of its folder
            if f.endswith((".py", ".txt", ".json", ".png")) and f != "done.txt" and os.path.getsize(f"{src}/{f}") < 3_000_000:
                shutil.copy(f"{src}/{f}", f"{d}/proof/{f}")
        shutil.copy(os.path.join(cfg, brief), f"{d}/TASK.md")
        if os.path.exists(f"{d}/tools/search.py"):      # the reader had the search (H63): the referee has it too, and sees what the reader wrote before searching
            if os.path.exists(f"{d}/tools/NEED_FIRST"):
                os.remove(f"{d}/tools/NEED_FIRST")
            for f in ("first.md", "search_log.tsv"):
                if os.path.exists(f"{src}/{f}"):
                    shutil.copy(f"{src}/{f}", f"{d}/proof/{f}")
            with open(f"{d}/TASK.md", "a", encoding="utf-8") as f:
                f.write(open(os.path.join(cfg, "scholar_search", "REFEREE.md"), encoding="utf-8").read())

    for x in idx:
        src = f"{a.next}/readers/{x['reader']}"
        if x["kind"] not in ("compute", "argue") or not os.path.exists(f"{src}/done.txt") or not os.path.exists(f"{src}/verdict.tsv") or (only and x["reader"] not in only):
            continue
        c = next(([y.strip() for y in l.split("\t")] for l in open(f"{src}/verdict.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 3), ["", ""])
        v = c[1].lower().strip("`* ")
        hand = x["kind"] == "argue" and len(c) > 3 and c[3].lower().startswith("hand proof")    # an answer of another verdict that hands in a proof of its own
        if getattr(a, "lines", False):      # the sweep (H70): by line, whatever the item's verdict word; no referee where no line would change
            if not (any(w in ("proved", "proved by hand", "refuted") for w in line_words(src).values()) and re.search(r"R\d+\s*:", c[4] if len(c) > 4 else "")):
                T["sweep items left out: no line with a proof or refutation word, or no status proposed"] += 1; continue
        elif not v.startswith(("proved", "refuted", "sound", "claim fails")) and not hand:      # an argued item (H62) is refereed when it claims a proof or a countermodel
            T[f"{x['kind']} items left out: the verdict claims no proof ({v[:30]})" if x["kind"] == "argue" else "compute items left out: verdict partly or not reached"] += 1; continue
        if a.planted:
            fw = next((f"{b}/flaw/{x['reader']}" for b in flawfrom if os.path.exists(f"{b}/flaw/{x['reader']}/answer_flawed.md")), None)
            if x["reader"] in flaw and fw and not os.path.isdir(f"{a.dest}/readers/{x['reader']}x"):
                d = f"{a.dest}/readers/{x['reader']}x"; build(x, d, brief_ref); shutil.copy(f"{fw}/answer_flawed.md", f"{d}/proof/answer.md")
                out.append(dict(reader=x["reader"] + "x", of=x["reader"], verdict=v, planted=True, flaw=fw, brief=brief_ref)); T["referee folders with a planted error"] += 1
            continue
        if os.path.isdir(f"{a.dest}/readers/{x['reader']}"):        # built in an earlier call
            continue
        if x["reader"] in flaw:
            d = f"{a.dest}/flaw/{x['reader']}"; build(x, d, brief_flaw); T["folders for writers of a planted error"] += 1
        d = f"{a.dest}/readers/{x['reader']}"; build(x, d, brief_ref)
        out.append(dict(reader=x["reader"], of=x["reader"], verdict=v, planted=False, brief=brief_ref)); T[f"referee folders: {v}"] += 1
    json.dump(done + out, open(f"{a.dest}/readers/index.json", "w"), indent=1)
    if a.planted:
        json.dump([x["reader"] for x in done + out if x["planted"]], open(f"{a.dest}/planted.json", "w"))
    for k in sorted(T):
        print(f"{k}: {T[k]}")


def said_no(v):
    """A verdict field that says no: the word `no`.  `not decided` and `not a step` are no verdict (the adviser's
    note 69-convergence: four such lines among 3,817 had been counted as marks while the test was `startswith("no")`)."""
    return re.match(r"no\b", v.strip().lower()) is not None


def said_neither(v):
    """A verdict field that says neither yes nor no (an abstention: kept visible, counted apart)."""
    return not said_no(v) and re.match(r"yes\b", v.strip().lower()) is None


def _steps(f):
    """The lines of a referee's steps.tsv, and those entered as not following from what they cite."""
    st = [[y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f, encoding="utf-8", errors="replace") if l.count("\t") >= 3] if os.path.exists(f) else []
    return st, [q for q in st if said_no(q[3])]


def cmd_falsemark(a):
    """falsemark REF DEST: a folder DEST/false/NAME for a writer of one false mark, for every proof of REF that is not
    planted: the proof, the pages, and the referee's table and report.  The control of the mending stage."""
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config"); n = 0
    only = set(a.only.split(",")) if a.only else None
    for x in json.load(open(f"{a.ref}/readers/index.json")):
        src = f"{a.ref}/readers/{x['reader']}"
        if x.get("planted") or (only and x["reader"] not in only) or not os.path.exists(f"{src}/steps.tsv"):
            continue
        d = f"{a.dest}/false/{x['reader']}"; os.makedirs(f"{d}/referee")
        for f in ("ITEM.md", "lecture_v3.md"):
            shutil.copy(f"{src}/{f}", f"{d}/{f}")
        for f in ("proof", "tools", "units", "tables"):
            if os.path.isdir(f"{src}/{f}"):
                shutil.copytree(f"{src}/{f}", f"{d}/{f}", symlinks=True)
        for f in ("report.md", "steps.tsv"):
            shutil.copy(f"{src}/{f}", f"{d}/referee/{f}")
        shutil.copy(os.path.join(cfg, a.brief), f"{d}/TASK.md"); n += 1
    print(f"folders for writers of a false mark: {n}")


def cmd_mend(a):
    """mend REF DEST: for every proof of REF whose referee marked a step (second or third brief: steps.tsv), a folder
    DEST/readers/NAME for a mender: the proof, the pages, and under referee/ the referee's report, table and programs.
    A folder with a planted error looks like the others."""
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config"); out = []; T = collections.Counter()
    only = set(a.only.split(",")) if a.only else None
    for x in json.load(open(f"{a.ref}/readers/index.json")):
        src = f"{a.ref}/readers/{x['reader']}"; st, marked = _steps(f"{src}/steps.tsv")
        fm = f"{a.false}/false/{x['reader']}" if getattr(a, "false", None) else None; false_mark = None
        if fm and all(os.path.exists(f"{fm}/{f}") for f in ("done.txt", "steps_false.tsv", "report_false.md", "false.tsv")):
            st, marked = _steps(f"{fm}/steps_false.tsv"); false_mark = open(f"{fm}/false.tsv", encoding="utf-8").read().split("\t")[0].strip()
        elif fm:
            T["left out: no false mark handed in"] += 1; continue
        if (only and x["reader"] not in only) or not os.path.exists(f"{src}/done.txt") or not st or (not marked and not a.all):
            T["left out (not asked for, not handed in, or no marked step)"] += 1; continue
        d = f"{a.dest}/readers/{x['reader']}"; os.makedirs(f"{d}/referee"); os.makedirs(f"{d}/checks")
        for f in ("ITEM.md", "lecture_v3.md"):
            shutil.copy(f"{src}/{f}", f"{d}/{f}")
        for f in ("proof", "tools", "units", "tables"):
            if os.path.isdir(f"{src}/{f}"):
                shutil.copytree(f"{src}/{f}", f"{d}/{f}", symlinks=True)
        for f in ("report.md", "steps.tsv"):
            shutil.copy(f"{src}/{f}", f"{d}/referee/{f}")
        if false_mark is not None:                    # the table and report with the one false mark, under the usual names
            shutil.copy(f"{fm}/steps_false.tsv", f"{d}/referee/steps.tsv"); shutil.copy(f"{fm}/report_false.md", f"{d}/referee/report.md")
        if os.path.isdir(f"{src}/checks"):
            shutil.copytree(f"{src}/checks", f"{d}/referee/checks", symlinks=True)
        shutil.copy(os.path.join(cfg, a.brief), f"{d}/TASK.md")
        if getattr(a, "programs", False):             # a further duty: the programs the referee's report calls weak
            open(f"{d}/TASK.md", "a", encoding="utf-8").write(open(os.path.join(cfg, "scholar_mend_programs.md"), encoding="utf-8").read()); T["with the duty on weak programs"] += 1
        if getattr(a, "search", None):                # H65: the missing condition of a marked step is looked for in the rest of the manuscript
            shutil.copy(os.path.join(cfg, "scholar_search", "search.py"), f"{d}/tools/search.py")
            open(f"{d}/tools/lecture_rows.bin", "wb").write(zlib.compress(open(a.search, "rb").read(), 9))
            open(f"{d}/tools/NEED_FIRST", "w").write("the search runs once first.md is written\n")
            open(f"{d}/TASK.md", "a", encoding="utf-8").write(open(os.path.join(cfg, "scholar_search", "MENDER.md"), encoding="utf-8").read()); T["with the search tool"] += 1
        out.append(dict(x, source=src, marks=[q[0] for q in marked], brief=a.brief, **({"programs": True} if getattr(a, "programs", False) else {}), **({"search": True} if getattr(a, "search", None) else {}),
                        **({"false_mark": false_mark, "false_from": fm} if false_mark is not None else {})))
        T["folders for menders"] += 1; T["marked steps handed back"] += len(marked); T["folders with a false mark"] += false_mark is not None
        T["folders with a planted error"] += bool(x.get("planted"))
    json.dump(out, open(f"{a.dest}/readers/index.json", "w"), indent=1, ensure_ascii=False)
    for k in sorted(T):
        print(f"{k}: {T[k]}")


def cmd_mendref(a):
    """mendref MEND DEST: a referee's folder for every mended proof: proof/answer.md is the mender's answer_v2.md,
    proof/checks its programs; neither the first referee's files nor mend.tsv are in it."""
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config"); out = []; T = collections.Counter()
    for x in json.load(open(f"{a.mend}/readers/index.json")):
        src = f"{a.mend}/readers/{x['reader']}"
        plain = getattr(a, "unmended", False)                 # control: the answer as the first referee had it, for a second draw of the referee
        if not os.path.exists(f"{src}/done.txt") or not os.path.exists(f"{src}/answer_v2.md"):
            T["not handed in"] += 1; continue
        d = f"{a.dest}/readers/{x['reader']}"; os.makedirs(f"{d}/checks")
        for f in ("ITEM.md", "lecture_v3.md"):
            shutil.copy(f"{src}/{f}", f"{d}/{f}")
        for f in ("proof", "tools", "units", "tables"):
            if os.path.isdir(f"{src}/{f}"):
                shutil.copytree(f"{src}/{f}", f"{d}/{f}", symlinks=True)
        if not plain:
            shutil.copy(f"{src}/answer_v2.md", f"{d}/proof/answer.md")
        for f in ("steps", "verdict", "changes"):             # an argued answer (stage 8b) is mended with its table, verdict line and readings
            if os.path.exists(f"{src}/{f}_v2.tsv") and not plain:
                shutil.copy(f"{src}/{f}_v2.tsv", f"{d}/proof/{f}.tsv"); T[f"with the mender's {f}"] += 1
        if os.path.exists(f"{src}/checks/run_all.py") and not plain:        # the mender's programs replace the first reader's
            shutil.rmtree(f"{d}/proof/checks", ignore_errors=True); shutil.copytree(f"{src}/checks", f"{d}/proof/checks", symlinks=True); T["with the mender's programs"] += 1
        shutil.copy(os.path.join(cfg, a.brief), f"{d}/TASK.md")
        if os.path.exists(f"{d}/tools/search.py"):            # the mender had the search: the referee can open the rows a step cites
            if os.path.exists(f"{d}/tools/NEED_FIRST"):
                os.remove(f"{d}/tools/NEED_FIRST")
            open(f"{d}/TASK.md", "a", encoding="utf-8").write(open(os.path.join(cfg, "scholar_search", "REFEREE_PLAIN.md" if plain else "REFEREE_MEND.md"), encoding="utf-8").read()); T["with the search tool"] += 1
        if getattr(a, "labels", False):                       # the labels of the table the mender was given, and no other column of it
            st, _ = _steps(f"{src}/referee/steps.tsv")
            open(f"{d}/labels.tsv", "w", encoding="utf-8").write("".join(q[0].strip() + "\n" for q in st))
            open(f"{d}/TASK.md", "a", encoding="utf-8").write(open(os.path.join(cfg, "scholar_referee_labels.md"), encoding="utf-8").read()); T["with the labels of the first table"] += 1
        out.append(dict(reader=x["reader"], of=x["of"], verdict=x.get("verdict"), planted=bool(x.get("planted")), flaw=x.get("flaw"), brief=a.brief, mended=not plain, marks_before=x["marks"]))
        T["folders for second referees"] += 1; T["of them with the answer as it was before mending (control)"] += plain
    json.dump(out, open(f"{a.dest}/readers/index.json", "w"), indent=1, ensure_ascii=False)
    if any(x["planted"] for x in out):
        json.dump([x["reader"] for x in out if x["planted"]], open(f"{a.dest}/planted.json", "w"))
    for k in sorted(T):
        print(f"{k}: {T[k]}")


def _toks(s):
    """A label as its words and numbers: `**S3**.` -> [s3]; `3 (d)` -> [3, d]; S1.1 and S1a stay one piece each."""
    return re.findall(r"[a-z0-9]+(?:\.[0-9]+)*", s.lower())


def match_label(label, labels):
    """The label among `labels` that names the same step: exactly (after trimming); else the only one with the same
    words and numbers (case, blanks and punctuation aside); else the only one that goes on from it, or from which it
    goes on, by whole words: `Lemma, case 6: the schema` goes on from `Lemma case 6`; S11, S1a and S1.1 do not go on
    from S1 (the adviser's note 78: a missing answer for S11 was counted through the line of S1).
    -> (label or None, how)."""
    labels = [x.strip() for x in labels]; label = label.strip(); t = _toks(label)
    if label in labels:
        return label, "exact"
    same = [x for x in labels if t and _toks(x) == t]
    if len(same) == 1:
        return same[0], "loose"
    goes_on = lambda p, q: 0 < len(p) < len(q) and q[:len(p)] == p
    cand = [x for x in labels if not same and (goes_on(t, _toks(x)) or goes_on(_toks(x), t))]
    return (cand[0], "loose") if len(cand) == 1 else (None, "none")


def assign_labels(marks, labels):
    """{mark: (label, how)} with no label used twice: every exact pair first, then the loose ones among the labels
    still free.  A label that stands twice in `labels` answers no mark (two lines for one step are looked at by hand)."""
    labels = [x.strip() for x in labels]; twice = {x for x in labels if labels.count(x) > 1}; free = [x for x in labels if x not in twice]; out = {}
    for m in marks:
        if m.strip() in free:
            out[m] = (m.strip(), "exact"); free.remove(m.strip())
    for m in marks:
        if m not in out:
            lab, how = match_label(m, free)
            out[m] = (lab, how) if lab is not None else (None, "twice" if m.strip() in twice else "none")
            if lab is not None:
                free.remove(lab)
    return out


def mend_join(marks, rows, after_steps=None):
    """Counts by ORIGINAL mark (the adviser's point, 60-mending: a line of mend.tsv for another step is no answer to a
    mark).  rows: lines of mend.tsv; after_steps: lines of the second referee's steps.tsv, or None."""
    T = collections.Counter(); kinds = ("mended", "corrected", "struck", "kept"); used = set(); mine = assign_labels(marks, [q[0] for q in rows])
    after_mine = {}
    if after_steps is not None:             # the second table: a mark's own label first (it may stand on several lines); the labels no mark owns are shared out once each
        al = [q[0].strip() for q in after_steps]; own = {m.strip() for m in marks}
        after_mine = {m: (m.strip(), "exact") for m in marks if m.strip() in al}
        after_mine.update(assign_labels([m for m in marks if m not in after_mine], [x for x in dict.fromkeys(al) if x not in own]))
    for m in marks:
        lab, how = mine[m]
        if lab is None:
            T["marks without a line in mend.tsv"] += 1; kind = None; T["marks with two lines in mend.tsv (counted as without)"] += how == "twice"
        else:
            used.add(lab); q = next(q for q in rows if q[0].strip() == lab)
            kind = next((k for k in kinds if q[1].lower().startswith(k)), "another wording"); T[f"marks answered: {kind}"] += 1; T["marks answered under a label not spelled the same"] += how == "loose"
        if after_steps is not None:
            lab2 = after_mine[m][0]                                     # one line under the label; else the lines `label / part` (mendref --labels)
            parts = [q for q in after_steps if q[0].strip() == lab2] if lab2 is not None else [q for q in after_steps if q[0].strip().startswith(m.strip() + " /")]
            r = "step not in the second table" if not parts else "marked again" if any(said_no(q[3]) for q in parts) else "neither yes nor no" if any(said_neither(q[3]) for q in parts) else "follows"
            if lab2 is None and parts:
                T["marked steps found in the second table as parts (label / part)"] += 1
            T[f"second referee on a marked step: {r}"] += 1; T[f"second referee on a step {kind or 'without an answer'}: {r}"] += 1
    T["lines of mend.tsv for other steps"] = sum(q[0].strip() not in used for q in rows)
    if after_steps is not None:
        T["second referee: marks on steps that had none"] = sum(said_no(q[3]) and match_label(q[0], marks)[0] is None for q in after_steps)
        T["second referee: steps entered as neither yes nor no"] = sum(said_neither(q[3]) for q in after_steps)
    return T


def ref_split(reader_steps, referee_steps):
    """One answer: the referee's objections ("does not follow from exactly what it cites") by the reader's source of
    the step.  Both arguments are lists of rows; the join is on the label.  The adviser's note 77."""
    T = collections.Counter(); rf = {q[0].strip(): q + [""] * 5 for q in referee_steps if q and re.match(r"S\d", q[0].strip())}
    for r in reader_steps:
        if len(r) < 4 or not re.match(r"S\d", r[0].strip()):
            continue
        q = rf.get(r[0].strip())
        if q is None:
            T["steps of the reader's table without a line of the referee"] += 1; continue
        by = step_source(r[3]); T[f"{by}: steps"] += 1; T[f"{by}: objected"] += said_no(q[3]); T[f"{by}: claim entered as not true"] += said_no(q[1])
        if by == "on the page":
            loc = q[4].lower().strip("`* "); loc = "yes" if loc.startswith("yes") else "in part" if loc.startswith("in part") else "no" if loc.startswith("no") else "not said"
            T[f"on the page, where the reader says: {loc}"] += 1; T[f"on the page, where the reader says: {loc}, objected"] += said_no(q[3])
    return T


def cmd_refsplit(a):
    """refsplit ANSWERS REF: over the answers REF's referees read, their objections by the reader's source of the step.
    ANSWERS/readers/NAME holds the reader's table (--steps, default steps.tsv; steps_v2.tsv after mending)."""
    T = collections.Counter(); rows = lambda p: [[y.strip() for y in l.rstrip("\n").split("\t")] for l in open(p, encoding="utf-8", errors="replace")] if os.path.exists(p) else None
    for x in json.load(open(f"{a.ref}/readers/index.json")):
        rd = next((r for r in (rows(f"{a.answers}/readers/{n}/{a.steps}") for n in (x.get("of"), x["reader"]) if n) if r is not None), None); rf = rows(f"{a.ref}/readers/{x['reader']}/steps.tsv")
        if rd is None or rf is None or not os.path.exists(f"{a.ref}/readers/{x['reader']}/done.txt"):
            T["answers left out (no table of the reader or of the referee)"] += 1; continue
        T["answers"] += 1; T.update(ref_split(rd, rf))
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.ref}/refsplit.json", "w"), indent=1)


def step_source(t):
    """The reader's column "where it is from" as one of three words."""
    t = t.lower().strip()
    return "on the page" if t.startswith("on the page") else "from the lecture" if t.startswith("from the lecture") else "supplied" if t.startswith("supplied") else "another wording"


def mend_where(marks, rows, steps_file):
    """Counts over the marked steps of an argued answer (mend.tsv of eight columns, brief scholar_mend_argue.md): what the
    mender says of the ink of the cited rows and where the missing condition was found, by the reader's source of the step.
    A mark counts as answered in full only by a line of its own with all three new columns filled by a word of the brief
    (the adviser's note 78: eight columns of which three are blank are not an answer)."""
    T = collections.Counter(); mine = assign_labels(marks, [q[0] for q in rows])
    src = {r[0].strip(): step_source(r[3]) for r in (l.rstrip("\n").split("\t") for l in open(steps_file, encoding="utf-8", errors="replace")) if len(r) >= 4} if os.path.exists(steps_file) else {}
    for m in marks:
        lab = mine[m][0]; q = next((q for q in rows if q[0].strip() == lab), None) if lab is not None else None
        if q is None:
            continue
        q = [y.strip() for y in q] + [""] * 8
        kind = next((k for k in ("mended", "corrected", "struck", "kept") if q[1].lower().startswith(k)), None)
        ink = next((w for w in ("as reported", "reads otherwise", "cannot tell", "no rows") if q[6].lower().strip("`* ").startswith(w)), None)
        w8 = q[7].lower().strip("`* ")
        where = ("same rows" if w8.startswith("same rows") else "another place of the notebook" if w8.startswith("page") and re.search(r"p\.?\s*\d+\s*,?\s*r\d+", w8) else
                 "lecture account" if w8.startswith("lecture") else "supplied" if w8.startswith("supplied") else "-" if w8 == "-" else None)
        cond = bool(q[5]) and (q[5] != "-" or kind == "kept")
        if not (kind and ink and where and cond):
            T["marks with a line whose three new columns are not all filled"] += 1; continue
        by = src.get(m.strip(), "not in the reader's table")          # the reader's table keeps its labels: an exact join
        T["marks with the three new columns filled"] += 1; T[f"marked steps {by}"] += 1
        T[f"marked steps {by}: ink {ink}"] += 1; T[f"marked steps {by}: condition {where}"] += 1; T[f"marked steps {by}: {kind}"] += 1
    return T


def cmd_mendjoin(a):
    """mendjoin MEND MREF DEST: a folder for a reader who finds, for every step the first referee marked, the lines of
    the second referee's table that treat it (the two referees name steps in their own ways, so labels do not join)."""
    cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config"); out = []
    only = set(a.only.split(",")) if a.only else None
    for x in json.load(open(f"{a.mend}/readers/index.json")):
        m = f"{a.mend}/readers/{x['reader']}"; r = f"{a.mref}/readers/{x['reader']}"
        if (only and x["reader"] not in only) or not all(os.path.exists(f) for f in (f"{m}/done.txt", f"{m}/mend.tsv", f"{m}/answer_v2.md", f"{r}/done.txt", f"{r}/steps.tsv")):
            continue
        d = f"{a.dest}/readers/{x['reader']}"; os.makedirs(d)
        for src, name in ((f"{m}/referee/steps.tsv", "first_steps.tsv"), (f"{m}/mend.tsv", "mend.tsv"), (f"{m}/answer_v2.md", "answer_v2.md"), (f"{r}/steps.tsv", "second_steps.tsv")):
            shutil.copy(src, f"{d}/{name}")
        shutil.copy(os.path.join(cfg, a.brief), f"{d}/TASK.md")
        out.append(dict(reader=x["reader"], marks=x["marks"], planted=bool(x.get("planted")), false_mark=x.get("false_mark"), mend=a.mend, mref=a.mref))
    json.dump(out, open(f"{a.dest}/readers/index.json", "w"), indent=1); print(f"folders for joiners: {len(out)}; marked steps to join: {sum(len(x['marks']) for x in out)}")


def join_counts(marks, rows, second):
    """Counts for one proof.  marks: labels the first referee marked; rows: lines of join.tsv; second: (labels, marked labels) of the second table."""
    T = collections.Counter(); labels, marked = second; hit = set()
    for mk in marks:
        lab, _ = match_label(mk, [q[0] for q in rows]); T["marks handed back"] += 1
        if lab is None:
            T["marks without a line in join.tsv"] += 1; continue
        q = next(q for q in rows if q[0].strip() == lab) + ["", "", ""]; named = [] if q[1].strip() in ("-", "") else [s.strip() for s in q[1].split(" | ")]
        found = [n for n in named if n in labels]; T["lines named that are not in the second table"] += len(named) - len(found)
        again = any(n in marked for n in found); hit.update(n for n in found if n in marked)
        said = q[2].strip().lower()
        kind = "not treated" if not found else "marked again" if again else "follows"       # the table decides; the joiner's word is compared with it
        T[f"second referee on a step marked before: {kind}"] += 1; T["the joiner's word differs from the table"] += kind != said
        if kind == "marked again":
            T[f"marked again: {q[3].strip().lower() or '-'}"] += 1
    T["second referee: marks on steps marked before"] = len(hit); T["second referee: marks on steps that had none"] = len(set(marked) - hit)
    return T


def cmd_mendjoinscore(a):
    T = collections.Counter()
    for x in json.load(open(f"{a.dest}/readers/index.json")):
        d = f"{a.dest}/readers/{x['reader']}"; g = "planted" if x["planted"] else "as handed in"
        if not os.path.exists(f"{d}/done.txt") or not os.path.exists(f"{d}/join.tsv"):
            T[f"{g}: not handed in"] += 1; continue
        rows = [l.rstrip("\n").split("\t") for l in open(f"{d}/join.tsv", encoding="utf-8") if l.strip() and not l.startswith("#")]
        st, mk = _steps(f"{d}/second_steps.tsv"); t = join_counts(x["marks"], rows, ([q[0].strip() for q in st], [q[0].strip() for q in mk]))
        if a.show:
            print(f"   {x['reader']}: " + "; ".join(f"{k} {v}" for k, v in sorted(t.items()) if v))
        for k, v in t.items():
            T[f"{g}: {k}"] += v
        T[f"{g}: proofs"] += 1
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.dest}/mendjoinscore.json", "w"), indent=1)


def weak_entry(lines):
    """A referee's own entry `checks of the first reader that test less than claimed` (fifth column of the first
    table line of referee.tsv); None without such a line.  Referees do not count alike: use it as none or some."""
    c = next(([y.strip() for y in l.rstrip("\n").split("\t")] for l in lines if l.count("\t") >= 3), None)
    if c is None:
        return None
    c += ["-"] * (7 - len(c)); m = re.search(r"\d+", c[4])
    return int(m.group()) if m else 0


def programs_answers(lines):
    """The mender's programs.tsv (mend --programs): how many programs named by the referee are mended, reworded, kept.
    A line `-` says the referee named none."""
    T = collections.Counter()
    for l in lines:
        c = [y.strip() for y in l.rstrip("\n").split("\t")]
        if not c[0] or c[0] == "-" and len(c) == 1:
            continue
        w = c[1].lower().strip("`* ") if len(c) > 1 else ""
        T[next((k for k in ("mended", "reworded", "kept") if w.startswith(k)), "another wording")] += 1
    return T


_HW = lambda t: set(re.findall(r"[A-Za-zÄÖÜäöüß]{3,}|\d+", t.lower()))


def link_step(row, lines):
    """The line of a proof that a referee's table line speaks of: (index, how), how one of `label`, `words`, None.
    By a label of the proof (letters with digits: F17, C2, K08) that stands in a line as a word; among several such
    lines, and without such a label, by the words of the column `what it cites` (three or more, 60 % of them in the line)."""
    cites = _HW(row[2]) if len(row) > 2 else set(); over = [-1 if l.startswith("#") else len(cites & _HW(l)) for l in lines]      # a heading is no step
    for lab in re.findall(r"(?<![A-Za-z0-9])[A-Za-z]{1,3}\d+[a-z]?(?![A-Za-z0-9])", row[0]):
        hit = [i for i, l in enumerate(lines) if not l.startswith("#") and re.search(r"(?<![A-Za-z0-9])" + re.escape(lab) + r"(?![A-Za-z0-9])", l)]
        if hit:
            return max(hit, key=lambda i: (over[i], -i)), "label"
    if len(cites) >= 3 and lines:
        i = max(range(len(lines)), key=lambda i: (over[i], -i))
        if over[i] >= 0.6 * len(cites):
            return i, "words"
    return None, None


def proof_history(drafts, tables):
    """One proof through its drafts.  drafts: d0..dn, each a list of lines; tables[i]: the referees' tables on draft i,
    a list of (name, rows).  Returns counts and the marks: every line of a table that says no, with the line of the
    draft it speaks of, whether that line stood word for word in the draft before and whether it was marked there,
    and what became of it in the next draft.  A line is the same line when it is the same string: a mender who
    changes one word makes a new line, and a line that stands unchanged can still rest on something that changed."""
    T = collections.Counter(); marks = []; linked = []
    for i, d in enumerate(drafts):
        L = {}                                           # line -> verdicts of the tables on this draft
        for name, rows in tables[i]:
            for q in rows:
                j, how = link_step(q, d)
                if j is not None:
                    L.setdefault(d[j], []).append("no" if said_no(q[3]) else "neither" if said_neither(q[3]) else "yes")
        linked.append(L)
    for i, d in enumerate(drafts):
        for name, rows in tables[i]:
            for q in rows:
                if not said_no(q[3]):
                    continue
                j, how = link_step(q, d); T[f"draft {i}: marks"] += 1; T[f"draft {i}: marks " + (f"joined to a line of the proof by {how}" if how else "not joined to a line")] += 1
                m = dict(draft=i, table=name, label=q[0], line=d[j] if j is not None else None, how=how); marks.append(m)
                if j is None:
                    continue
                if i > 0:
                    stood = d[j] in set(drafts[i - 1]); m["stood_before"] = stood
                    if stood:
                        v = linked[i - 1].get(d[j], []); was = "no" in v; m["marked_before"] = was
                        T[f"draft {i}: marks on a line that stood word for word in the draft before: " + ("marked there too" if was else "passed there (a table line said yes)" if "yes" in v else "no table line spoke of it there")] += 1
                    else:
                        T[f"draft {i}: marks on a line new or changed in this draft"] += 1
                    m["stood_from"] = min(k for k in range(i + 1) if d[j] in set(drafts[k]))
                    # what every table said of this very line in the drafts before (the adviser's case: no, yes, no)
                    m["said_before"] = {k: sorted(linked[k].get(d[j], [])) for k in range(i) if d[j] in set(drafts[k])}
                    m["marked_earlier"] = any("no" in v for v in m["said_before"].values())
                if i + 1 < len(drafts):
                    stays = d[j] in set(drafts[i + 1]); m["stays"] = stays
                    if stays:
                        v = linked[i + 1].get(d[j], []); r = "marked again" if "no" in v else "neither yes nor no" if "neither" in v else "follows" if v else "no table line joined to it"
                        m["then"] = r; T[f"draft {i}: marked lines that stand word for word in the next draft: {r}"] += 1
                    else:
                        T[f"draft {i}: marked lines changed or gone in the next draft"] += 1
    n = len(drafts) - 1; last = [m for m in marks if m["draft"] == n and m["line"] is not None]
    T["last draft: marks on a line that stood before and was marked in an earlier draft (an objection that stands)"] = sum(bool(m.get("stood_before") and m.get("marked_earlier")) for m in last) if n else 0
    T["last draft: marks on a line that stood before and was never marked before"] = sum(bool(m.get("stood_before") and not m.get("marked_earlier")) for m in last) if n else 0
    T["last draft: marks on a line new or changed in it"] = sum(m.get("stood_before") is False for m in last) if n else 0
    return T, marks


def cmd_history(a):
    """history MEND [MEND2 ...] --last REF [--also I=REF ...]: the history of every objection across the drafts of a
    proof (the adviser's note 69-convergence).  MEND folders in the order of the rounds: each holds the draft its
    mender was given (proof/answer.md), the table handed back (referee/steps.tsv) and the mended draft (answer_v2.md).
    --last: the referees of the last draft.  --also I=REF: one more folder of referees who read draft I (0 = as handed in).
    Prints counts; --show prints the marks of the last draft that stand on an unchanged line (labels and lines)."""
    lines = lambda f: [l.strip() for l in open(f, encoding="utf-8", errors="replace") if l.strip()] if os.path.exists(f) else []
    also = collections.defaultdict(list)
    for x in a.also or []:
        i, f = x.split("=", 1); also[int(i)].append(f)
    idx = [{x["reader"]: x for x in json.load(open(f"{m}/readers/index.json"))} for m in a.mend]; T = collections.Counter(); out = {}
    for name, x in idx[0].items():
        g = "planted" if x.get("planted") else "as handed in"; drafts, tables = [], []
        for k, m in enumerate(a.mend):
            d = f"{m}/readers/{name}"
            if name not in idx[k] or not os.path.exists(f"{d}/done.txt") or not os.path.exists(f"{d}/answer_v2.md"):
                break
            if not drafts:
                drafts.append(lines(f"{d}/proof/answer.md"))
            tables.append([(f"{m} (handed back)", _steps(f"{d}/referee/steps.tsv")[0])]); drafts.append(lines(f"{d}/answer_v2.md"))
        if not drafts:
            T[f"{g}: proofs without a mended draft"] += 1; continue
        tables.append([])
        for i in range(len(drafts)):
            for f in also.get(i, []) + ([a.last] if i == len(drafts) - 1 and a.last else []):
                rows = _steps(f"{f}/readers/{name}/steps.tsv")[0] if os.path.exists(f"{f}/readers/{name}/done.txt") else []
                if rows and all(rows != r for _, r in tables[i]):          # the table handed back is a copy of one of these
                    tables[i].append((f, rows))
        t, marks = proof_history(drafts, tables); T[f"{g}: proofs"] += 1; T[f"{g}: proofs with {len(drafts)} drafts"] += 1
        for k, v in t.items():
            T[f"{g}: {k}"] += v
        stands = [m for m in marks if m["draft"] == len(drafts) - 1 and m.get("stood_before")]
        T[f"{g}: proofs whose last draft has a mark on an unchanged line"] += bool(stands); out[name] = marks
        if a.show:
            for m in stands:
                said = "; ".join(f"draft {k}: {', '.join(v) or 'no table line'}" for k, v in m["said_before"].items())
                print(f"   {name}: [{m['label'][:40]}] stood since draft {m['stood_from']} ({said}): {m['line'][:120]}")
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    if a.out:
        json.dump(dict(counts=dict(T), marks=out), open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def cmd_mendscore(a):
    """What the menders did with the marks: answers by kind, marks without an answer, their programs on a rerun; with
    --after, the marks of the second referees beside the marks handed back (--show prints the labels for the eye)."""
    T = collections.Counter(); kinds = ("mended", "corrected", "struck", "kept")
    after = {x["reader"]: x for x in json.load(open(f"{a.after}/readers/index.json"))} if a.after else {}
    for x in json.load(open(f"{a.mend}/readers/index.json")):
        d = f"{a.mend}/readers/{x['reader']}"; g = "planted" if x.get("planted") else "as handed in"; T[f"{g}: proofs"] += 1; T[f"{g}: marks handed back"] += len(x["marks"])
        if not os.path.exists(f"{d}/done.txt") or not os.path.exists(f"{d}/answer_v2.md"):
            T[f"{g}: not handed in"] += 1; continue
        rows = [[y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f"{d}/mend.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 2] if os.path.exists(f"{d}/mend.tsv") else []
        st2 = _steps(f"{a.after}/readers/{x['reader']}/steps.tsv")[0] if x["reader"] in after and os.path.exists(f"{a.after}/readers/{x['reader']}/done.txt") else None
        for k, v in mend_join(x["marks"], rows, st2 or None).items():
            T[f"{g}: {k}"] += v
        fb, fa = f"{x.get('source', '')}/referee.tsv", f"{a.after}/readers/{x['reader']}/referee.tsv"
        if a.after and os.path.exists(fb) and os.path.exists(fa):     # weak programs, by proof: named before mending, named after
            b, e = (weak_entry(open(f, encoding="utf-8", errors="replace")) for f in (fb, fa))
            if b is not None and e is not None:
                T[f"{g}: weak programs by proof: {'a remark' if b else 'no remark'} before, {'a remark' if e else 'none'} after"] += 1
        if x.get("false_mark"):                       # the control: what did the mender do with the mark that is false?
            lab, _ = match_label(x["false_mark"], [q[0] for q in rows])
            k = "no line" if lab is None else next((k for k in kinds if next(q for q in rows if q[0].strip() == lab)[1].lower().startswith(k)), "another wording")
            T[f"false mark: {k}"] += 1; T["false marks handed to a mender"] += 1
            for k2, v in mend_join([m for m in x["marks"] if match_label(x["false_mark"], [m])[0] is None], rows).items():
                T[f"the real marks beside a false one: {k2}"] += v
        if x.get("programs"):                         # mend --programs
            T[f"{g}: proofs with the duty on weak programs"] += 1; T[f"{g}: programs.tsv handed in"] += os.path.exists(f"{d}/programs.tsv")
            if os.path.exists(f"{d}/programs.tsv"):
                for k, v in programs_answers(open(f"{d}/programs.tsv", encoding="utf-8", errors="replace")).items():
                    T[f"{g}: programs the referee found weak: {k}"] += v
        for q in rows:
            k = next((k for k in kinds if q[1].lower().startswith(k)), "another wording"); T[f"{g}: lines of mend.tsv: {k}"] += 1
            if len(q) >= 4:
                T[f"{g}: lines of mend.tsv, the result rests on the step: {q[3].lower()[:3]}"] += 1
        for k2, v in mend_where(x["marks"], rows, f"{d}/proof/steps.tsv").items():      # H65: mend.tsv of eight columns
            T[f"{g}: {k2}"] += v
        if x.get("search"):
            log = [l.rstrip("\n").split("\t") for l in open(f"{d}/search_log.tsv", encoding="utf-8", errors="replace")] if os.path.exists(f"{d}/search_log.tsv") else []
            T[f"{g}: search: menders with the tool"] += 1; T[f"{g}: search: menders who called it"] += bool([l for l in log if l[0] != "refused"]); T[f"{g}: search: menders with first.md"] += os.path.exists(f"{d}/first.md")
            for l in log:
                T[f"{g}: search: calls: {l[0]}"] += 1
            T[f"{g}: search: menders whose first.md changed between searches"] += len({l[5] for l in log if len(l) > 5 and l[0] != "refused" and l[5]}) > 1
        if os.path.exists(f"{d}/changes_v2.tsv") and os.path.exists(f"{d}/proof/changes.tsv"):     # readings the mender added or changed
            rd = lambda p: {tuple(y.strip() for y in l.rstrip("\n").split("\t")[:4]) for l in open(p, encoding="utf-8", errors="replace") if l.count("\t") >= 3}
            T[f"{g}: lines of changes_v2.tsv that are not in the reader's changes.tsv"] += len(rd(f"{d}/changes_v2.tsv") - rd(f"{d}/proof/changes.tsv"))
        if a.rerun and os.path.exists(f"{d}/checks/run_all.py"):
            try:
                o = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], cwd=d, capture_output=True, text=True, timeout=180).stdout
            except subprocess.TimeoutExpired:
                o = ""; T[f"{g}: programs that did not end in three minutes"] += 1
            T[f"{g}: menders' checks on rerun: PASS"] += len(re.findall(r"^\S+ PASS", o, re.M)); T[f"{g}: menders' checks on rerun: FAIL"] += len(re.findall(r"^\S+ FAIL", o, re.M))
        if a.show:
            print(f"   {x['reader']}: marked before {x['marks']}" + (f"; planted at [{open(x['flaw'] + '/flaw.tsv', encoding='utf-8').read().split(chr(9))[0].strip()}]" if x.get("flaw") else ""))
            for q in rows:
                print(f"      [{q[0][:44]}] {q[1][:10]}: {q[2][:150]}")
        if x["reader"] in after:
            d2 = f"{a.after}/readers/{x['reader']}"; st, marked = _steps(f"{d2}/steps.tsv")
            if not os.path.exists(f"{d2}/done.txt") or not st:
                T[f"{g}: second referee not handed in"] += 1; continue
            c = next(([y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f"{d2}/referee.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 3), [""])
            v = c[0].lower().strip("`* "); v = "does not stand" if v.startswith("does not") else "stands, with a gap" if "gap" in v else "stands" if v.startswith("stands") else "another wording"
            T[f"{g}: second referee: {v}"] += 1; T[f"{g}: second referee: steps listed"] += len(st); T[f"{g}: second referee: steps marked"] += len(marked)
            T[f"{g}: marks handed back, of the proofs a second referee read"] += len(x["marks"]); T[f"{g}: second referee: proofs without a mark"] += not marked
            if a.show:
                print(f"      second referee: {v}; marked {[q[0][:44] for q in marked]}")
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(T), open(f"{a.mend}/{getattr(a, 'out', None) or 'mendscore.json'}", "w"), indent=1)


def objected_lines(ws):
    """The lines that a referee's "no" in the ninth column objects to: every line it names, but not those of a clause
    that only confirms them ("R103 should stay as it is; R031, R143 are right" objects to R103 alone).  A clause
    with any word of objection keeps its lines; so the doubt goes to holding."""
    out = set()
    for clause in re.split(r";\s*|\.\s+", ws):
        labels = set(re.findall(r"\b[RSX]\d{2,3}\b", clause))
        confirms = re.search(r"\b(is|are|stays?|remains?) (right|correct|fine)\b|\bas proposed\b", clause) and not re.search(r"\b(should|wrong|not|instead|rather|but)\b", clause)
        if not confirms:
            out |= labels
    return out


def argue_verdict_columns(c):
    """The last three columns of a referee's verdict line on an argued matter, whatever order the referee wrote
    them in: (the sentence, is the reader's verdict the right word, are the proposed statuses right).  The sentence
    is the one that is neither a yes, a no nor a dash; lines of the first round have no third column."""
    rest = [x.strip() for x in c[6:9]]; rest += ["-"] * (3 - len(rest))
    short = lambda z: bool(re.match(r"(yes|no)\b", z.lower())) or z in ("-", "")
    long = [i for i, z in enumerate(rest) if not short(z)]
    if len(long) != 1:
        return rest[0], rest[1], rest[2], False
    k = long[0]; others = [z for i, z in enumerate(rest) if i != k]
    return rest[k], others[0], others[1], k != 0


def cmd_refscore(a):
    """The referees' verdicts: on the proofs as handed in, and on the proofs with a planted error (found = the
    referee does not say `stands`; the step it names is printed beside the planted one for the eye)."""
    T = collections.Counter(); each = []
    for x in json.load(open(f"{a.dest}/readers/index.json")):
        d = f"{a.dest}/readers/{x['reader']}"; g = "planted" if x["planted"] else "as handed in"; T[f"{g}: referees"] += 1
        if not os.path.exists(f"{d}/done.txt") or not os.path.exists(f"{d}/referee.tsv"):
            T[f"{g}: not handed in"] += 1; continue
        c = next(([y.strip() for y in l.rstrip("\n").split("\t")] for l in open(f"{d}/referee.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 3), [])
        c += ["-"] * (9 - len(c)); v = c[0].lower().strip("`* ")
        v = "does not stand" if v.startswith("does not") else "stands, with a gap" if "gap" in v else "stands" if v.startswith("stands") else "another wording"
        T[f"{g}: {v}"] += 1; T[f"{g}: the statement is the page's: {c[3].lower()[:8]}"] += 1
        T[f"{g}: checks of the first reader that test less than claimed"] += int(m.group()) if (m := re.search(r"\d+", c[4])) else 0
        if x.get("brief") == "scholar_referee_argue.md":
            c[6], c[7], c[8], moved = argue_verdict_columns(c)      # a referee may have put the sentence last
            T[f"{g}: referees who wrote the last two columns in the other order"] += moved
            T[f"{g}: the reader's verdict is the right word: " + ("yes" if c[7].lower().startswith("yes") else "no" if c[7].lower().startswith("no") else "not said")] += 1
            T[f"{g}: the statuses the reader proposes are the right ones: " + ("yes" if c[8].lower().startswith("yes") else "no" if c[8].lower().startswith("no") else "not said or none proposed")] += 1
        ok = bad = 0; second = None
        if os.path.exists(f"{d}/steps.tsv"):            # the second brief: one line a step, column 4 says whether it follows from what it cites
            st = [l.rstrip("\n").split("\t") for l in open(f"{d}/steps.tsv", encoding="utf-8", errors="replace") if l.count("\t") >= 3]
            T[f"{g}: steps listed"] += len(st); T[f"{g}: steps said not to follow from what they cite"] += sum(said_no(q[3]) for q in st)
            T[f"{g}: steps entered as neither yes nor no"] += sum(said_neither(q[3]) for q in st)
            T[f"{g}: steps whose claim is entered as not true"] += sum(bool(re.match(r"no(?!t)", q[1].strip().lower())) for q in st)
            marked = [q for q in st if said_no(q[3])]
            if x.get("brief") == "scholar_referee_argue.md":      # an argued matter: column 5 says whether the step is where the reader says
                # does the result rest on the step the verdict line names?  Decidable without reading the report: another
                # line of the referee's own table cites that step (registered for H62 on 1927 and 1934)
                labels = {q[0].strip() for q in st}; named = next((t for t in re.findall(r"[A-Za-z]*\d+[a-z]?", c[2]) if t in labels), None)
                cited = bool(named) and any(re.search(r"(?<![A-Za-z0-9])" + re.escape(named) + r"(?![A-Za-z0-9])", q[2]) for q in st if q[0].strip() != named)
                second = v == "does not stand" or cited
                T[f"{g}: the step named in the verdict line is cited by another step"] += cited; T[f"{g}: a second referee is called (does not stand, or a cited step is marked)"] += second
                w = [q[4].strip().lower() if len(q) >= 5 else "" for q in st]
                T[f"{g}: steps where the reader says: yes"] += sum(y.startswith("yes") for y in w)
                T[f"{g}: steps where the reader says: in part"] += sum(y.startswith("in part") for y in w)
                T[f"{g}: steps where the reader says: no"] += sum(bool(re.match(r"no(?!t)", y)) for y in w)
                T[f"{g}: steps where the reader says: not applicable (supplied)"] += sum(y in ("-", "") for y in w)
            elif any(len(q) >= 5 for q in st):          # the third brief: column 5 says whether the result of the item rests on the step
                T[f"{g}: marked steps on which the result rests"] += sum(len(q) >= 5 and q[4].strip().lower().startswith("yes") for q in marked)
                T[f"{g}: marked steps on which the result does not rest"] += sum(len(q) >= 5 and said_no(q[4]) for q in marked)
                T[f"{g}: steps on which the result is said to rest"] += sum(len(q) >= 5 and q[4].strip().lower().startswith("yes") for q in st)
            if getattr(a, "show", False):
                print(f"   {x['reader']}: marked " + "; ".join(f"[{q[0][:44]}]" + (f" rests: {q[4].strip()[:3]}" if len(q) >= 5 else "") for q in marked))
        if a.rerun and os.path.exists(f"{d}/checks/run_all.py"):
            try:
                o = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], cwd=d, capture_output=True, text=True, timeout=180).stdout
            except subprocess.TimeoutExpired:
                o = ""
            ok = len(re.findall(r"(?m)^\S+\s+PASS\b", o)); bad = len(re.findall(r"(?m)^\S+\s+FAIL\b", o))
            T[f"{g}: the referees' own checks on my rerun: PASS"] += ok; T[f"{g}: the referees' own checks on my rerun: FAIL"] += bad
        e = dict(reader=x["reader"], of=x["of"], planted=x["planted"], first=x["verdict"], verdict=v, certainty=c[1], step=c[2][:80], passed=ok, failed=bad)
        if x.get("brief") == "scholar_referee_argue.md":
            e["right_word"] = c[7][:80]; e["right_status"] = c[8][:120]; e["second_referee"] = second
        if x["planted"]:
            f = f"{x.get('flaw') or a.dest + '/flaw/' + x['of']}/flaw.tsv"
            e["planted_step"] = open(f, encoding="utf-8", errors="replace").read().split("\t")[0].strip()[:80] if os.path.exists(f) else "?"
            T["planted: found (the referee does not say stands)"] += v != "stands"
            if a.show:
                print(f"   {x['reader']}: planted at [{e['planted_step']}], referee: {v}, names [{e['step']}]")
        each.append(e)
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    json.dump(dict(counts=dict(T), each=each), open(f"{a.dest}/refscore.json", "w"), indent=1)


def cmd_export(a):
    """What the readers of OUT wrote (no photographs, no tools, no working images), under DEST/READER/: the form in
    which a round goes into the repository.  --plants adds the record of planted errors (after the scoring)."""
    top = ("outline.md", "unit.md", "method.md", "ledger.tsv", "proofs.md", "answers.tsv", "answers.md", "done.txt")
    n = 0; rows = []
    for u, rd in units(a.out):
        dst = f"{a.dest}/{u['reader']}"; os.makedirs(dst, exist_ok=True)
        for f in top:
            if os.path.exists(f"{rd}/{f}"):
                shutil.copyfile(f"{rd}/{f}", f"{dst}/{f}"); n += 1
        for pg in u["pages"]:
            for f in ("argument.md", "changes.tsv", "loop.tsv"):
                if os.path.exists(f"{rd}/{pg['pid']}/{f}"):
                    os.makedirs(f"{dst}/{pg['pid']}", exist_ok=True); shutil.copyfile(f"{rd}/{pg['pid']}/{f}", f"{dst}/{pg['pid']}/{f}"); n += 1
        if os.path.isdir(f"{rd}/checks"):
            for f in sorted(os.listdir(f"{rd}/checks")):
                if f.endswith(".py") and os.path.getsize(f"{rd}/checks/{f}") < 200_000:
                    os.makedirs(f"{dst}/checks", exist_ok=True); shutil.copyfile(f"{rd}/checks/{f}", f"{dst}/checks/{f}"); n += 1
        rows.append(u["reader"] + "\t" + ", ".join(pg["pid"] for pg in u["pages"]))
        pf = f"{a.out}/plants/{u['reader']}.json"
        if a.plants and os.path.exists(pf) and json.load(open(pf)):
            open(f"{dst}/PLANTED.tsv", "w", encoding="utf-8").write("# formulas that were changed in this reader's page text on purpose, as a control (page, token, kind, original, planted)\n" + "".join(
                f"{x['page']}\t{x['token']}\t{x['kind']}\t{x['original']}\t{x['planted']}\n" for x in json.load(open(pf))))
    open(f"{a.dest}/index.tsv", "a", encoding="utf-8").write("\n".join(rows) + "\n")
    print(f"{a.dest}: {len(rows)} units, {n} files")


def read_ledger(rd):
    """ledger.tsv of a ledger reader -> [{id, page, place, kind, asserts, claim, result, repair, ink, status, earlier, note}]."""
    out = []; p = f"{rd}/ledger.tsv"
    if not os.path.exists(p):
        return out
    names = ("id", "page", "place", "kind", "asserts", "claim", "result", "repair", "ink", "status", "earlier", "note")
    for ln in open(p, encoding="utf-8", errors="replace"):
        c = [x.strip() for x in ln.rstrip("\n").split("\t")]
        if len(c) < 7 or not re.fullmatch(r"L\d+[a-z]?", c[0]):
            continue
        d = dict(zip(names, c + ["-"] * (len(names) - len(c)))); r = d["result"].upper()
        d["result"] = "PASS" if r.startswith("PASS") else "FAIL" if r.startswith("FAIL") else "not checkable"
        e = d["earlier"].lower(); d["earlier"] = next((x for x in ("required", "allowed", "contradicted") if e.startswith(x)), "-")
        st = d["status"].lower()
        d["status"] = next((x for x in ("holds as read", "holds with a change", "fails on the paper", "open", "not checkable") if st.startswith(x)), "other")
        out.append(d)
    return out


def cmd_ledgerscore(a):
    """The computed ledgers of OUT: sizes, what became of the FAILs, the earlier readers' formula decisions, the
    readers' changes, the planted errors (OUT/plants), and with --rerun whether checks/run_all.py prints the ledger's
    results again."""
    import subprocess
    from formulas import fnorm
    T = collections.Counter(); P = collections.Counter(); plants = []; odd = []
    for u, rd in units(a.out):
        r = u["reader"]; L = read_ledger(rd); T["units"] += 1; T["units with a ledger"] += bool(L); T["units done"] += os.path.exists(f"{rd}/done.txt")
        T["units with proofs.md"] += os.path.exists(f"{rd}/proofs.md")
        for d in L:
            T["claims"] += 1; T[f"result: {d['result']}"] += 1; T[f"kind: {d['kind'].lower()[:12]}"] += 1
            if d["result"] == "FAIL":
                T[f"FAIL, status: {d['status']}"] += 1
            if d["earlier"] != "-":
                src = "asked" if d["note"].lower().startswith("asked") else "first" if d["note"].lower().startswith("first") else "unmarked"
                T[f"earlier decision ({src}): {d['earlier']}"] += 1
        if a.rerun and os.path.exists(f"{rd}/checks/run_all.py"):
            try:
                o = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], cwd=rd, capture_output=True, text=True, timeout=180).stdout
            except Exception as e:
                o = ""; T["rerun: did not finish"] += 1
            got = {}
            for ln in o.split("\n"):
                c = [x.strip() for x in ln.split("\t")]
                if len(c) >= 2 and re.fullmatch(r"L\d+[a-z]?", c[0]):
                    got[c[0]] = "PASS" if c[1].upper().startswith("PASS") else "FAIL" if c[1].upper().startswith("FAIL") else "other"
            for d in L:
                if d["result"] in ("PASS", "FAIL"):
                    T["rerun: " + ("the same result" if got.get(d["id"]) == d["result"] else "no such line printed" if d["id"] not in got else "another result")] += 1
                    if d["id"] in got and got[d["id"]] != d["result"]:
                        odd.append(f"{r} {d['id']}: ledger {d['result']}, rerun {got[d['id']]}")
        ch = {}
        for pg in u["pages"]:
            base = json.load(open(f"{a.out}/base/{pg['name']}.json", encoding="utf-8")); ids = json.load(open(f"{a.out}/ids/{pg['name']}.json"))
            for c in read_changes(f"{rd}/{pg['pid']}"):
                ch.setdefault((pg["name"], c["id"]), []).append(c)
                if c["verdict"] != "keep":
                    j = ids.get(c["id"]); lay = (base[j].get("layer") or "-") if j is not None else "-"
                    T[f"changes.tsv: {c['verdict']}, {'formula' if '$' in c['new'] else 'word'}, row type {lay}"] += 1
        pf = f"{a.out}/plants/{r}.json"
        for x in (json.load(open(pf)) if os.path.exists(pf) else []):
            lines = ch.get((x["page"], x["token"]), []); want = fnorm(x["original"].strip().strip(".,;:").strip("$"))
            def first(c):
                return fnorm(c["new"].split(" | ")[0].strip().strip(".,;:").strip("$"))
            row = re.match(r"r\d+", x["token"]).group(0)
            inled = [d for d in L if row in d["place"] and re.sub(r"\D", "", d["page"]).lstrip("0") == re.sub(r"\D", "", x["page"]).lstrip("0")]
            if any(c["verdict"] in ("change", "doubt") and first(c) == want for c in lines):
                res = "restored"
            elif any(c["verdict"] != "keep" for c in lines):
                res = "flagged, not restored"
            elif any(d["result"] == "FAIL" for d in inled):
                res = "failed in the ledger, no change entered"
            elif inled:
                res = "in the ledger, passed or not checkable"
            else:
                res = "not in the ledger"
            x = dict(x, reader=r, result=res); plants.append(x)
            P["plants"] += 1; P[res] += 1; P[f"{res} | kind {x['kind']}"] += 1; P[f"{res} | row type {x['layer']}"] += 1
            if not x["whole"]:
                P[f"{res} | whole.md shows the original"] += 1
    for k in sorted(T):
        print(f"{k}: {T[k]}")
    for k in sorted(P):
        print(f"{k}: {P[k]}")
    for x in odd[:20]:
        print("  ", x)
    json.dump(dict(counts=dict(T), plants=dict(P), each=plants, odd=odd), open(f"{a.out}/ledgerscore.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
