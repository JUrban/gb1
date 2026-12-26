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

import argparse, collections, json, os, re, shutil, sys, types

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
    reader changed and that the chain marks as sure (class H).  OUT/index.json: spelling -> files pNNN_rRR_wKK.png."""
    from PIL import Image
    import collate as C
    import pipeline
    from edition import machine
    from earlier_pages import marks_of
    core = CORE
    index = collections.defaultdict(list); os.makedirs(a.out, exist_ok=True); n = 0
    for run, mp in zip(a.run.split(","), a.map.split(",")):
        mapping = C.page_numbers(mp); marks = marks_of(run, machine.calibration(pipeline.defaults()["calibration"]))
        only = set(a.only.split(",")) if a.only else None
        for m in json.load(open(f"{run}/pages.json")):
            name = m["name"]; num = mapping.get(name)
            if num is None or (only and name not in only) or not os.path.exists(f"{run}/readings/{name}.json"):
                continue
            boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{run}/lines/{name}.json"))["lines"]}
            first = {l["line"]: l for l in json.load(open(f"{run}/readings/{name}.json", encoding="utf-8"))["lines"]}
            pg = None; rows = marks(name)
            for row, ws in rows.items():
                l = first.get(row) or {}; sp = l.get("spans") or []
                if row not in boxes or not ws or len(sp) != len(ws) or not l.get("w"):
                    continue
                x0, y0, x1, y1 = boxes[row]; sc = (x1 - x0) / l["w"]
                for k, (w, s) in enumerate(zip(ws, sp), 1):
                    key = core(w["tok"])
                    if w.get("cls") != "H" or len(key) < 3 or core(s[0]) != key or len(index[key]) >= a.per:
                        continue
                    if pg is None:
                        pg = Image.open(f"{run}/pages/{name}.png").convert("L")
                    c = pg.crop((max(0, int(x0 + s[1] * sc) - 14), max(0, y0 - 4), min(pg.width, int(x0 + s[2] * sc) + 14), min(pg.height, y1 + 4)))
                    fn = f"p{num:03d}_r{row:02d}_w{k:02d}.png"; c.save(f"{a.out}/{fn}"); index[key].append(fn); n += 1
    json.dump(index, open(f"{a.out}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"{a.out}: {n} cuttings of {len(index)} spellings")


CORE = lambda w: re.sub(r"[^a-zäöüß]", "", w.lower())


def check_sheets(d, tokens, ids, galleries, number, W=1500):
    """d/check/rNN.png: the row, and under it for every word of the reading up to three cuttings of the same word
    from elsewhere (never from this page).  galleries = [(folder, index, mark)]."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    rows = collections.defaultdict(list)
    for tid, i in ids.items():
        r, j = tid[1:].split("."); rows[int(r)].append((int(j), tokens[i]["text"]))
    os.makedirs(f"{d}/check", exist_ok=True); n = with_ = 0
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
            key = CORE(t)
            if "$" in t or "¤" in t or len(key) < 3:
                continue
            cuts = []; star = ""
            for gdir, gix, mark in galleries:
                for f in gix.get(key, []):
                    m = re.match(r"p(\d+)_r", f)
                    if (m and int(m.group(1)) == number) or len(cuts) >= 3:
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


def link_tree(src, dst):
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(src):
        try:
            os.link(f"{src}/{f}", f"{dst}/{f}")
        except OSError:
            shutil.copyfile(f"{src}/{f}", f"{dst}/{f}")


def cmd_round2(a):
    """A second reader's folders for units of OUT1: the pages as issued (not the first reader's working files), the
    first reader's results under first/ (not for --variant proof), cuttings from the manuscript itself, check sheets."""
    index1 = {u["reader"]: u for u in json.load(open(f"{a.out1}/readers/index.json"))}
    ixf = f"{a.out}/readers/index.json"; index = json.load(open(ixf)) if os.path.exists(ixf) else []
    for sub in ("base", "ids"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    brief = dict(proof="scholar_loop_proof.md", repeat="scholar_loop.md").get(a.variant, "scholar_loop_round2.md")
    for reader in a.units.split(","):
        u = index1[reader]; src = f"{a.out1}/readers/{reader}"; rd = f"{a.out}/readers/{reader}"
        assert not os.path.exists(rd), f"{rd} is there already"; os.makedirs(rd)
        gal = a.gallery or f"{src}/gallery"; gals = [(f"{rd}/gallery", json.load(open(f"{gal}/index.json", encoding="utf-8")), "")]
        link_tree(gal, f"{rd}/gallery")
        if a.gallery2:
            link_tree(a.gallery2, f"{rd}/gallery2"); gals.append((f"{rd}/gallery2", json.load(open(f"{a.gallery2}/index.json", encoding="utf-8")), "*"))
        for f in ("title.md", "NOTE.md", "sigla.png") + (() if a.variant == "proof" else ("whole.md",)):
            if os.path.exists(f"{src}/{f}"):
                shutil.copyfile(f"{src}/{f}", f"{rd}/{f}")
        shutil.copytree(f"{src}/notation", f"{rd}/notation", copy_function=shutil.copyfile)
        shutil.copyfile(f"{HERE}/config/{brief}", f"{rd}/TASK.md")
        os.makedirs(f"{rd}/tools"); shutil.copyfile(f"{HERE}/config/scholar_tools/compare.py", f"{rd}/tools/compare.py")
        if a.variant in ("referee", "continue"):
            os.makedirs(f"{rd}/first")
            for f in ("outline.md", "unit.md"):
                if os.path.exists(f"{src}/{f}"):
                    shutil.copyfile(f"{src}/{f}", f"{rd}/first/{f}")
        n = w = 0
        for pg in u["pages"]:
            pid, name = pg["pid"], pg["name"]; d = f"{rd}/{pid}"; os.makedirs(f"{d}/rows")
            for f in sorted(os.listdir(f"{src}/{pid}")):
                if f in ("text.md", "overview.jpg") or re.fullmatch(r"sheet_\d+-\d+\.png", f):
                    shutil.copyfile(f"{src}/{pid}/{f}", f"{d}/{f}")
            for f in sorted(os.listdir(f"{src}/{pid}/rows")):
                if re.fullmatch(r"r\d+_[ab]\.(png|jpg)", f):
                    shutil.copyfile(f"{src}/{pid}/rows/{f}", f"{d}/rows/{f}")
            if a.variant in ("referee", "continue"):
                os.makedirs(f"{rd}/first/{pid}")
                for f in ("argument.md", "changes.tsv", "loop.tsv"):
                    if os.path.exists(f"{src}/{pid}/{f}"):
                        shutil.copyfile(f"{src}/{pid}/{f}", f"{rd}/first/{pid}/{f}")
            for sub in ("base", "ids"):
                shutil.copyfile(f"{a.out1}/{sub}/{name}.json", f"{a.out}/{sub}/{name}.json")
            if a.variant != "repeat":
                x, y = check_sheets(d, json.load(open(f"{a.out}/base/{name}.json", encoding="utf-8")), json.load(open(f"{a.out}/ids/{name}.json")), gals, pg["number"])
                n += x; w += y
        index.append(dict(u, variant=a.variant, first=a.out1))
        print(f"{reader} ({a.variant}): {len(u['pages'])} pages, words on the check sheets {n}, with cuttings {w}")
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
        v = c[1].lower(); v = "change" if v.startswith("change") else "open" if v.startswith("open") else "keep"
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
    p = sub.add_parser("round2"); p.add_argument("out1"); p.add_argument("out"); p.add_argument("--units", required=True)
    p.add_argument("--variant", required=True, choices=("referee", "continue", "proof", "repeat")); p.add_argument("--gallery"); p.add_argument("--gallery2"); p.set_defaults(f=cmd_round2)
    p = sub.add_parser("collect"); p.add_argument("out"); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_collect)
    p = sub.add_parser("score1927"); p.add_argument("out"); p.add_argument("--blocks", default=""); p.add_argument("--plan")
    p.add_argument("--run", default=os.path.join(HERE, "data/ms1927/LAY")); p.add_argument("--map", default=os.path.join(HERE, "annotations/ms1927/mapping.json")); p.add_argument("--min", type=int, default=60); p.add_argument("--each", action="store_true")
    p.add_argument("--quiet", action="store_true"); p.add_argument("--tag", default="dev"); p.set_defaults(f=cmd_score1927)
    p = sub.add_parser("scorefolds"); p.add_argument("out"); p.add_argument("--min", type=int, default=60); p.add_argument("--each", action="store_true"); p.set_defaults(f=cmd_scorefolds)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
