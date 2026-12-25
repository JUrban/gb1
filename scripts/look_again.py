"""Second pass of the corrector: a reader that sees the row images checks the text corrector's reading.
The reader gets, per page, the recogniser's readings, the reading after the text pass (`now`), row images
(sheets of five labelled rows and the single rows) and a gallery of labelled outlines of the same hand from pages
the fold model has not seen.  Instructions: config/look_again.md.  Results: reports/corrector.md.

    look_again.py gallery FOLD OUT_DIR
    look_again.py make ARM FOLD OUT_DIR STAGE1_ANSWERS... --pages 3,4,5 [--gallery DIR]
    look_again.py merge STAGE2_ANSWERS OUT_DIR STAGE1_ANSWERS...
`merge` writes answer files in the layout `correct.py score` reads: `final` replaces strict and best."""
import argparse, collections, glob, json, os, re, shutil, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from correct import load_answers

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BANK = f"{ROOT}/data/wordbank_b4a"
core = lambda t: re.sub(r"[^a-zäöü]", "", t.lower())
squeeze = lambda t: re.sub(r"\s+([.,;:!?)])", r"\1", t).strip()


def gallery_choice(records, banned_pages, per_word=4):
    """{spelling: [record, ...]} of the word-bank crops that may be shown: none from a banned page, no crop with an
    approximate or automatic label, the best-aligned first."""
    by = collections.defaultdict(list)
    for r in records:
        if r["page"] in banned_pages or r.get("approx") or r.get("auto") or not core(r["tok"]):
            continue
        by[core(r["tok"])].append(r)
    return {w: sorted(rs, key=lambda r: -r["logp_char"])[:per_word] for w, rs in sorted(by.items())}


def gallery(a):
    import cv
    from htr.data import TEST_PAGES
    ban = set(cv.fold(a.fold)) | set(TEST_PAGES)
    recs = [json.loads(ln) for ln in open(f"{BANK}/index.jsonl", encoding="utf-8")]
    os.makedirs(a.out, exist_ok=True)
    ix = {}
    for w, rs in gallery_choice(recs, ban).items():
        ix[w] = [r["id"] + ".png" for r in rs]
        for f in ix[w]:
            assert int(re.search(r"_p(\d+)_", f).group(1)) not in ban
            shutil.copyfile(f"{BANK}/img/{f}", f"{a.out}/{f}")
    json.dump(ix, open(f"{a.out}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"fold {a.fold}: {len(ix)} spellings, {sum(map(len, ix.values()))} crops ->", a.out)


def page_text(page, lines, ans, has_image):
    """Text file of a page for the image reader: raw, first, alternatives 2-5, the text pass's reading and guess."""
    out, n = [f"PAGE {page:03d}", ""], 0
    for l in lines:
        li = int(l["line"])
        first = l.get("lm_text")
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
    from PIL import Image, ImageDraw, ImageFont
    import cv
    pages = [int(x) for x in a.pages.split(",")]
    assert all(p in cv.fold(a.fold) for p in pages), "pages must belong to the fold (its model has not seen them)"
    ans, _ = load_answers(a.stage1)
    for d in ("pages", "sheets", "rows", "answers"):
        os.makedirs(f"{a.out}/{d}", exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except Exception:
        font = ImageFont.load_default()
    W, n_rows, n_sheets = 1560, 0, 0
    for p in pages:
        d = json.load(open(f"{ROOT}/data/cv/{a.arm}/p{p:03d}.json"))
        assert d["blind"], f"page {p} was not read blind"
        src = lambda li: f"{ROOT}/data/linecrops/p{p:03d}/l{li:02d}.jpg"
        crops = [int(l["line"]) for l in d["lines"] if os.path.exists(src(int(l["line"])))]
        os.makedirs(f"{a.out}/rows/p{p:03d}", exist_ok=True)
        for li in crops:
            shutil.copyfile(src(li), f"{a.out}/rows/p{p:03d}/r{li:02d}.jpg")
        text, n = page_text(p, d["lines"], ans, lambda li: li in crops)
        open(f"{a.out}/pages/p{p:03d}.txt", "w", encoding="utf-8").write(text)
        n_rows += n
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
    text = open(f"{ROOT}/config/look_again.md", encoding="utf-8").read()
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


def merge(a):
    a1, _ = load_answers(a.stage1)
    os.makedirs(a.out, exist_ok=True)
    n = ch = 0
    for f in sorted(glob.glob(f"{a.stage2}/p*.json")):
        p = int(re.search(r"p(\d+)\.json", f).group(1))
        j = json.load(open(f, encoding="utf-8"))
        s1 = {f"{k[1]:02d}": v for k, v in a1.items() if k[0] == p}
        rows = merged(s1, j.get("rows"))
        for key, v in rows.items():
            if "checks" in v:
                n += 1; ch += v["strict"] != ((s1.get(key) or {}).get("strict") or "")
        json.dump({"page": p, "rows": rows}, open(f"{a.out}/p{p:03d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{n} rows examined in the second pass, {ch} of them differ from the first pass (or had no first-pass change)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("gallery"); s.add_argument("fold", type=int); s.add_argument("out")
    s = sub.add_parser("make"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("out"); s.add_argument("stage1", nargs="+")
    s.add_argument("--pages", required=True); s.add_argument("--gallery"); s.add_argument("--per-sheet", type=int, default=5)
    s = sub.add_parser("merge"); s.add_argument("stage2"); s.add_argument("out"); s.add_argument("stage1", nargs="+")
    a = ap.parse_args()
    {"gallery": gallery, "make": make, "merge": merge}[a.cmd](a)
