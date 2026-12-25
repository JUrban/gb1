"""Second pass of the corrector: a reader that sees the row images checks the text corrector's reading.
The reader gets, per page, the recogniser's readings, the reading after the text pass (`now`), row images
(sheets of five labelled rows and the single rows) and a gallery of labelled outlines of the same hand from pages
the fold model has not seen.  Instructions: config/look_again.md.  Results: reports/corrector.md.

    look_again.py gallery FOLD OUT_DIR [--ban PAGES]          (FOLD -1: no fold; the test pages are always left out)
    look_again.py make ARM FOLD OUT_DIR STAGE1_ANSWERS... --pages 3,4,5 [--gallery DIR]
    look_again.py make-pages READINGS OUT_DIR STAGE1_ANSWERS... --pages 3,4,5 [--gallery DIR] [--known]
    look_again.py merge STAGE2_ANSWERS OUT_DIR STAGE1_ANSWERS...
    look_again.py calibrate ARM "STAGE1/f{fold}" "STAGE2/f{fold}" [--out F]
    look_again.py apply READINGS OUT_DIR --stage1 DIR... --stage2 DIR... [--pages ...]
`merge` writes answer files in the layout `correct.py score` reads: `final` replaces strict and best."""
import argparse, collections, glob, json, os, re, shutil, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from correct import CONTEXT_ONLY, load_answers

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BANK = f"{ROOT}/data/wordbank_b4a"
core = lambda t: re.sub(r"[^a-zäöü]", "", t.lower())
squeeze = lambda t: re.sub(r"\s+([.,;:!?)])", r"\1", t).strip()


def label_doubts():
    """{(page, line, token index)} of the words whose transcription is disputed with evidence from the ink
    (config/label_doubts.json): they are no examples of the word they are labelled with."""
    f = f"{ROOT}/config/label_doubts.json"
    return {(d["page"], d["line"], d["k"]) for d in json.load(open(f, encoding="utf-8"))["words"]} if os.path.exists(f) else set()


def gallery_choice(records, banned_pages, per_word=4, doubts=None):
    """{spelling: [record, ...]} of the word-bank crops that may be shown: none from a banned page, no crop with an
    approximate or automatic label, none whose label is disputed (label_doubts), the best-aligned first."""
    doubts = label_doubts() if doubts is None else doubts
    by = collections.defaultdict(list)
    for r in records:
        if r["page"] in banned_pages or r.get("approx") or r.get("auto") or not core(r["tok"]):
            continue
        if (r["page"], r.get("line"), r.get("k")) in doubts:
            continue
        by[core(r["tok"])].append(r)
    return {w: sorted(rs, key=lambda r: -r["logp_char"])[:per_word] for w, rs in sorted(by.items())}


def gallery(a):
    import cv
    from htr.data import TEST_PAGES
    ban = set(TEST_PAGES) | ({int(x) for x in a.ban.split(",")} if a.ban else set()) | (set(cv.fold(a.fold)) if a.fold >= 0 else set())
    recs = [json.loads(ln) for ln in open(f"{BANK}/index.jsonl", encoding="utf-8")]
    os.makedirs(a.out, exist_ok=True)
    ix = {}
    for w, rs in gallery_choice(recs, ban).items():
        ix[w] = [r["id"] + ".png" for r in rs]
        for f in ix[w]:
            assert int(re.search(r"_p(\d+)_", f).group(1)) not in ban
            shutil.copyfile(f"{BANK}/img/{f}", f"{a.out}/{f}")
    json.dump(ix, open(f"{a.out}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(ix)} spellings, {sum(map(len, ix.values()))} crops, none from {len(ban)} banned pages ->", a.out)


def page_text(page, lines, ans, has_image, known=False):
    """Text file of a page for the image reader: raw, first, alternatives 2-5, the text pass's reading and guess.
    With `known` (never for a blind reading), rows the editors transcribed show their transcription instead."""
    out, n = [f"PAGE {page:03d}", ""], 0
    for l in lines:
        li = int(l["line"])
        first = l.get("lm_text")
        if known and l.get("spec") == "T" and (l.get("text") or "").strip():
            out += [f"row {li:02d}", f"  known : {l['text']}", ""]
            continue
        if known and l.get("spec") in CONTEXT_ONLY:
            out += [f"row {li:02d}", f"  {CONTEXT_ONLY[l['spec']]} : {(first or '').strip() or '¤'}", ""]
            continue
        if first is None or not (l.get("nbest") or first.strip()):
            out += [f"row {li:02d}   [not read by the recogniser]" + ("" if has_image(li) else "  (no image)"), ""]
            continue
        v = ans.get((page, li)) or {}
        now = v.get("strict") or first
        best = v.get("best") or now
        out += [f"row {li:02d}", f"  raw   : {l.get('greedy', '')}", f"  first : {first}"]
        alts, seen = [], {squeeze(first)}
        for nb in l.get("nbest") or []:
            t = squeeze(nb["text"])
            if t not in seen:
                seen.add(t); alts.append(nb["text"])
        out += [f"  alt {k:<2d}: {t}" for k, t in enumerate(alts[:4], 2)]
        out.append(f"  now   : {now}")
        if best != now:
            out.append(f"  guess : {best}")
        for c in v.get("changes") or []:
            out.append(f"      changed: {c.get('from')} -> {c.get('to')}   ({c.get('kind')}, {c.get('sure')} %)")
        out.append("")
        n += 1
    return "\n".join(out), n


def make(a):
    """material for pages of a fold (read blind by the fold's model)"""
    import cv
    pages = [int(x) for x in a.pages.split(",")]
    assert all(p in cv.fold(a.fold) for p in pages), "pages must belong to the fold (its model has not seen them)"
    build(a, pages, f"{ROOT}/data/cv/{a.arm}", known=False)


def make_pages(a):
    """material for pages of any readings folder; --known shows transcribed rows with their transcription"""
    build(a, [int(x) for x in a.pages.split(",")], a.readings, known=a.known)


def build(a, pages, readings, known):
    from PIL import Image, ImageDraw, ImageFont
    ans, _ = load_answers(a.stage1)
    for d in ("pages", "sheets", "rows", "answers"):
        os.makedirs(f"{a.out}/{d}", exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except Exception:
        font = ImageFont.load_default()
    W, n_rows, n_sheets = 1560, 0, 0
    eye_ans = None
    if getattr(a, "eye", None):
        import eye as eye_mod
        eye_ans, bad = load_answers(a.eye)
        assert not bad, "unreadable eye answer files"
    for p in pages:
        d = json.load(open(f"{readings}/p{p:03d}.json"))
        assert d["blind"] != known, f"page {p}: a blind reading shows no transcription, another reading must"
        src = lambda li: f"{getattr(a, 'crops', None) or ROOT + '/data/linecrops'}/p{p:03d}/l{li:02d}.jpg"
        crops = [int(l["line"]) for l in d["lines"] if os.path.exists(src(int(l["line"])))]
        os.makedirs(f"{a.out}/rows/p{p:03d}", exist_ok=True)
        for li in crops:
            shutil.copyfile(src(li), f"{a.out}/rows/p{p:03d}/r{li:02d}.jpg")
        text, n = page_text(p, d["lines"], ans, lambda li: li in crops, known)
        if eye_ans is not None:                     # the independent reader's row, as one more line (scripts/eye.py)
            text = eye_mod.with_eye(text, {r: eye_mod.eye_text(v) for (pg, r), v in eye_ans.items() if pg == p})[0]
        open(f"{a.out}/pages/p{p:03d}.txt", "w", encoding="utf-8").write(text)
        n_rows += n
        if known:                                   # the sheets show the rows to be read; known rows stay in rows/ as examples
            skip = {int(l["line"]) for l in d["lines"] if (l.get("spec") == "T" and (l.get("text") or "").strip()) or l.get("spec") in CONTEXT_ONLY}
            crops = [li for li in crops if li not in skip]
        for s in range(0, len(crops), a.per_sheet):
            part, ims = crops[s: s + a.per_sheet], []
            for li in part:
                im = Image.open(src(li)).convert("RGB")
                if im.width > W - 90:
                    im = im.resize((W - 90, max(1, round(im.height * (W - 90) / im.width))), Image.LANCZOS)
                ims.append((li, im))
            sheet = Image.new("RGB", (W, sum(im.height + 14 for _, im in ims) + 10), "white")
            dr, y = ImageDraw.Draw(sheet), 8
            for li, im in ims:
                dr.text((8, y + max(0, im.height // 2 - 16)), f"{li:02d}", fill=(160, 0, 0), font=font)
                sheet.paste(im, (84, y)); y += im.height + 14
                dr.line([(0, y - 7), (W, y - 7)], fill=(200, 200, 200))
            sheet.save(f"{a.out}/sheets/p{p:03d}_rows{part[0]:02d}-{part[-1]:02d}.jpg", quality=92)
            n_sheets += 1
    text = open(f"{ROOT}/config/look_again{'_eye' if eye_ans is not None else ''}{'_known' if known else ''}.md", encoding="utf-8").read()
    if a.gallery:
        shutil.copytree(a.gallery, f"{a.out}/gallery", dirs_exist_ok=True, copy_function=shutil.copyfile)
        n = len(json.load(open(f"{a.gallery}/index.json", encoding="utf-8")))
        text = re.sub(r"\d+ spellings", f"{n} spellings", text)
    open(f"{a.out}/INSTRUCTIONS.md", "w", encoding="utf-8").write(text)
    print(f"{len(pages)} pages, {n_rows} rows with readings, {n_sheets} sheets ->", a.out)


def merged(stage1_rows, stage2_rows):
    """Answer rows of a page after the second pass: {row: {strict, best, changes, checks}}.  A row the image
    reader lists gets its `final` as strict and best; the other rows keep the text pass's answer."""
    rows = {k: dict(v) for k, v in stage1_rows.items()}
    for row, v in (stage2_rows or {}).items():
        fin = (v.get("final") or "").strip()
        if not fin:
            continue
        key = f"{int(row):02d}"
        old = rows.get(key, {})
        rows[key] = {"strict": fin, "best": fin, "changes": old.get("changes") or [], "checks": v.get("checks") or []}
    return rows


DITTO = "„"


def expand_dittos(texts):
    """Ditto marks spelled out: {row: text} of one page (every row that has text) -> {row: (text, source row,
    [(position, word copied)])} for the rows that change.

    The image reader writes what is on the paper, so a row that repeats the row above with ditto marks comes
    back as `¤ „ „ ¤`.  The reading text needs the words.  A run of k >= 2 marks that fills the whole stretch
    between two formula marks (or line ends) is replaced by the k words of the row directly above (after that
    row's own marks were spelled out), taken from the stretch with the same number if it has exactly k words,
    or, if the row above has only one stretch of words at all, from that one if it has k words.  Anything else
    is left as written: a single mark can be a quotation mark, and marks that do not match the row above word
    for word need a person."""
    def stretches(toks):
        out, cur = [], []
        for i, t in enumerate(toks + ["¤"]):
            if "¤" in t:
                out.append(cur); cur = []
            else:
                cur.append(i)
        return out                                   # one (possibly empty) list of positions per gap between formulas
    done, res = dict(texts), {}
    for row in sorted(texts):
        toks = (texts[row] or "").split()
        above = (done.get(row - 1) or "").split()
        if DITTO not in toks or not above:
            continue
        src = stretches(above)
        new, copied, changed = list(toks), [], False
        for n_gap, gap in enumerate(stretches(toks)):
            if len(gap) < 2 or any(toks[i] != DITTO for i in gap):
                continue
            cand = [src[n_gap]] if n_gap < len(src) and len(src[n_gap]) == len(gap) else []
            if not cand:
                filled = [g for g in src if g]
                cand = filled if len(filled) == 1 and len(filled[0]) == len(gap) else []
            if not cand or any(above[i] == DITTO for i in cand[0]):
                continue
            for i, k in zip(gap, cand[0]):
                new[i] = above[k]; copied.append((i, above[k]))
            changed = True
        if changed:
            done[row] = " ".join(new)
            res[row] = (done[row], row - 1, copied)
    return res


def first_readings(spec):
    """{(page, row): first reading}: `ARM:FOLD` (blind fold readings) or a readings folder under data/."""
    out = {}
    if re.fullmatch(r"[^:/]+:\d", spec):
        import cv
        arm, k = spec.split(":")
        for (page, line), l in cv.arm_lines(arm)[int(k)][1].items():
            out[int(page), int(line)] = l.get("lm_text") or ""
    else:
        for f in sorted(glob.glob(f"{spec}/p*.json")):
            d = json.load(open(f, encoding="utf-8"))
            for l in d["lines"]:
                out[int(d["page"]), int(l["line"])] = l.get("lm_text") or ""
    return out


def merge(a):
    a1, _ = load_answers(a.stage1)
    os.makedirs(a.out, exist_ok=True)
    first = first_readings(a.dittos) if a.dittos else None
    n = ch = nd = 0
    for f in sorted(glob.glob(f"{a.stage2}/p*.json")):
        p = int(re.search(r"p(\d+)\.json", f).group(1))
        j = json.load(open(f, encoding="utf-8"))
        s1 = {f"{k[1]:02d}": v for k, v in a1.items() if k[0] == p}
        rows = merged(s1, j.get("rows"))
        for key, v in rows.items():
            if "checks" in v:
                n += 1; ch += v["strict"] != ((s1.get(key) or {}).get("strict") or "")
        if first is not None:                       # spell out ditto marks; the text as written is kept
            texts = {r: t for (pg, r), t in first.items() if pg == p}
            texts.update({int(k): v["strict"] for k, v in rows.items() if v.get("strict")})
            for row, (text, src, _) in expand_dittos(texts).items():
                key = f"{row:02d}"
                rows[key] = dict(rows.get(key) or {"changes": []}, as_written=texts[row], strict=text, best=text, repeats=src)
                nd += 1
        json.dump({"page": p, "rows": rows}, open(f"{a.out}/p{p:03d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{n} rows examined in the second pass, {ch} of them differ from the first pass (or had no first-pass change)"
          + (f"; ditto marks spelled out in {nd} rows" if first is not None else ""))


def _sure(c):
    try:
        return float(c.get("sure"))
    except (TypeError, ValueError):
        return None


def marks2(first, conf, now, declared, final, checks):
    """Every token of the row after the image pass with where it comes from: [(token, category)].
    A token the image reader left as the text pass had it: '<origin> | <look>' with origin K+ (the recogniser's
    word, posterior 95+), K- (the recogniser's word, lower posterior) or C (changed by the text pass) and look
    'unlisted' (row not in the reader's answer), 'unchecked' (row listed, word not), 'confirmed 85+',
    'confirmed <85' or 'unsure'.  A token the image reader changed: 'image 85+', 'image 70-84', 'image <70'
    by its stated certainty, or 'image ?' without a check.
    first, now, final: token lists (recogniser, text pass, image pass; final None = row not listed);
    conf: posteriors of first; declared: as in correct.word_marks; checks: the reader's list for the row."""
    from correct import pairs, word_marks
    strip = lambda t: t.strip(".,:;!?()„“\"'")
    origin = []
    for tok, cat, _ in word_marks(first, conf, now, declared):
        origin.append("K+" if cat == "kept p95+" else "K-" if cat.startswith("kept") else "C")
    if final is None:
        return [(t, f"{o} | unlisted") for t, o in zip(now, origin)]
    seen = []                                      # (set of bare tokens, verdict, certainty)
    for c in checks or []:
        v = c.get("verdict") or "?"
        words = (c.get("to") if v in ("corrected", "reverted") and c.get("to") else c.get("word")) or ""
        seen.append(({strip(t) for t in str(words).lower().split()} - {""}, v, _sure(c)))
    out = []
    for i, j in pairs(now, final):
        if j is None:
            continue
        tok = final[j]
        hit = next(((v, sv) for ws, v, sv in seen if strip(tok) in ws), None)
        if i is not None and now[i] == tok:
            if hit is None or hit[0] in ("corrected", "reverted"):
                look = "unchecked"
            elif hit[0] == "unsure":
                look = "unsure"
            else:
                look = "confirmed 85+" if (hit[1] or 0) >= 85 else "confirmed <85"
            out.append((tok, f"{origin[i]} | {look}"))
        else:
            sv = hit[1] if hit else None
            out.append((tok, "image ?" if sv is None else "image 85+" if sv >= 85 else "image 70-84" if sv >= 70 else "image <70"))
    return out


def corrected_line2(l, v1, v2, cal):
    """The `corrected` entry of a reading line after both passes (compare correct.corrected_line): the image
    reader's text where it listed the row, else the text pass's, each token with its category (marks2) and the
    calibrated probability (config/look_again_calibration.json).  A changed word keeps the word it replaced
    (`first`); a word of the recogniser keeps the recogniser's alternatives.  None for a line without reading."""
    from correct import category_p, pairs, word_marks
    from htr.charset import normalize
    first = (l.get("lm_text") or "").split()
    v1 = v1 or {}
    fin_text = ((v2 or {}).get("final") or "").strip()
    if not first and not fin_text:
        return None
    clean = lambda t: " ".join(normalize(t).split())
    cf = l.get("confusion") or []
    aligned = len(cf) == len(first)
    conf = [c[1] for c in cf] if aligned else None
    now = clean(v1.get("strict") or " ".join(first)).split()
    if v2 is not None and "final" in v2 and not fin_text:
        # The image reader lists the row and finds no text of its own in it: struck out in the manuscript, or ink
        # that belongs to a neighbouring row.  The row then has no reading; what was read there before and what
        # the reader saw are kept, for the edition to show as a note.
        seen = "; ".join(str(c.get("seen")).strip() for c in v2.get("checks") or [] if c.get("seen"))
        return dict(text="", words=[], changed=bool(first), looked=True, emptied=dict(was=" ".join(now), seen=seen))
    decl = [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure")) for c in v1.get("changes") or []]
    fin = clean(fin_text).split() if fin_text else None
    out = fin if fin is not None else now
    was = [w for _, _, w in word_marks(first, conf, now, decl)]          # the recogniser's word under each token of now
    n2f = {j: i for i, j in pairs(first, now) if j is not None}
    o2n = {j: i for i, j in pairs(now, out) if j is not None} if fin is not None else {j: j for j in range(len(now))}
    words = []
    for j, (tok, cat) in enumerate(marks2(first, conf, now, decl, fin, (v2 or {}).get("checks"))):
        w = dict(tok=tok, cat=cat, p=round(category_p(cal, cat), 4))
        i = o2n.get(j)
        if cat.startswith("image"):
            if i is not None:
                w["first"] = now[i]
        elif cat.startswith("K") and i is not None and aligned and n2f.get(i) is not None:
            w["alts"] = [[x, round(float(q), 4)] for x, q in (cf[n2f[i]][2] or [])[:4]]
        elif cat.startswith("C") and i is not None and was[i] is not None:
            w["first"] = was[i]
        words.append(w)
    res = dict(text=" ".join(out), words=words, changed=out != first, looked=fin is not None)
    best = clean(v1.get("best") or "")
    if best and fin is None and best.split() != now:                    # a conjecture the image reader did not examine
        res["best"] = best
    return res


def spell_out_dittos(lines):
    """expand_dittos on the lines of a page that carry `corrected`; returns the number of lines changed.  A
    copied word gets the category `repeated` and the probability of the word it repeats times that of the mark
    it stands for; the row as the reader wrote it stays in `as_written`."""
    by = {int(l["line"]): l for l in lines}
    texts = {i: (l["corrected"]["text"] if l.get("corrected") else l.get("lm_text") or "") for i, l in by.items()}
    n = 0
    for row, (text, src, copied) in sorted(expand_dittos(texts).items()):
        c = by[row].get("corrected")
        if not c or len(c["words"]) != len(texts[row].split()):
            continue
        sw = {w["tok"]: w["p"] for w in reversed((by[src].get("corrected") or {}).get("words") or [])}
        for i, word in copied:
            mark = c["words"][i]
            c["words"][i] = dict(tok=word, cat="repeated", p=round(mark["p"] * sw.get(word, 0.8), 4), first=mark["tok"])
        c["as_written"], c["text"], c["repeats"] = texts[row], text, src
        n += 1
    return n


def apply(a):
    """Readings with the result of both passes: a copy of the readings folder in which every line of a page that
    has text-pass answers carries `corrected` (corrected_line2).  src/edition/machine.py reads it.
    A row that the image reader lists with an empty `final` gets an empty reading and `emptied`."""
    cal = json.load(open(a.cal))
    a1, b1 = load_answers(a.stage1)
    a2, b2 = load_answers(a.stage2)
    assert not b1 and not b2, "unreadable answer files"
    # Local Qwen often confirms the same word against a different strip (study 44).
    # Retain the original check in the answer file, but give no confirmation
    # credit when applying another reader's calibration. Preserve unsure and edits.
    local_look = getattr(a, "local_look", set())
    if local_look:
        for key, row in a2.items():
            if key[0] in local_look:
                a2[key] = dict(row, checks=[c for c in row.get("checks") or [] if c.get("verdict") != "confirmed"])
    seen = {int(re.search(r"p(\d+)\.json", f).group(1)) for d in a.stage1 for f in glob.glob(f"{d}/p*.json")}
    want = None if a.pages == "all" else {int(x) for x in a.pages.split(",")}
    os.makedirs(a.out, exist_ok=True)
    n_pages = n_lines = n_looked = n_ditto = n_empty = 0
    for f in sorted(glob.glob(f"{a.readings}/p*.json")):
        p = int(re.search(r"p(\d+)\.json", f).group(1))
        if want is not None and p not in want:
            continue
        d = json.load(open(f, encoding="utf-8"))
        if p in seen:
            for l in d["lines"]:
                c = corrected_line2(l, a1.get((p, int(l["line"]))), a2.get((p, int(l["line"]))), cal)
                if c is not None:
                    l["corrected"] = c
                    n_lines += 1; n_looked += c["looked"]; n_empty += "emptied" in c
            n_ditto += spell_out_dittos(d["lines"])
            d["corrector"] = dict(text_pass=a.stage1, image_pass=a.stage2, calibration=os.path.relpath(a.cal, ROOT) if a.cal.startswith(ROOT) else a.cal)
            n_pages += 1
        json.dump(d, open(f"{a.out}/p{p:03d}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{n_pages} pages with answers, {n_lines} lines carry a corrected reading, {n_looked} of them from the image pass;"
          f" {n_empty} left empty by the image reader (struck out or no ink of their own); ditto marks spelled out in {n_ditto} lines ->", a.out)


def fold_marks2(arm, k, stage1, stage2):
    """marks2 of every scored line of a fold with whether the token is right: [(category, right, page)]"""
    import cv
    from correct import pairs
    from htr.charset import normalize
    L = cv.arm_lines(arm)[k][1]
    a1, _ = load_answers(stage1)
    a2, _ = load_answers(stage2)
    clean = lambda t: " ".join(normalize(t).split())
    rows = []
    for key, r in sorted(L.items()):
        k2 = (key[0], int(key[1]))
        first = (r.get("lm_text") or "").split()
        cf = r.get("confusion") or []
        conf = [c[1] for c in cf] if len(cf) == len(first) else None
        v1, v2 = a1.get(k2) or {}, a2.get(k2)
        now = clean(v1.get("strict") or " ".join(first)).split()
        decl = [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure")) for c in v1.get("changes") or []]
        fin = clean(v2["final"]).split() if v2 and (v2.get("final") or "").strip() else None
        ref = r["text"].split()
        out = fin if fin is not None else now
        o2r = {j: i for i, j in pairs(ref, out) if j is not None}
        for j, (tok, cat) in enumerate(marks2(first, conf, now, decl, fin, (v2 or {}).get("checks"))):
            i = o2r.get(j)
            rows.append((cat, i is not None and ref[i] == tok, key[0]))
    return rows


def calibrate(a):
    """Probability that a word is right after the image pass, by where it comes from; table of all folds and a
    leave-one-fold-out check by confidence class."""
    folds = [int(x) for x in a.folds.split(",")]
    data = {k: fold_marks2(a.arm, k, [a.stage1.replace("{fold}", str(k))], [a.stage2.replace("{fold}", str(k))]) for k in folds}

    def table(ks):
        t = collections.defaultdict(lambda: [0, 0])
        for k in ks:
            for cat, ok, _ in data[k]:
                t[cat][0] += 1; t[cat][1] += ok
        g = collections.defaultdict(lambda: [0, 0])          # pooled by first word of the category, as prior
        for cat, (n, r) in t.items():
            g[cat.split()[0]][0] += n; g[cat.split()[0]][1] += r
        allp = sum(v[1] for v in t.values()) / max(sum(v[0] for v in t.values()), 1)
        G = {c: (gr + 4 * allp) / (gn + 4) for c, (gn, gr) in g.items()}
        return t, {cat: (r + 8 * G[cat.split()[0]]) / (n + 8) for cat, (n, r) in t.items()}, G, allp

    t, P, G, allp = table(folds)
    print(f"{'category':22s} {'tokens':>7s} {'right':>7s} {'smoothed':>9s}")
    for cat in sorted(t):
        n, r = t[cat]
        print(f"{cat:22s} {n:7d} {100 * r / n:6.1f}% {100 * P[cat]:8.1f}%")
    cls = lambda p: "H" if p >= 0.90 else "M" if p >= 0.60 else "L" if p >= 0.30 else "U"
    acc = collections.defaultdict(lambda: [0, 0, 0.0])
    for k in folds if len(folds) > 1 else []:
        _, Pk, Gk, ak = table([x for x in folds if x != k])
        for cat, ok, _ in data[k]:
            p = Pk.get(cat, Gk.get(cat.split()[0], ak))
            c = acc[cls(p)]; c[0] += 1; c[1] += ok; c[2] += p
    if acc:
        print("leave one fold out, by confidence class (H >= 0.90, M >= 0.60, L >= 0.30, U below):")
    for c in "HMLU":
        n, r, sp = acc[c]
        if n:
            print(f"   {c}: {n:5d} tokens, predicted {100 * sp / n:5.1f} %, right {100 * r / n:5.1f} %")
    if a.out:
        json.dump(dict(arm=a.arm, folds=folds, tokens=sum(v[0] for v in t.values()), overall=allp,
                       categories={c: dict(n=t[c][0], right=t[c][1], p=round(P[c], 4)) for c in sorted(t)},
                       kinds={c: round(v, 4) for c, v in sorted(G.items())}), open(a.out, "w"), indent=1)
        print("written", a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("gallery"); s.add_argument("fold", type=int, help="fold whose pages are left out; -1: none"); s.add_argument("out")
    s.add_argument("--ban", help="further pages to leave out (the test pages always are)")
    s = sub.add_parser("make-pages"); s.add_argument("readings"); s.add_argument("out"); s.add_argument("stage1", nargs="+")
    s.add_argument("--pages", required=True); s.add_argument("--gallery"); s.add_argument("--per-sheet", type=int, default=5); s.add_argument("--known", action="store_true")
    s.add_argument("--crops", help="folder with the row crops pNNN/lLL.jpg (default: data/linecrops)")
    s.add_argument("--eye", nargs="+", help="answer folders of the independent reader (scripts/eye.py): its row is shown as the line `eye`")
    s = sub.add_parser("make"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("out"); s.add_argument("stage1", nargs="+")
    s.add_argument("--pages", required=True); s.add_argument("--gallery"); s.add_argument("--per-sheet", type=int, default=5)
    s.add_argument("--eye", nargs="+", help="answer folders of the independent reader (scripts/eye.py)")
    s = sub.add_parser("merge"); s.add_argument("stage2"); s.add_argument("out"); s.add_argument("stage1", nargs="+")
    s.add_argument("--dittos", help="spell out ditto marks from the row above; needs the first readings: ARM:FOLD or a readings folder")
    s = sub.add_parser("calibrate"); s.add_argument("arm"); s.add_argument("stage1", help="text-pass answers; {fold} is replaced"); s.add_argument("stage2", help="image-pass answers; {fold} is replaced")
    s.add_argument("--folds", default="0,1,2"); s.add_argument("--out")
    s = sub.add_parser("apply"); s.add_argument("readings"); s.add_argument("out"); s.add_argument("--stage1", nargs="+", required=True); s.add_argument("--stage2", nargs="+", required=True)
    s.add_argument("--pages", default="all"); s.add_argument("--cal", default=f"{ROOT}/config/look_again_calibration.json")
    a = ap.parse_args()
    {"gallery": gallery, "make": make, "make-pages": make_pages, "merge": merge, "calibrate": calibrate, "apply": apply}[a.cmd](a)
