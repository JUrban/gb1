#!/usr/bin/env python
"""Gabelsberger manuscript pipeline: photographs -> lines -> readings with alternatives -> translation.

Works on any folder of photographs; nothing in here is specific to the Bernays pages.

    python pipeline.py read   --photos DIR --out OUT [--single] [--rotate180] [--translate]
    python pipeline.py readers --out OUT      (trace local pass answers and corrected page origins offline)
    python pipeline.py local layout|text|look --out OUT [--jobs N]     (answer a prepared pass with local Qwen)
    python pipeline.py passes layout|text|look|apply --out OUT [--gallery DIR]     (the two reading passes; reports/pipeline.md)

Recogniser, language model and calibration come from config/pipeline.json unless given.

Stages (each one writes its result below OUT and is skipped when the result exists):

  1 pages     OUT/pages/<stem>_{L,R,S}.png     sheet found, perspective removed, spread split at the gutter
  2 lines     OUT/lines/<page>/lNN.png + .json  ink extraction, line segmentation, normalised line images
  3 readings  OUT/readings/<page>.json          recogniser: raw reading, lexicon+LM n-best, per-word alternatives
  4 report    OUT/<page>.md                     line-by-line reading with confidences, running German text,
                                                optional English translation (machine, flagged as such)

Confidence classes used in the report (probability that the word is right, calibrated on
held-out pages from the n-best posterior, the language-model-free optical support of the word,
and whether the recogniser has seen the word in training; src/htr/calibrate.py):

  H  >= 0.90   printed plainly
  M  >= 0.60   printed plainly, alternatives listed
  L  >= 0.30   printed as [Wort?], alternatives listed
  U  <  0.30   printed as ⟨Wort?⟩ and never translated

The original photographs are only read.
"""
from __future__ import annotations

import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))

IMG_EXT = (".jpg", ".jpeg", ".png", ".tif", ".tiff")


def defaults():
    """Recogniser, language model, calibration and whether to re-rank: config/pipeline.json; its `fallback`
    (the previous chain) is used when the configured recogniser is not on disk."""
    c = json.load(open(os.path.join(HERE, "config", "pipeline.json")))
    if not os.path.exists(os.path.join(HERE, c["model"])):
        c = dict(c, **c["fallback"])
    return {k: (os.path.join(HERE, v) if isinstance(v, str) else v) for k, v in c.items() if k in ("model", "lm", "calibration", "rescore")}


def conf_class(p: float) -> str:
    return "H" if p >= 0.90 else "M" if p >= 0.60 else "L" if p >= 0.30 else "U"


def stage_pages(photos, out, single=False, rotate180=False):
    from pages import extract
    os.makedirs(f"{out}/pages", exist_ok=True)
    man_path = f"{out}/pages.json"
    man = json.load(open(man_path)) if os.path.exists(man_path) else []
    done = {m["photo"] for m in man}
    for ph in photos:
        if os.path.basename(ph) in done:
            continue
        try:
            recs = extract(ph, f"{out}/pages", single=single, rotate180=rotate180)
        except Exception as e:                                   # no sheet found etc.
            print(f"  ! {os.path.basename(ph)}: {e}")
            continue
        for r in recs:
            man.append(dict(photo=r.photo, side=r.side, quad=r.quad, image=os.path.relpath(r.out, out),
                            name=os.path.splitext(os.path.basename(r.out))[0]))
        json.dump(man, open(man_path, "w"), indent=1)
    return man


def stage_lines(man, out):
    import numpy as np
    from PIL import Image
    from lines import line_image
    from segment import draw, segment_page
    for m in man:
        d = f"{out}/lines/{m['name']}"
        if os.path.exists(f"{d}.json"):
            continue
        rgb = np.asarray(Image.open(f"{out}/{m['image']}").convert("RGB"))
        seg = segment_page(rgb)
        os.makedirs(d, exist_ok=True)
        recs = []
        for k, L in enumerate(seg["lines"]):
            img, geom = line_image(seg, L)
            if img is None:
                continue
            Image.fromarray(img).save(f"{d}/l{k:02d}.png")
            recs.append(dict(line=k, bbox=[int(L.x0), int(L.y0), int(L.x1), int(L.y1)], w=int(img.shape[1])))
        v = draw(rgb, seg)
        Image.fromarray(v).resize((v.shape[1] // 2, v.shape[0] // 2)).save(f"{d}_lines.jpg", quality=80)
        json.dump(dict(page=m["name"], scale=float(seg["scale"]), lines=recs), open(f"{d}.json", "w"))


def stage_read(man, out, model_path, lm_dir, dec_kw, workers=6):
    """Raw reading, lexicon + language-model n-best, word positions and language-model-free optical
    support of every word (src/htr/read_pages.py)."""
    from htr.read_pages import read
    todo = [m for m in man if not os.path.exists(f"{out}/readings/{m['name']}.json") and os.path.exists(f"{out}/lines/{m['name']}.json")]
    if not todo:
        return

    def lines_of(name):
        L = json.load(open(f"{out}/lines/{name}.json"))["lines"]
        return [dict(line=l["line"], img=f"{out}/lines/{name}/l{l['line']:02d}.png", w=l["w"]) for l in L]
    read([m["name"] for m in todo], lambda p: model_path, lm_dir, dec_kw, f"{out}/readings", workers=workers,
         lines_of=lines_of, name_of=lambda p: p, blind=True)


def stage_rescore(man, out, model_path, gguf=None):
    """Re-rank the 20 readings of every line with the local large language model (src/htr/rescore.py,
    weights from config/rescore.json), then refresh word positions and optical support of the changed lines."""
    cfg = f"{HERE}/config/rescore.json"
    names = [m["name"] for m in man if os.path.exists(f"{out}/readings/{m['name']}.json")]
    todo, prior, realign_pages = [], [], []
    for name in names:
        with open(f"{out}/readings/{name}.json", encoding="utf-8") as file:
            item = json.load(file)
        if "rescored" in item:
            prior.append(item["rescored"])
            if any(row.get("stale_positions") for row in item["lines"]):
                realign_pages.append(name)
        else:
            todo.append(name)
    if not names or not os.path.exists(cfg) or (not gguf and not (todo or realign_pages)):
        return
    from htr import rescore
    from htr.read_pages import realign
    c = json.load(open(cfg))
    if gguf:
        from htr.gguf import Scorer
        if not all(x.get("backend") == "llama.cpp" for x in prior):
            raise ValueError("A different ranker has already been applied. Use a fresh output directory")
        with Scorer(cache=f"{out}/rank_gguf", **gguf) as reader:
            if not all(x.get("reader_sha256") == reader.reader_sha256 and x.get("gamma") == c["gamma"]
                       and x.get("delta") == c["delta"] for x in prior):
                raise ValueError("Stored readings have different GGUF provenance or weights")
            print("Experimental GGUF ranking uses transferred weights and unvalidated calibration.")
            rescore.add_llm_scores(f"{out}/readings", todo, reader, f"{out}/readings")
    elif todo:
        if any(x.get("backend") == "llama.cpp" for x in prior):
            raise ValueError("Use the original GGUF scorer or a fresh output directory")
        rescore.add_llm_scores(f"{out}/readings", todo, rescore.Scorer(), f"{out}/readings")
    if todo:
        print("re-ranked best readings changed:", rescore.apply(f"{out}/readings", todo, c["gamma"], c["delta"]))
    if realign_pages or todo:
        import gc, torch
        gc.collect()
        torch.cuda.empty_cache()
        realign(f"{out}/readings", realign_pages + todo, model_path,
                img_of=lambda name, line: f"{out}/lines/{name}/l{line:02d}.png")


def written_text(out, sub, name, cal, cache=None):
    """The running text of a page in the writer's order, or (None, why) when it cannot be given.

    Source: OUT/SUB_layout_survive/NAME.json (scripts/layout_pass.py): the layout record applied, insertions and
    pieces of lines at their place, text for another page on that page, struck-out text left out.  Every word is
    traced through `layout_sources` to the row and position it was read at in OUT/SUB and keeps the mark it has
    there (`[Wort?]`, or left out as unread).  A traced word that is not the word standing at that place means the
    record belongs to another reading of the rows: then nothing is returned, and the caller keeps the row order.
    Returns ([text of each row with text, in the writer's order], None)."""
    from edition import machine
    sys.path.insert(0, f"{HERE}/scripts")
    import layout_pass
    path = f"{out}/{sub}_layout_survive/{name}.json"
    if not os.path.exists(path):
        return None, "no layout record"
    L = json.load(open(path, encoding="utf-8"))
    if not (L.get("layout") or {}).get("answers"):
        return None, "no layout record"
    cache = {} if cache is None else cache

    def base(pg):
        if pg not in cache:
            rows, bp = {}, f"{out}/{sub}/{pg}.json"
            R = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {"lines": []}
            for l in R["lines"]:
                l["_heldout"] = R.get("heldout")
                toks, c = layout_pass.row_text(l).split(), l.get("corrected") or {}
                ws = machine.words_of(l, cal) if (c.get("words") or (not c and l.get("nbest"))) else None
                if ws is None or [w["tok"] for w in ws] != toks:           # a row without marks: its words are printed plain
                    ws = [dict(tok=t, cls="M") for t in toks]
                rows[l["line"]] = ws
            cache[pg] = rows
        return cache[pg]

    out_rows = []
    for l in L["lines"]:
        toks, src = layout_pass.row_text(l).split(), l.get("layout_sources") or []
        if len(src) != len(toks):
            return None, f"row {l['line']}: {len(toks)} words, {len(src)} sources"
        ws = []
        for tok, (pg, row, pos) in zip(toks, src):
            b = base(pg).get(row) or []
            if not 0 < pos <= len(b) or b[pos - 1]["tok"] != tok:
                return None, f"row {l['line']}: '{tok}' is not word {pos} of row {row} on {pg} in {sub}"
            ws.append(b[pos - 1])
        if ws:
            out_rows.append(machine.for_translation(ws))
    return out_rows, None


def stage_report(man, out, translate=False, cal_path=None, sub="readings"):
    from edition import machine
    cal = machine.calibration(cal_path)
    tr = None
    if translate:
        from mt import Translator
        tr = Translator()
    wcache = {}
    for m in man:
        p = f"{out}/{sub}/{m['name']}.json"
        if not os.path.exists(p):
            continue
        R = json.load(open(p))
        md = [f"# {m['name']}  (photograph `{m['photo']}`, side {m['side']})\n",
              f"![page]({m['image']})\n", f"Segmented lines: [overlay](lines/{m['name']}_lines.jpg)\n",
              "## Reading, line by line\n",
              "Plain words: class H or M (calibrated probability of being right ≥ 0.6); `[Wort?]` doubtful (0.3–0.6); "
              "`⟨Wort?⟩` unreliable (< 0.3); `¤` formula region (formulas are not read)."
              + (" **No calibration file was found: the probabilities are the recogniser's raw scores and are over-confident.**" if cal.get("missing") else "") + "\n"]
        text = []
        if R.get("rescored", {}).get("backend") == "llama.cpp":
            md.append("**Experimental GGUF ranking.** The scoring weights were fitted on a different model. "
                      "Treat these confidence marks as provisional.\n")
        if R.get("local_reader"):
            md.append("**Experimental local Qwen reading.** The marks use another reader's calibration. "
                      "Treat them as provisional. The historical table overestimated accuracy on some local edits. "
                      "Local image confirmations do not raise a word's mark.\n")
        elif R.get("corrector"):
            md.append("The readings below went through the reading passes (`pipeline.py passes`, `reports/corrector.md`): the recogniser's reading was "
                      "corrected by a reader of the text and, where the row was looked at, by a reader of the image.  The confidence of a word comes from "
                      "how such words fared on transcribed pages of the 1929/30 manuscript; on other material it is an estimate.\n")
        for l in R["lines"]:
            l["_heldout"] = R.get("heldout")
            em = (l.get("corrected") or {}).get("emptied")
            if em is not None:                       # the image reader found no text of its own in this row
                text.append("")
                md.append(f"- **l{l['line']:02d}** *(no text of its own, according to the reader who checked the image; read before as: {em.get('was') or '-'})*"
                          + (f"  \n  <sub>seen: {em['seen']}</sub>" if em.get("seen") else ""))
                continue
            if l.get("nbest") or l.get("corrected"):
                ws = machine.words_of(l, cal)
                dip, plain, alts = machine.markup(ws), machine.for_translation(ws), machine.alternatives(ws)
            else:
                dip, plain, alts = l.get("greedy", ""), "", ""
            text.append(plain)
            md.append(f"- **l{l['line']:02d}** {dip}  \n  <sub>optical only: `{l.get('greedy', '')}`" + (f"; {alts}" if alts else "") + "</sub>")
        lp = f"{out}/{sub}_layout_marked/{m['name']}.json"
        if os.path.exists(lp) and json.load(open(lp)).get("layout", {}).get("answers"):
            L = json.load(open(lp, encoding="utf-8"))
            def what(e):
                t = e.get("target") or {}
                where = (f"page {t['page']}" if t.get("page") is not None and t.get("row") is None else f"l{t.get('row', 0):02d} after word {t.get('after_word', 0)}")
                bits = (["struck out" if e.get("struck") == "all" else "partly struck out"] if e.get("struck") else
                        ["struck ink that the reading has no word for"] if e.get("struck") == [] else []) \
                    + ([f"{e['role']}, read in {where}" if e.get("role") in ("insertion", "piece") else e["role"]] if e.get("role") else [])
                return ", ".join(bits) + ("" if e.get("sure") in ("sure", "probable") else " (unsure: not applied)") + (f": {e['seen']}" if e.get("seen") else "")
            md += ["", "## The page as written (layout step)\n",
                   "A reader who looked at the whole page recorded what is struck out and what belongs where (`passes layout`, "
                   "`config/layout.md`).  Below, the same words in the writer's order: insertions and pieces of lines at their place, "
                   "struck words ~~so~~.  No word was changed; the confidence marks of the list above are not repeated here.\n"]
            md += [f"- **l{l['line']:02d}** " + ((l.get('corrected') or {}).get('text') or "*(read elsewhere or empty)*").replace("~~ ~~", " ")
                   + (f"  \n  <sub>{what(l['layout'])}</sub>" if l.get("layout") else "") for l in L["lines"]]
        written, why = written_text(out, sub, m["name"], cal, wcache)
        if written is None and why != "no layout record":
            print(f"  ! {m['name']}: running text left in the order of the rows ({why})")
        german = "\n".join(t for t in (text if written is None else written) if t.strip())
        md += ["", "## Running German text (machine reading; unreliable words left out as ⟨…⟩)\n"]
        if written is not None:
            md.append("In the writer's order, by the layout record of the section above: insertions and pieces of lines at their place, "
                      "text that belongs to another page on that page, struck-out text left out.\n")
        md.append(german.replace("\n", " ") + "\n")
        if tr is not None:
            md += ["## English (machine translation of the machine reading)\n", tr.translate(german.replace("\n", " ")) + "\n"]
        open(f"{out}/{m['name']}.md", "w", encoding="utf-8").write("\n".join(md) + "\n")


PAD_X, PAD_Y = 40, 30        # margin of a row crop around the line's box, as in data/linecrops of the edition's manuscript


def _numbers(man):
    """Page numbers for the reading passes: the position in the manifest (it only grows, so numbers are stable)."""
    return {m["name"]: m.get("_number", k) for k, m in enumerate(man, 1)}


def stage_passes_prepare(man, out):
    """What both reading passes work from: OUT/passes/readings/pNNN.json (the readings under page numbers),
    OUT/passes/linecrops/pNNN/lLL.jpg (colour crop of each line from the page image) and OUT/passes/pages.json."""
    from PIL import Image
    num = _numbers(man)
    d = f"{out}/passes"
    os.makedirs(f"{d}/readings", exist_ok=True)
    pages = {}
    for m in man:
        src = f"{out}/readings/{m['name']}.json"
        if not os.path.exists(src):
            continue
        k = num[m["name"]]
        pages[f"{k:03d}"] = m["name"]
        R = json.load(open(src, encoding="utf-8"))
        assert R.get("blind"), f"{src}: the reading passes expect a reading without transcription"
        json.dump(R, open(f"{d}/readings/p{k:03d}.json", "w", encoding="utf-8"), ensure_ascii=False)
        cd = f"{d}/linecrops/p{k:03d}"
        if os.path.isdir(cd):
            continue
        os.makedirs(cd)
        page = Image.open(f"{out}/{m['image']}").convert("RGB")
        for l in json.load(open(f"{out}/lines/{m['name']}.json"))["lines"]:
            x0, y0, x1, y1 = l["bbox"]
            box = (max(0, x0 - PAD_X), max(0, y0 - PAD_Y), min(page.width, x1 + PAD_X), min(page.height, y1 + PAD_Y))
            page.crop(box).save(f"{cd}/l{l['line']:02d}.jpg", quality=92)
    json.dump(pages, open(f"{d}/pages.json", "w"), indent=1)
    return pages


def _layout_for(out, sub):
    """Folder of the layout record addressed to the reading OUT/SUB, or None if there is no record.  A record made on
    another reading of the same rows is carried over (scripts/layout_pass.py carry) into OUT/passes/layout_on_SUB."""
    import argparse as ap
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import layout_pass
    src = f"{out}/passes/layout"
    if not glob.glob(f"{src}/answers/p*.json"):
        return None
    made = json.load(open(f"{src}/made_from.json")) if os.path.exists(f"{src}/made_from.json") else {}
    names = {key: name for key, name in json.load(open(f"{src}/pages.json")).items() if os.path.exists(f"{src}/answers/p{key}.json")}
    same = made.get("sub") == sub and all(
        os.path.exists(f"{out}/{sub}/{name}.json")
        and made.get("rows", {}).get(name) == layout_pass.fingerprint(json.load(open(f"{out}/{sub}/{name}.json", encoding="utf-8"))["lines"])
        for name in names.values())
    if same:
        return src
    dst = f"{out}/passes/layout_on_{sub}"
    if os.path.isdir(dst):
        import shutil
        shutil.rmtree(dst)
    layout_pass.carry(ap.Namespace(run=out, out=dst, source=src, sub=sub, only=None, pages=None))
    return dst


def _text_answers(out, origins=None):
    """Folder with the text pass's answers page by page.  Page files in the writer's order (a layout record was there
    when `passes text` ran) can show a row on another page than its own; those answers are sorted back first."""
    import argparse as ap
    d = f"{out}/passes/text"
    if not os.path.exists(f"{d}/keys.json"):
        return f"{d}/answers"
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import layout_text, shutil
    if os.path.isdir(f"{d}_routed"):
        shutil.rmtree(f"{d}_routed")
    if glob.glob(f"{d}/answers/p*.json"):
        routed = layout_text.route(ap.Namespace(dest=d, answers=f"{d}_routed"))
        if origins is not None:
            origins.update(routed)
    return f"{d}_routed"


def stage_passes_text(man, out, n_alts=8):
    """Material for the reader of the text: OUT/passes/text/{INSTRUCTIONS.md, pages/pNNN.txt, answers/}.  Without a
    layout record the rows stand in the order of the row finder (config/corrector.md).  With one (`passes layout` run
    before, answers in OUT/passes/layout/answers) every row stands where the writer wants it read, with a note on what
    the record knows about it (scripts/layout_text.py; config/corrector.md + config/corrector_order.md)."""
    import shutil
    import argparse as ap
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import correct
    pages = stage_passes_prepare(man, out)
    d = f"{out}/passes/text"
    os.makedirs(f"{d}/pages", exist_ok=True); os.makedirs(f"{d}/answers", exist_ok=True)
    lay = _layout_for(out, "readings")
    if lay:
        import layout_text
        layout_text.make(ap.Namespace(run=out, layout=lay, dest=d, sub="readings", pages=",".join(str(int(k)) for k in pages), alts=n_alts))
        print(f"  (answers go to {d}/answers/pNNN.json)")
        return
    if os.path.exists(f"{d}/keys.json"):
        os.remove(f"{d}/keys.json")
    n = 0
    for k in pages:
        text, dn, _ = correct.page_file(json.load(open(f"{out}/passes/readings/p{k}.json", encoding="utf-8")), int(k), False, n_alts)
        open(f"{d}/pages/p{k}.txt", "w", encoding="utf-8").write(text)
        n += dn
    shutil.copyfile(f"{HERE}/config/corrector.md", f"{d}/INSTRUCTIONS.md")
    print(f"text pass: {len(pages)} pages, {n} rows to read -> {d}  (answers go to {d}/answers/pNNN.json)")


def stage_passes_look(man, out, gallery=None, per_sheet=5):
    """Material for the reader of the image (config/look_again.md): OUT/passes/look/{INSTRUCTIONS.md, pages, sheets, rows,
    gallery, answers}.  Needs the text pass's answers.  The gallery is a folder of labelled outlines of this hand
    (scripts/look_again.py gallery); without one the reader has no key to the hand and reads far worse."""
    import argparse as ap
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import look_again
    pages = stage_passes_prepare(man, out)
    t = _text_answers(out)
    done = [k for k in pages if os.path.exists(f"{t}/p{k}.json")]
    assert done, f"no answers of the text pass in {out}/passes/text/answers"
    if len(done) < len(pages):
        print(f"  ! text-pass answers for {len(done)} of {len(pages)} pages; the others are left out")
    look_again.build(ap.Namespace(out=f"{out}/passes/look", stage1=[t], gallery=gallery, per_sheet=per_sheet, eye=None, crops=f"{out}/passes/linecrops"),
                     [int(k) for k in done], f"{out}/passes/readings", known=False)


def stage_passes_layout(man, out):
    """Material for the reader of the page layout (config/layout.md): OUT/passes/layout/{INSTRUCTIONS.md, pages, rows,
    answers}.  That reader need not know the script: it records what is struck out, which rows or words are insertions
    and where they are to be read, which frames are pieces of another row's line, and what belongs to another page.
    Works from OUT/readings_corrected if the reading passes were applied, else from OUT/readings.  Run it before
    `passes text`: the text reader then gets the rows in the writer's order.  A record made on one reading is carried
    to the others by `passes text` and `passes apply`, so the layout of a page is read once."""
    import argparse as ap
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import layout_pass
    sub = "readings_corrected" if os.path.isdir(f"{out}/readings_corrected") else "readings"
    layout_pass.make(ap.Namespace(run=out, out=f"{out}/passes/layout", sub=sub, only=",".join(m["name"] for m in man), pages=None))


def _apply_layout(out, sub):
    """The layout record applied to OUT/SUB (scripts/layout_pass.py): OUT/SUB_layout_{layers,nostruck,survive,marked}."""
    import argparse as ap
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import layout_pass
    lay = _layout_for(out, sub)
    if not lay:
        return False
    layout_pass.apply(ap.Namespace(run=out, out=lay, sub=sub, only=None, pages=None, to=None))
    return True


def stage_passes_apply(man, out, translate=False):
    """Readings with the passes' result (OUT/readings_corrected/<page>.json) and the page reports rewritten from them.
    With answers of both passes the image reader's text counts where it listed a row; with the text pass alone, that."""
    import argparse as ap
    sys.path.insert(0, os.path.join(HERE, "scripts"))
    import correct, look_again
    pages = stage_passes_prepare(man, out)
    d = f"{out}/passes"
    origins = {}
    t, k2 = _text_answers(out, origins), f"{d}/look/answers"
    if not glob.glob(f"{t}/p*.json"):                      # no reading pass: the layout record alone, on the first readings
        assert _apply_layout(out, "readings"), f"no answers of the text pass in {t} and none of the layout step in {d}/layout/answers"
        stage_report(man, out, translate, defaults()["calibration"], sub="readings")
        print("reports rewritten from", f"{out}/readings", "with the layout record")
        return
    if glob.glob(f"{k2}/p*.json"):
        local_look = {int(k) for k in pages if os.path.isfile(f"{d}/look/local/pages/p{k}.json")}
        look_again.apply(ap.Namespace(readings=f"{d}/readings", out=f"{d}/corrected", stage1=[t], stage2=[k2], pages="all",
                                      local_look=local_look, cal=f"{HERE}/config/look_again_calibration.json"))
    else:
        correct.apply(ap.Namespace(readings=f"{d}/readings", out=f"{d}/corrected", dirs=[t], pages="all", cal=f"{HERE}/config/corrector_calibration.json"))
    from scripts.qwen_sources import local_sources
    sources = local_sources(d, pages, origins)
    os.makedirs(f"{out}/readings_corrected", exist_ok=True)
    for k, name in pages.items():
        R = json.load(open(f"{d}/corrected/p{k}.json", encoding="utf-8"))
        local = list(dict.fromkeys(source["stage"] for source in sources[k]))
        if local:
            R["local_reader"] = {"passes": local, "calibration": "unvalidated"}
            R["local_sources"] = sources[k]
        json.dump(R, open(f"{out}/readings_corrected/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
    lay = _apply_layout(out, "readings_corrected")
    stage_report(man, out, translate, defaults()["calibration"], sub="readings_corrected")
    print("reports rewritten from", f"{out}/readings_corrected" + (" with the layout record" if lay else ""))


def main():
    D = defaults()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read", help="photographs -> readings (+ translation)")
    r.add_argument("--photos", required=True, help="folder or glob of photographs")
    r.add_argument("--out", required=True)
    r.add_argument("--model", default=D["model"], help="default: config/pipeline.json")
    r.add_argument("--lm", default=D["lm"], help="default: config/pipeline.json")
    r.add_argument("--no-lm", action="store_true")
    r.add_argument("--single", action="store_true", help="every photograph shows one leaf (no gutter split)")
    r.add_argument("--rotate180", action="store_true")
    r.add_argument("--translate", action="store_true")
    r.add_argument("--alpha", type=float, default=None, help="decoder settings default to config/decoder.json")
    r.add_argument("--beta", type=float, default=None)
    r.add_argument("--beam", type=int, default=None)
    r.add_argument("--calibration", default=D["calibration"], help="default: config/pipeline.json")
    r.add_argument("--workers", type=int, default=6)
    r.add_argument("--rescore", action="store_true", default=bool(D["rescore"]),
                   help="re-rank the 20 readings of a line with the local large language model (needs about 18 GiB of GPU memory); "
                        "the weights in config/rescore.json and the calibration must have been made for the recogniser in use")
    r.add_argument("--rescore-gguf", metavar="MODEL", help="experimental local GGUF re-ranking using the configured coefficients")
    r.add_argument("--gguf-helper", metavar="EXE", help="path to the local gguf-logprobs executable")
    r.add_argument("--gguf-layers", type=int, default=0, help="layers to offload for GGUF ranking (default CPU)")
    r.add_argument("--gguf-threads", type=int, default=12, help="GGUF ranking threads")
    r.add_argument("--no-rescore", action="store_true", help="never re-rank (the default with the current recogniser)")
    q = sub.add_parser("passes", help="the two reading passes on readings made by `read` (reports/corrector.md)",
                       description="layout: whole pages with numbered rows for a reader who records what is struck out and what belongs "
                                   "where (config/layout.md); run it first.  text: page files for a reader that sees only text, in the "
                                   "writer's order if there is a layout record.  look: sheets, rows and gallery for a reader that sees the "
                                   "images; needs the text pass's answers.  apply: readings with the passes' result, the layout record "
                                   "carried to them and applied, and the reports rewritten.  "
                                   "The readers are not part of this program: an agent with file access to the folder, or a person, writes the "
                                   "answer files that the folder's INSTRUCTIONS.md describes.")
    q.add_argument("step", choices=["text", "look", "layout", "apply"])
    q.add_argument("--out", required=True, help="the output folder of `read`")
    q.add_argument("--gallery", help="look: folder of labelled outlines of this hand (scripts/look_again.py gallery)")
    q.add_argument("--per-sheet", type=int, default=5)
    q.add_argument("--translate", action="store_true")
    q.add_argument("--only", help="comma-separated page names (as in OUT/pages.json): the passes are prepared and applied for these pages only; "
                                  "the page numbers stay those of the whole run")
    from scripts import qwen_local
    qwen_local.arguments(sub.add_parser("local", help="answer a prepared pass using local llama-server"))
    readers = sub.add_parser("readers", help="show local reader profiles, packet changes and applied origins as JSON")
    readers.add_argument("--out", required=True, help="pipeline output directory containing passes/")
    a = ap.parse_args()
    if a.cmd == "readers":
        from scripts.qwen_inventory import inventory
        print(json.dumps(inventory(a.out), indent=2, ensure_ascii=False))
        return
    if a.cmd == "local":
        sys.path.insert(0, os.path.join(HERE, "scripts"))
        return qwen_local.main(a)
    if a.cmd == "passes":
        man = json.load(open(f"{a.out}/pages.json"))
        num = {m["name"]: k for k, m in enumerate(man, 1)}
        if a.only:
            want = a.only.split(",")
            assert set(want) <= set(num), sorted(set(want) - set(num))
            man = [m for m in man if m["name"] in want]
        for m in man:
            m["_number"] = num[m["name"]]
        if a.step == "text":
            stage_passes_text(man, a.out)
        elif a.step == "look":
            stage_passes_look(man, a.out, a.gallery, a.per_sheet)
        elif a.step == "layout":
            stage_passes_layout(man, a.out)
        else:
            stage_passes_apply(man, a.out, a.translate)
        return
    if bool(a.rescore_gguf) != bool(a.gguf_helper):
        ap.error("Use --rescore-gguf MODEL and --gguf-helper EXE together")
    if a.rescore_gguf and (a.no_lm or a.no_rescore):
        ap.error("GGUF ranking needs the decoder and cannot be combined with --no-lm or --no-rescore")
    photos = sorted(p for p in (glob.glob(os.path.join(a.photos, "*")) if os.path.isdir(a.photos) else glob.glob(a.photos))
                    if p.lower().endswith(IMG_EXT))
    print(f"{len(photos)} photographs")
    man = stage_pages(photos, a.out, a.single, a.rotate180); print("pages", len(man))
    stage_lines(man, a.out); print("lines done")
    stage_read(man, a.out, a.model, None if a.no_lm else a.lm, dict(alpha=a.alpha, beta=a.beta, beam=a.beam), a.workers); print("readings done")
    if (a.rescore or a.rescore_gguf) and not a.no_rescore and not a.no_lm:
        gguf = (dict(gguf=a.rescore_gguf, helper=a.gguf_helper, threads=a.gguf_threads, layers=a.gguf_layers)
                if a.rescore_gguf else None)
        stage_rescore(man, a.out, a.model, gguf)
        print("re-ranking done")
    stage_report(man, a.out, a.translate, a.calibration); print("reports in", a.out)


if __name__ == "__main__":
    main()
