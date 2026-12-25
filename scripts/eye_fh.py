"""The reader without training (scripts/eye.py, config/eye.md) on another hand: Faulhaber's diaries.

Is the result on Bernays's manuscript a property of that manuscript, or does a reader that brings the script,
the language and a small gallery of the hand's labelled outlines read another hand as well?  The check scans
of the diaries (scan number divisible by 8; no model was trained on them) have a line-level transcription.

    eye_fh.py bank  --model M --lines data/fh/train_r6z.jsonl --scans 10003/00029,10003/00030 --out BANK
        word crops of transcribed lines of some other scans (forced alignment with a recogniser of this hand;
        for a hand without a recogniser a person would have to mark the words)
    eye_fh.py make  --check data/fh/check_v1z.jsonl --scans 10003/00032,10003/00040 --bank BANK --out DIR
        folder for the reader: sheets, single rows, gallery, instructions.  A diary line is about twice as
        long as a manuscript row, so every line is shown as two half rows, cut at the widest gap near the
        middle.  The key (which rows make which line, and the transcription) goes to DIR_key.json, outside
        the folder.  With --spread MODEL every row is shown a second time with its words cut apart and spread
        (cuts where the recogniser MODEL puts the spaces of its own reading; the transcription is not used).
    eye_fh.py score DIR_key.json ANSWERS [--baseline HYP.json]
        word errors per line (the two halves joined), as written and with punctuation and case ignored
    eye_fh.py baseline --model M --lm LM --key DIR_key.json --out HYP.json
        the trained recogniser's reading of the same lines (greedy and with lexicon + language model)

The diary scans and their transcriptions are CC BY-SA 4.0 (Kritische Online-Edition der Tagebücher Michael
Kardinal von Faulhabers, https://www.faulhaber-edition.de); nothing derived from them goes into the repository.
"""
import argparse, collections, glob, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "scripts")]

SCAN = re.compile(r"/(\d+)/(\d+)/l(\d+)\.png$")
core = lambda w: re.sub(r"[^a-zäöü0-9]", "", w.lower())
words = lambda t: [c for c in map(core, t.split()) if c]


def scan_lines(jsonl, scans):
    """{scan: [(line number, image, text)]} of the wanted scans (`volume/scan`), in line order"""
    out = collections.defaultdict(list)
    for ln in open(jsonl, encoding="utf-8"):
        r = json.loads(ln)
        m = SCAN.search(r["img"])
        if m and f"{m.group(1)}/{m.group(2)}" in scans:
            out[f"{m.group(1)}/{m.group(2)}"].append((int(m.group(3)), r["img"], r["text"]))
    return {k: sorted(v) for k, v in out.items()}


def bank(a):
    import cv2, numpy as np
    from autoalign import line_logprobs, load_model
    from htr.forced import word_spans
    from htr.wordbank import cut_columns
    scans = a.scans.split(",")
    got = scan_lines(a.lines, set(scans))
    items = [(s, n, img, text) for s in scans for n, img, text in got.get(s, [])]
    model = load_model(a.model)
    lps = line_logprobs(model, [it[2] for it in items])
    os.makedirs(f"{a.out}/img", exist_ok=True)
    recs = []
    for (s, n, path, text), lp in zip(items, lps):
        spans, _ = word_spans(lp.cpu().numpy(), text)
        if spans is None:
            continue
        img = cv2.imread(path, 0)
        cuts = cut_columns(img, spans)
        for k, sp in enumerate(spans):
            crop = img[:, cuts[k]:cuts[k + 1]]
            cols = np.nonzero(crop.max(0) > 40)[0]
            if len(cols) == 0:
                continue
            x0, x1 = cuts[k] + max(0, cols[0] - 3), cuts[k] + min(crop.shape[1], cols[-1] + 4)
            wid = f"fh_p{int(s.split('/')[1]):03d}_l{n:02d}_w{k:02d}"
            cv2.imwrite(f"{a.out}/img/{wid}.png", img[:, x0:x1])
            recs.append(dict(id=wid, tok=sp["tok"], page=int(s.split("/")[1]), line=n, k=k,
                             logp_char=round(sp["logp"] / max(1, len(sp["tok"])), 3)))
    with open(f"{a.out}/index.jsonl", "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(recs)} word crops from {len(items)} lines of {len(scans)} scans ({sum(len(t.split()) for *_, t in items)} words) ->", a.out)


def halves(img):
    """the line image cut in two at the column of least ink within the middle fifth"""
    import cv2, numpy as np
    W = img.shape[1]
    prof = cv2.GaussianBlur((img.astype(np.float32) / 255.0).sum(0).reshape(1, -1), (0, 0), 3.0).ravel()
    lo, hi = int(W * 0.4), int(W * 0.6)
    cut = lo + int(np.argmin(prof[lo:hi]))
    return img[:, :cut], img[:, cut:]


def word_cuts(model, paths):
    """{path: [(x0, x1)]}: the columns of the words of each line image, from the recogniser's own reading (its raw
    letters aligned to the image).  No transcription is used.  A line whose alignment fails gets None."""
    import cv2, numpy as np
    from htr import evaluate as E
    from htr.forced import word_spans
    from htr.wordbank import cut_columns
    out = {}
    for path, lp in zip(paths, E.line_logprobs(model, paths)):
        lp = lp.cpu().numpy(); hyp = E.greedy_text(lp)
        spans = word_spans(lp, hyp)[0] if hyp.strip() else None
        if not spans:
            out[path] = None; continue
        img = cv2.imread(path, 0); cuts = cut_columns(img, spans); boxes = []
        for k in range(len(spans)):
            cols = np.nonzero(img[:, cuts[k]:cuts[k + 1]].max(0) > 40)[0]
            if len(cols):
                boxes.append((cuts[k] + max(0, cols[0] - 3), cuts[k] + min(cuts[k + 1] - cuts[k], cols[-1] + 4)))
        out[path] = boxes
    return out


def spread(img, boxes, gutter=40, max_w=None):
    """The words of a (white on black) line image side by side, with empty gutters and a thin grey bar between them.
    With max_w the words are wrapped into several strips no wider than that; returns the list of strips."""
    import numpy as np
    bar = np.zeros((img.shape[0], gutter), img.dtype); bar[:, gutter // 2] = 70
    rows, cur, w = [], [], 0
    for x0, x1 in boxes:
        if cur and max_w and w + (x1 - x0) + gutter > max_w:
            rows.append(cur[:-1]); cur, w = [], 0
        cur += [img[:, x0:x1], bar]; w += (x1 - x0) + gutter
    if cur:
        rows.append(cur[:-1])
    return [np.concatenate(r, axis=1) for r in rows]


def instructions(n_spell, n_gal_words, spread_note=False):
    """config/eye.md with what is specific to the logic manuscript replaced; everything else word for word"""
    t = open(f"{ROOT}/config/eye.md", encoding="utf-8").read()
    def rep(a, b):
        nonlocal t
        assert t.count(a) == 1, a[:70]
        t = t.replace(a, b)
    rep("Lecture notes on mathematical logic (Göttingen, about 1930), German, written in Gabelsberger shorthand by one\nwriter.",
        "Diary entries of a Catholic archbishop (Munich, first half of the twentieth century), German, written in\nGabelsberger shorthand by one writer.")
    rep("Your own knowledge of German, of mathematical\nlogic and of the shorthand system is allowed.",
        "Your own knowledge of German, of the period\nand of the shorthand system is allowed.")
    rep("  continue one another; some rows are headings, marginal notes, page numbers or formulas only.",
        "  continue one another.  **A written line is shown as two rows**: an even row and the odd row after it are the left\n"
        "  and the right half of one line, cut at a gap; now and then the cut touches a word.")
    t = re.sub(r"\d+ spellings", f"{n_spell} spellings", t)
    rep("**other** pages of the same notes.", f"**other** pages of the same diary ({n_gal_words} words of transcribed text).")
    i = t.index("* **This writer hardly shades.**"); j = t.index("\n**Endings, prefixes, compounds**")
    t = t[:i] + "* Whether and how this writer shades is something the gallery shows.\n" + t[j:]
    rep("visible.  A formula or a run of symbols is written as one `¤` (do not transcribe formulas).  Ditto marks as `„`,\n"
        "one per mark.  Struck-out ink is left out.  A row that is only a formula is `¤`; a row with no ink is `\"\"`.",
        "visible.  This writer abbreviates many words; write an abbreviated word as it is abbreviated, with a full stop\n"
        "(the labels of the gallery show how: `kath.`, `kard.`, `v.`), and do not expand it.  Struck-out ink is left\n"
        "out.  A row with no ink is `\"\"`.")
    rep('"01": {"reading": "¤", "sure": 90}', '"01": {"reading": "...", "sure": 90}')
    if spread_note:
        rep("  and the right half of one line, cut at a gap; now and then the cut touches a word.",
            "  and the right half of one line, cut at a gap; now and then the cut touches a word.\n"
            "  **Under every row the same ink is shown a second time, cut between the words and pulled apart** (on the sheets\n"
            "  directly below the row, marked `w`; as single images `rows/pNNN/rNN_words.jpg`).  The cuts were made by a\n"
            "  program from the image alone.  It can be wrong: it sometimes cuts a word in two or leaves two words together.\n"
            "  Use the second strip to see where a word begins and ends and to compare a single word with the gallery; the\n"
            "  uncut row above it is what is on the paper.")
    assert "logic" not in t and "¤" not in t
    return t


def make(a):
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    import look_again
    scans = a.scans.split(",")
    got = scan_lines(a.check, set(scans))
    for d in ("sheets", "rows", "answers", "gallery"):
        os.makedirs(f"{a.out}/{d}", exist_ok=True)
    recs = [json.loads(ln) for ln in open(f"{a.bank}/index.jsonl", encoding="utf-8")]
    test_pages = {int(s.split("/")[1]) for s in scans}
    assert not test_pages & {r["page"] for r in recs}, "the gallery must not come from the pages to be read"
    ix = {}
    for w, rs in look_again.gallery_choice(recs, set()).items():
        ix[w] = [r["id"] + ".png" for r in rs]
        for f in ix[w]:
            shutil.copyfile(f"{a.bank}/img/{f}", f"{a.out}/gallery/{f}")
    json.dump(ix, open(f"{a.out}/gallery/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    n_gal_words = len(recs)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    W, key, n_rows, n_sheets = 1560, {}, 0, 0
    cuts = {}
    if a.spread:
        from htr import evaluate as E
        cuts = word_cuts(E.load_model(a.spread), [path for s in scans for _, path, _ in got[s]])
        print(f"word cuts for {sum(v is not None for v in cuts.values())} of {len(cuts)} lines; {sum(len(v or []) for v in cuts.values())} pieces")
    for s in scans:
        page = int(s.split("/")[1])
        os.makedirs(f"{a.out}/rows/p{page:03d}", exist_ok=True)
        strips = []
        for n, path, text in got[s]:
            img = cv2.imread(path, 0)
            left, right = halves(img); cut = left.shape[1]
            for h, part in enumerate((left, right)):
                row = len(strips)
                key[f"{page}:{row}"] = dict(scan=s, line=n, half=h, text=text if h == 0 else None)
                big = cv2.resize(255 - part, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)     # line images are white on black
                cv2.imwrite(f"{a.out}/rows/p{page:03d}/r{row:02d}.jpg", big, [cv2.IMWRITE_JPEG_QUALITY, 92])
                sp = None
                if cuts.get(path):                                    # a word belongs to the half its middle lies in
                    mine = [(x0, x1) for x0, x1 in cuts[path] if ((x0 + x1) / 2 < cut) == (h == 0)]
                    if mine:
                        sp = [255 - x for x in spread(img, mine, max_w=(W - 90) // 2)]     # on the sheet: the row's own scale, wrapped
                        one = 255 - spread(img, mine)[0]
                        cv2.imwrite(f"{a.out}/rows/p{page:03d}/r{row:02d}_words.jpg", cv2.resize(one, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 92])
                strips.append((row, 255 - part, sp))
        for i in range(0, len(strips), a.per_sheet):
            grp = strips[i:i + a.per_sheet]
            ims = []
            for row, im, sp in grp:
                for lab, x in [(f"{row:02d}", im)] + [("w", x) for x in (sp or [])]:
                    sc = min((W - 90) / x.shape[1], 2.0)
                    ims.append((lab, Image.fromarray(cv2.resize(x, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC))))
            H = sum(p.size[1] + 14 for lab, p in ims) + 14
            sheet = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(sheet); y = 14
            for k, (lab, pil) in enumerate(ims):
                dr.text((10 if lab != "w" else 30, y + pil.size[1] // 2 - 14), lab, fill=(200, 0, 0) if lab != "w" else (0, 90, 200), font=font)
                sheet.paste(pil, (80, y)); y += pil.size[1] + (6 if k + 1 < len(ims) and ims[k + 1][0] == "w" else 14)
            sheet.save(f"{a.out}/sheets/p{page:03d}_rows{grp[0][0]:02d}-{grp[-1][0]:02d}.jpg", quality=90)
            n_sheets += 1
        n_rows += len(strips)
    open(f"{a.out}/INSTRUCTIONS.md", "w", encoding="utf-8").write(instructions(len(ix), n_gal_words, bool(a.spread)))
    json.dump(key, open(a.out.rstrip("/") + "_key.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_words = sum(len(words(v["text"])) for v in key.values() if v["text"])
    print(f"{len(scans)} pages, {n_rows} rows (halves of {n_rows // 2} lines, {n_words} words), {n_sheets} sheets; gallery {len(ix)} spellings,"
          f" {sum(map(len, ix.values()))} crops from {n_gal_words} transcribed words ->", a.out)


def line_texts(key, answers):
    """{(page, line): (reference, the reader's two halves joined)}"""
    ans = {}
    for f in sorted(glob.glob(f"{answers}/p*.json")):
        j = json.load(open(f, encoding="utf-8"))
        for r, v in (j.get("rows") or {}).items():
            t = v.get("reading") if isinstance(v, dict) else v
            ans[f"{int(j['page'])}:{int(r)}"] = (t or "").strip() if isinstance(t, str) else ""
    by = collections.defaultdict(lambda: [None, {}])
    for k, v in key.items():
        page = int(k.split(":")[0])
        e = by[(page, v["line"])]
        if v["text"] is not None:
            e[0] = v["text"]
        e[1][v["half"]] = ans.get(k)
    return {k: (ref, " ".join(h.get(i) or "" for i in (0, 1)).strip(), [h.get(0), h.get(1)]) for k, (ref, h) in sorted(by.items())}


def score(a):
    import editdistance
    key = json.load(open(a.key, encoding="utf-8"))
    base = json.load(open(a.baseline, encoding="utf-8")) if a.baseline else None
    tot = collections.Counter(); per = collections.defaultdict(collections.Counter)
    for (page, line), (ref, hyp, hs) in line_texts(key, a.answers).items():
        clean = re.sub(r"⟨[^⟩]*⟩", "⟨?⟩", hyp)
        v = dict(lines=1, N=len(ref.split()), NL=len(words(ref)), e=editdistance.eval(clean.split(), ref.split()),
                 el=editdistance.eval(words(clean), words(ref)), gaps=clean.count("⟨?⟩"), unanswered=sum(h is None for h in hs))
        if base:
            for name in ("greedy", "lm"):
                v[name] = editdistance.eval(words(base[f"{page}:{line}"][name]), words(ref))
        tot.update(v); per[page].update(v)
    for page, c in list(sorted(per.items())) + [("all", tot)]:
        s = (f"{str(page):>4}: {c['lines']:2d} lines, {c['NL']:3d} words: reader {c['el']:3d} = {100 * c['el'] / c['NL']:5.1f} % (punctuation and case ignored);"
             f" as written {c['e']:3d} of {c['N']} = {100 * c['e'] / c['N']:5.1f} %; outlines left open {c['gaps']}; rows unanswered {c['unanswered']}")
        if base:
            s += f" | recogniser greedy {100 * c['greedy'] / c['NL']:.1f} %, with language model {100 * c['lm'] / c['NL']:.1f} %"
        print(s)


def baseline(a):
    from htr import evaluate as E
    key = json.load(open(a.key, encoding="utf-8"))
    lines = sorted({(int(k.split(":")[0]), v["scan"], v["line"]) for k, v in key.items()})
    imgs = [f"{ROOT}/data/fh/{a.sub}/{scan}/l{n:02d}.png" for _, scan, n in lines]
    model = E.load_model(a.model)
    lps = [x.cpu().numpy() for x in E.line_logprobs(model, imgs)]
    E._init(a.lm, {})
    nb = E._decode_page((lps, 1))
    out = {f"{p}:{n}": dict(greedy=E.greedy_text(lp), lm=(b[0]["text"] if b else "")) for (p, _, n), lp, b in zip(lines, lps, nb)}
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "lines read ->", a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("bank"); s.add_argument("--model", required=True); s.add_argument("--lines", required=True); s.add_argument("--scans", required=True); s.add_argument("--out", required=True)
    s = sub.add_parser("make"); s.add_argument("--check", required=True); s.add_argument("--scans", required=True); s.add_argument("--bank", required=True)
    s.add_argument("--out", required=True); s.add_argument("--per-sheet", type=int, default=5)
    s.add_argument("--spread", metavar="MODEL", help="show every row a second time with its words cut apart (cuts from this recogniser's own reading)")
    s = sub.add_parser("score"); s.add_argument("key"); s.add_argument("answers"); s.add_argument("--baseline")
    s = sub.add_parser("baseline"); s.add_argument("--model", required=True); s.add_argument("--lm", required=True); s.add_argument("--key", required=True)
    s.add_argument("--out", required=True); s.add_argument("--sub", default="lines_z")
    a = ap.parse_args()
    {"bank": bank, "make": make, "score": score, "baseline": baseline}[a.cmd](a)
