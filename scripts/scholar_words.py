#!/usr/bin/env python
"""A reader who follows the argument, on words (notebook H27).

One reader per page of a cross-validation fold: the chain has read the page blind, the transcription of the page
is the key and is in no packet.  Two steps, the second only after the first is written down:
  1. forecast: the page as the chain reads it (final reading after the image pass, with its doubt marks) and the
     neighbouring pages as text; no photograph.  The reader writes what the page argues and where the reading
     cannot be right, with candidates.
  2. ink: the row strips, for every row with a forecast a sheet with examples of the candidate words from other
     pages, and the gallery.  The reader decides keep / change / open, and may change other words it then sees.

  scholar_words.py packets OUT --groups "8,9;41,42"     step 1 folders OUT/readers/wNN
  scholar_words.py ink OUT                              after step 1: strips, sheets and gallery into the folders
  scholar_words.py score OUT [--min 60]                 against the transcription (scored rows of the folds)
"""
import argparse, collections, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts", f"{HERE}/src", HERE]
TEST = [25, 45, 64, 85, 91, 113]
ARM = "a1_lmb"
_cache = {}


def _folds():
    import cv
    if "folds" not in _cache:
        _cache["folds"] = [sorted(f["pages"]) for f in cv.load_folds()["folds"]]
    return _cache["folds"]


def fold_of(page):
    return next((k for k, pages in enumerate(_folds()) if page in pages), None)


def clean(t):
    from htr.charset import normalize
    return " ".join(normalize(t).split())


def _answers(k):
    from look_again import load_answers
    if ("ans", k) not in _cache:
        _cache[("ans", k)] = (load_answers([f"{HERE}/data/correct/{ARM}/text_v1_opus/f{k}"])[0], load_answers([f"{HERE}/data/correct/{ARM}/look_v1_opus/f{k}"])[0])
    return _cache[("ans", k)]


def _scored(k):
    import cv
    if "lines" not in _cache:
        _cache["lines"] = cv.arm_lines(ARM)
    return {(key[0], int(key[1])): r["text"] for key, r in _cache["lines"][k][1].items()}


def page_reading(page):
    """Rows of a fold page as the chain read it blind: [{row, toks, ps, first, ref}]; ref (the transcription's
    tokens) only for the rows the folds are scored on, and never written into a packet."""
    import newwords as NW
    from look_again import marks2
    from htr.charset import normalize
    k = fold_of(page); assert k in (0, 1, 2), f"page {page} has no blind reading"
    d = json.load(open(f"{HERE}/data/cv/{ARM}/p{page:03d}.json", encoding="utf-8")); assert d["blind"]
    a1, a2 = _answers(k); ref = _scored(k)
    if ("vocab", k) not in _cache:
        _cache[("vocab", k)] = NW.vocabulary(without=list(_folds()[k]) + TEST)
        _cache["cal"] = json.load(open(f"{HERE}/config/look_again_calibration_kind.json", encoding="utf-8"))
    vocab, cal = _cache[("vocab", k)], _cache["cal"]; rows = []
    for l in d["lines"]:
        li = int(l["line"]); first = (l.get("lm_text") or "").split()
        cf = l.get("confusion") or []; conf = [c[1] for c in cf] if len(cf) == len(first) else None
        v1, v2 = a1.get((page, li)) or {}, a2.get((page, li))
        now = clean(v1.get("strict") or " ".join(first)).split()
        decl = [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure")) for c in v1.get("changes") or []]
        fin = clean(v2["final"]).split() if v2 and (v2.get("final") or "").strip() else None
        out = fin if fin is not None else now
        marks = list(marks2(first, conf, now, decl, fin, (v2 or {}).get("checks")))
        ps = [NW.kind_p(cal, cat, NW.kind(tok, vocab)) for tok, cat in marks] if len(marks) == len(out) else [0.7] * len(out)
        r = ref.get((page, li))
        rows.append(dict(row=li, toks=out, ps=ps, first=first, ref=r.split() if r is not None else None, crop=os.path.exists(f"{HERE}/data/linecrops/p{page:03d}/l{li:02d}.jpg")))
    return rows


def shown(tok, p):
    if "¤" in tok or not re.search(r"[a-zäöüß]", tok):
        return tok
    return f"[{tok}?]" if p < 0.6 else f"{tok}?" if p < 0.8 else tok


def page_text(page):
    out = [f"# Page {page} as the chain reads it", "",
           "Rows in reading order.  Each row is given twice: as text, and with its words numbered.  `¤` stands for a formula in the row "
           "(formulas are not your task).  `Wort?` is a word the chain is not sure of, `[Wort?]` one it is very unsure of.  Under some rows, "
           "`first:` is what the recogniser had read before two readers changed it.", ""]
    for r in page_reading(page):
        if not r["toks"]:
            if r["crop"]:
                out += [f"r{r['row']:02d}  (ink, no reading)", ""]
            continue
        out.append(f"r{r['row']:02d}  " + " ".join(shown(t, p) for t, p in zip(r["toks"], r["ps"])))
        out.append("     " + " ".join(f"{i}:{t}" for i, t in enumerate(r["toks"], 1)))
        if r["first"] and r["first"] != r["toks"]:
            out.append("     first: " + " ".join(r["first"]))
        out.append("")
    return "\n".join(out)


def neighbour_text(q):
    """A neighbouring page as context: the chain's blind reading where the page belongs to a fold read blind (its
    transcription is a key), the transcription elsewhere; nothing for a test page."""
    if q < 1 or q > 125 or q in TEST:
        return None
    if fold_of(q) in (0, 1, 2):
        rows = [" ".join(shown(t, p) for t, p in zip(r["toks"], r["ps"])) for r in page_reading(q) if r["toks"]]
        return f"# Page {q}, as the chain reads it (same marks as on your page; not your task)\n\n" + "\n".join(rows) + "\n"
    d = json.load(open(f"{HERE}/data/readings_a1c/p{q:03d}.json", encoding="utf-8"))
    rows = [(l.get("text") or "").strip() if l.get("spec") == "T" and (l.get("text") or "").strip() else "⟨row without transcription⟩" for l in d["lines"]]
    return f"# Page {q}, the expert's transcription (context; not your task)\n\n" + "\n".join(rows) + "\n"


def cmd_packets(a):
    groups = [[int(x) for x in g.split(",")] for g in a.groups.split(";")]; index = []
    for i, pages in enumerate(groups, 1):
        assert len({fold_of(p) for p in pages}) == 1, "the pages of one reader must belong to one fold (one gallery)"
        rd = f"{a.out}/readers/w{i:02d}"; os.makedirs(rd, exist_ok=True)
        for p in pages:
            d = f"{rd}/page{p:03d}"; os.makedirs(d, exist_ok=True)
            open(f"{d}/text.md", "w", encoding="utf-8").write(page_text(p))
            for q, name in ((p - 1, "before.md"), (p + 1, "after.md")):
                t = neighbour_text(q)
                if t and q not in pages:
                    open(f"{d}/{name}", "w", encoding="utf-8").write(t)
        shutil.copyfile(f"{HERE}/config/scholar_words.md", f"{rd}/TASK.md")
        index.append(dict(reader=f"w{i:02d}", pages=pages, fold=fold_of(pages[0])))
        print(f"w{i:02d}: pages {pages} (fold {fold_of(pages[0])}) | rows", [sum(bool(r["toks"]) for r in page_reading(p)) for p in pages],
              "| scored rows", [sum(r["ref"] is not None for r in page_reading(p)) for p in pages])
    json.dump(index, open(f"{a.out}/readers/index.json", "w"), indent=1)


def read_tsv(path, n):
    rows = []
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            if len(c) >= n and re.fullmatch(r"r?\d+", c[0].strip()):
                rows.append([x.strip() for x in c])
    return rows


def forecasts(d):
    """pageNNN/forecasts.tsv: row, place (k, or k+ for a word missing after word k), current word, candidates, kind, reason."""
    out = []
    for c in read_tsv(f"{d}/forecasts.tsv", 5):
        m = re.fullmatch(r"(\d+)(\+?)", c[1])
        if m:
            out.append(dict(row=int(c[0].lstrip("r")), k=int(m.group(1)), ins=bool(m.group(2)), current=c[2], cands=[x.strip() for x in c[3].split("|") if x.strip()],
                            kind=c[4], reason=c[5] if len(c) > 5 else ""))
    return out


def decisions(d):
    """pageNNN/decisions.tsv: row, place, keep|change|open, new text, certainty, ink, argument."""
    out = []
    for c in read_tsv(f"{d}/decisions.tsv", 5):
        m = re.fullmatch(r"(\d+)(\+?)", c[1]); cert = re.sub(r"[^0-9]", "", c[4])
        if m:
            out.append(dict(row=int(c[0].lstrip("r")), k=int(m.group(1)), ins=bool(m.group(2)), verdict=c[2].lower(), new=c[3], cert=int(cert) if cert else 0,
                            ink=c[5] if len(c) > 5 else "", argument=c[6] if len(c) > 6 else ""))
    return out


def cmd_ink(a):
    """Step 2 material, written only where step 1 is finished (step1_done.txt): row strips, overview, check sheets, gallery."""
    from PIL import Image, ImageDraw, ImageFont
    import subprocess
    from look_again import core
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    index = json.load(open(f"{a.out}/readers/index.json")); targets = sorted({p for x in index for p in x["pages"]})
    for x in index:
        rd = f"{a.out}/readers/{x['reader']}"
        if not os.path.exists(f"{rd}/step1_done.txt"):
            print(x["reader"], "step 1 not finished: nothing written"); continue
        if os.path.exists(f"{rd}/STEP2_READY.txt"):
            print(x["reader"], "step 2 material is there already: left as it is"); continue
        if not os.path.exists(f"{rd}/step1_frozen"):       # the forecasts as they stood before any ink was issued
            os.makedirs(f"{rd}/step1_frozen")
            for p_ in x["pages"]:
                for fn in ("argument.md", "forecasts.tsv"):
                    if os.path.exists(f"{rd}/page{p_:03d}/{fn}"):
                        shutil.copyfile(f"{rd}/page{p_:03d}/{fn}", f"{rd}/step1_frozen/page{p_:03d}.{fn}")
        gal = f"{a.out}/gallery_f{x['fold']}"
        if not os.path.exists(f"{gal}/index.json"):       # no crop from the fold, a test page or any page that is a target here
            subprocess.run([sys.executable, "-W", "ignore", "-B", f"{HERE}/scripts/look_again.py", "gallery", str(x["fold"]), gal, "--ban", ",".join(map(str, targets))], check=True)
        ix = json.load(open(f"{gal}/index.json", encoding="utf-8"))
        if not os.path.exists(f"{rd}/gallery"):
            shutil.copytree(gal, f"{rd}/gallery", copy_function=shutil.copyfile)
        n_sheets = 0
        for p in x["pages"]:
            d = f"{rd}/page{p:03d}"; os.makedirs(f"{d}/rows", exist_ok=True); os.makedirs(f"{d}/checks", exist_ok=True)
            rows = {r["row"]: r for r in page_reading(p)}
            for li, r in rows.items():
                if r["crop"]:
                    shutil.copyfile(f"{HERE}/data/linecrops/p{p:03d}/l{li:02d}.jpg", f"{d}/rows/r{li:02d}.jpg")
            im = Image.open(f"{HERE}/data/pages/p{p:03d}.png").convert("L"); s = 1400 / max(im.size)
            im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).save(f"{d}/overview.jpg", quality=88)
            by = collections.defaultdict(list)
            for f in forecasts(d):
                by[f["row"]].append(f)
            for li, fs in sorted(by.items()):
                if li not in rows or not rows[li]["crop"]:
                    continue
                W = 1500; strip = Image.open(f"{d}/rows/r{li:02d}.jpg").convert("RGB")
                if strip.width > W - 20:
                    strip = strip.resize((W - 20, max(1, round(strip.height * (W - 20) / strip.width))), Image.LANCZOS)
                parts = [("row", f"row {li:02d}   " + " ".join(f"{i}:{t}" for i, t in enumerate(rows[li]["toks"], 1)), [strip])]
                done = set()
                for f in fs:
                    words = ([("as read", f["current"])] if f["current"] and not f["ins"] else []) + [("candidate", c) for c in f["cands"] if c != "-"]
                    for what, w in words:
                        for piece in w.split():
                            key = core(piece)
                            if not key or key in done:
                                continue
                            done.add(key)
                            crops = [Image.open(f"{gal}/{fn}").convert("RGB") for fn in ix.get(key, [])[:3]]
                            crops = [c if c.height <= 120 else c.resize((max(1, round(c.width * 120 / c.height)), 120), Image.LANCZOS) for c in crops]
                            parts.append((what, f"{what} at word {f['k']}{'+' if f['ins'] else ''}: \"{piece}\" on other pages" + ("" if crops else "  (no example of this spelling in the gallery)"), crops))
                H = sum(34 + (max(c.height for c in cs) + 12 if cs else 0) for _, _, cs in parts) + 10
                sheet = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(sheet); y = 6
                for what, label, cs in parts:
                    dr.text((8, y), label[:150], fill=(150, 0, 0) if what == "row" else (0, 0, 120), font=font if what == "row" else small); y += 30; xx = 10
                    for c in cs:
                        if xx + c.width > W - 10:
                            break
                        sheet.paste(c, (xx, y)); dr.rectangle([xx - 1, y - 1, xx + c.width, y + c.height], outline=(190, 190, 190)); xx += c.width + 24
                    y += (max(c.height for c in cs) + 12 if cs else 0) + 4
                sheet.save(f"{d}/checks/r{li:02d}.jpg", quality=90); n_sheets += 1
        open(f"{rd}/STEP2_READY.txt", "w").write("The photographs, the check sheets and the gallery are in your folder now.  Go on with step 2 of TASK.md.\n")
        print(x["reader"], "pages", x["pages"], "| forecasts", [len(forecasts(f"{rd}/page{p:03d}")) for p in x["pages"]], "| check sheets", n_sheets, "| gallery spellings", len(ix))


def apply_decisions(toks, ds, minimum=60):
    """The row after the reader's changes at or above the certainty.  A change replaces word k by the new text (`-`
    deletes it); with `k+` the new text is put after word k (0+ at the start of the row)."""
    toks = list(toks)
    for d in sorted((d for d in ds if d["verdict"].startswith("change") and d["cert"] >= minimum), key=lambda d: (-d["k"], not d["ins"])):
        new = [] if d["new"].strip() in ("-", "") else clean(d["new"]).split()
        if d["ins"]:
            if 0 <= d["k"] <= len(toks):
                toks[d["k"]:d["k"]] = new
        elif 1 <= d["k"] <= len(toks):
            tail = re.search(r"[.,;:!?)“\"]+$", toks[d["k"] - 1])
            if new and tail and re.search(r"[a-zäöüß0-9]$", new[-1]):     # the reader names the word; the stop after it stays
                new = new[:-1] + [new[-1] + tail.group(0)]
            toks[d["k"] - 1:d["k"]] = new
    return toks


def errors(ref, out):
    from correct import pairs
    return sum(1 for i, j in pairs(ref, out) if i is None or j is None or ref[i] != out[j])


def cmd_score(a):
    index = json.load(open(f"{a.out}/readers/index.json")); T = collections.Counter(); per_page = {}; detail = []
    for x in index:
        for p in x["pages"]:
            d = f"{a.out}/readers/{x['reader']}/page{p:03d}"; fs, ds = forecasts(d), decisions(d)
            by = collections.defaultdict(list)
            for dd in ds:
                by[dd["row"]].append(dd)
            fby = collections.defaultdict(list)
            for f in fs:
                fby[f["row"]].append(f)
            pp = collections.Counter()
            for r in page_reading(p):
                li, ref = r["row"], r["ref"]; mine = by.get(li, [])
                T["decisions"] += len(mine)
                for dd in mine:
                    T[f"decision: {dd['verdict'].split()[0] if dd['verdict'] else '?'}"] += 1
                live = [dd for dd in mine if dd["verdict"].startswith("change") and dd["cert"] >= a.min]
                if ref is None:
                    T["changes on rows that are not scored"] += len(live); continue
                e0 = errors(ref, r["toks"]); e1 = errors(ref, apply_decisions(r["toks"], mine, a.min))
                pp["ref"] += len(ref); pp["before"] += e0; pp["after"] += e1; pp["rows"] += 1
                for dd in live:
                    de = errors(ref, apply_decisions(r["toks"], [dd], a.min)) - e0
                    what = "repaired" if de < 0 else "broken" if de > 0 else "no better, no worse"
                    T[f"change on a scored row: {what}"] += 1
                    detail.append(dict(page=p, row=li, k=dd["k"], ins=dd["ins"], new=dd["new"], cert=dd["cert"], result=what, delta=de))
                # step 1 alone: what the forecasts knew before any ink
                from correct import pairs
                o2r = {j: i for i, j in pairs(ref, r["toks"]) if j is not None and i is not None}
                # does the look at the ink tell right words from wrong ones, also where it cannot name the word?
                for dd in mine:
                    if dd["ins"] or not (1 <= dd["k"] <= len(r["toks"])):
                        continue
                    i = o2r.get(dd["k"] - 1); wrong = i is None or ref[i] != r["toks"][dd["k"] - 1]
                    v = "change" if dd in live else "open" if dd["verdict"].startswith("open") else "keep"
                    T[f"at a word of a scored row, verdict {v}: the word as read is {'wrong' if wrong else 'right'}"] += 1
                for f in fby.get(li, []):
                    if f["ins"] or not (1 <= f["k"] <= len(r["toks"])):
                        T["forecast of a missing word, or misnumbered"] += 1; continue
                    i = o2r.get(f["k"] - 1); wrong = i is None or ref[i] != r["toks"][f["k"] - 1]
                    T["forecast at a word"] += 1; T["   the word there is wrong"] += wrong
                    T["   and the transcription's word is among the candidates"] += bool(wrong and i is not None and ref[i] in [clean(c) for c in f["cands"]])
                    T["   and it is the first candidate"] += bool(wrong and i is not None and f["cands"] and ref[i] == clean(f["cands"][0]))
            per_page[p] = dict(pp)
            for k_, v in pp.items():
                T[f"scored rows: {k_}"] += v
    for p, pp in sorted(per_page.items()):
        print(f"page {p}: scored rows {pp.get('rows', 0)}, tokens {pp.get('ref', 0)}, differences before {pp.get('before', 0)}, after {pp.get('after', 0)}")
    for k_, v in T.items():
        print(f"{k_}: {v}")
    json.dump(dict(counts=dict(T), pages=per_page, changes=detail), open(f"{a.out}/score_{a.min}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def cmd_kinds(a):
    """What the differences between the chain's reading and the transcription are on the pages of a run, by kind
    (counts only), and how many of each kind stand at a forecast or at a decision of the readers."""
    from correct import pairs
    core = lambda t: re.sub(r"[^a-zäöüß]", "", t or "")
    K, F, D = collections.Counter(), collections.Counter(), collections.Counter()
    for x in json.load(open(f"{a.out}/readers/index.json")):
        for p in x["pages"]:
            d = f"{a.out}/readers/{x['reader']}/page{p:03d}"
            fc = {(f["row"], f["k"]) for f in forecasts(d) if not f["ins"]}
            dc = {(f["row"], f["k"]) for f in decisions(d) if not f["ins"] and not f["verdict"].startswith("keep")}
            for r in page_reading(p):
                if r["ref"] is None:
                    continue
                for i, j in pairs(r["ref"], r["toks"]):
                    x1 = r["ref"][i] if i is not None else None; y = r["toks"][j] if j is not None else None
                    if x1 == y:
                        continue
                    kind = ("token only the reading has" if x1 is None else "token of the transcription without partner" if y is None else
                            "formula mark, number or punctuation" if "¤" in x1 or "¤" in y or not core(x1) or not core(y) else
                            "punctuation or spelling only" if core(x1) == core(y) else
                            "same beginning (another form or ending)" if core(x1)[:4] == core(y)[:4] else "another word")
                    K[kind] += 1; F[kind] += j is not None and (r["row"], j + 1) in fc; D[kind] += j is not None and (r["row"], j + 1) in dc
    for k, v in K.most_common():
        print(f"{k}: {v} | at a forecast: {F[k]} | at a change or an open of the reader: {D[k]}")


def cmd_verify(a):
    """Packets of H28: every word of every row against cuttings of the same word from other pages.  One sheet per
    row: the row, and under it, word by word, up to two cuttings of the word as read."""
    from PIL import Image, ImageDraw, ImageFont
    import subprocess
    from look_again import core
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    groups = [[int(x) for x in g.split(",")] for g in a.groups.split(";")]; index = []; targets = sorted(p for g in groups for p in g)
    for i, pages in enumerate(groups, 1):
        k = fold_of(pages[0]); assert all(fold_of(p) == k for p in pages)
        rd = f"{a.out}/readers/v{i:02d}"; os.makedirs(rd, exist_ok=True); gal = f"{a.out}/gallery_f{k}"
        if not os.path.exists(f"{gal}/index.json"):
            subprocess.run([sys.executable, "-W", "ignore", "-B", f"{HERE}/scripts/look_again.py", "gallery", str(k), gal, "--ban", ",".join(map(str, targets))], check=True)
        ix = json.load(open(f"{gal}/index.json", encoding="utf-8"))
        if not os.path.exists(f"{rd}/gallery"):
            shutil.copytree(gal, f"{rd}/gallery", copy_function=shutil.copyfile)
        n = words = shownw = 0
        for p in pages:
            d = f"{rd}/page{p:03d}"; os.makedirs(f"{d}/verify", exist_ok=True)
            open(f"{d}/text.md", "w", encoding="utf-8").write(page_text(p))
            im = Image.open(f"{HERE}/data/pages/p{p:03d}.png").convert("L"); s_ = 1400 / max(im.size)
            im.resize((round(im.width * s_), round(im.height * s_)), Image.LANCZOS).save(f"{d}/overview.jpg", quality=88)
            for r in page_reading(p):
                if not r["toks"] or not r["crop"] or not any(core(t) and "¤" not in t for t in r["toks"]):
                    continue
                W = 1500; strip = Image.open(f"{HERE}/data/linecrops/p{p:03d}/l{r['row']:02d}.jpg").convert("RGB")
                if strip.width > W - 20:
                    strip = strip.resize((W - 20, max(1, round(strip.height * (W - 20) / strip.width))), Image.LANCZOS)
                cells = []
                for j, t in enumerate(r["toks"], 1):
                    if "¤" in t or not core(t):
                        continue
                    words += 1
                    cs = [Image.open(f"{gal}/{fn}").convert("RGB") for fn in ix.get(core(t), [])[:2]]
                    cs = [c if c.height <= 110 else c.resize((max(1, round(c.width * 110 / c.height)), 110), Image.LANCZOS) for c in cs]
                    shownw += bool(cs); cells.append((f"{j}: {t}" + ("" if cs else "  (no cutting)"), cs))
                # lay the cells out in lines
                lines, cur, x = [], [], 10
                for label, cs in cells:
                    w = int(max(sum(c.width + 8 for c in cs), small.getlength(label))) + 26
                    if x + w > W - 10 and cur:
                        lines.append(cur); cur, x = [], 10
                    cur.append((x, label, cs)); x += w
                if cur:
                    lines.append(cur)
                H = 34 + strip.height + 12 + sum(28 + max([c.height for _, _, cs in ln for c in cs] or [0]) + 14 for ln in lines) + 8
                sheet = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(sheet)
                dr.text((8, 6), f"row {r['row']:02d}", fill=(150, 0, 0), font=font); sheet.paste(strip, (10, 34)); y = 34 + strip.height + 12
                for ln in lines:
                    h = max([c.height for _, _, cs in ln for c in cs] or [0])
                    for x, label, cs in ln:
                        dr.text((x, y), label, fill=(0, 0, 120), font=small); xx = x
                        for c in cs:
                            sheet.paste(c, (xx, y + 26)); xx += c.width + 8
                    y += 28 + h + 14
                sheet.save(f"{d}/verify/r{r['row']:02d}.jpg", quality=90); n += 1
        shutil.copyfile(f"{HERE}/config/scholar_verify.md", f"{rd}/TASK.md")
        index.append(dict(reader=f"v{i:02d}", pages=pages, fold=k))
        print(f"v{i:02d}: pages {pages} | sheets {n} | words {words}, with a cutting of the word as read {shownw}")
    json.dump(index, open(f"{a.out}/readers/index.json", "w"), indent=1)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("kinds"); p.add_argument("out"); p.set_defaults(f=cmd_kinds)
    p = sub.add_parser("verify"); p.add_argument("out"); p.add_argument("--groups", required=True); p.set_defaults(f=cmd_verify)
    p = sub.add_parser("packets"); p.add_argument("out"); p.add_argument("--groups", required=True, help='pages of each reader, e.g. "8,9;41,42"'); p.set_defaults(f=cmd_packets)
    p = sub.add_parser("ink"); p.add_argument("out"); p.set_defaults(f=cmd_ink)
    p = sub.add_parser("score"); p.add_argument("out"); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
