#!/usr/bin/env python
"""Gabelsberger manuscript pipeline: photographs -> lines -> readings with alternatives -> translation.

Works on any folder of photographs; nothing in here is specific to the Bernays pages.

    python pipeline.py read  --photos DIR --out OUT [--model models/final/best.pt] [--lm models/lm]
                             [--single] [--rotate180] [--translate]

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


def stage_rescore(man, out, model_path):
    """Re-rank the 20 readings of every line with the local large language model (src/htr/rescore.py,
    weights from config/rescore.json), then refresh word positions and optical support of the changed lines."""
    cfg = f"{HERE}/config/rescore.json"
    names = [m["name"] for m in man if os.path.exists(f"{out}/readings/{m['name']}.json")]
    todo = [n for n in names if "rescored" not in json.load(open(f"{out}/readings/{n}.json"))]
    if not todo or not os.path.exists(cfg):
        return
    from htr import rescore
    from htr.read_pages import realign
    c = json.load(open(cfg))
    rescore.add_llm_scores(f"{out}/readings", todo, rescore.Scorer(), f"{out}/readings")
    print("re-ranked best readings changed:", rescore.apply(f"{out}/readings", todo, c["gamma"], c["delta"]))
    import gc, torch
    gc.collect(); torch.cuda.empty_cache()
    realign(f"{out}/readings", todo, model_path, img_of=lambda name, line: f"{out}/lines/{name}/l{line:02d}.png")


def stage_report(man, out, translate=False, cal_path=None):
    from edition import machine
    cal = machine.calibration(cal_path)
    tr = None
    if translate:
        from mt import Translator
        tr = Translator()
    for m in man:
        p = f"{out}/readings/{m['name']}.json"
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
        for l in R["lines"]:
            l["_heldout"] = R.get("heldout")
            if l.get("nbest"):
                ws = machine.words_of(l, cal)
                dip, plain, alts = machine.markup(ws), machine.for_translation(ws), machine.alternatives(ws)
            else:
                dip, plain, alts = l["greedy"], "", ""
            text.append(plain)
            md.append(f"- **l{l['line']:02d}** {dip}  \n  <sub>optical only: `{l['greedy']}`" + (f"; {alts}" if alts else "") + "</sub>")
        german = "\n".join(t for t in text if t.strip())
        md += ["", "## Running German text (machine reading; unreliable words left out as ⟨…⟩)\n", german.replace("\n", " ") + "\n"]
        if tr is not None:
            md += ["## English (machine translation of the machine reading)\n", tr.translate(german.replace("\n", " ")) + "\n"]
        open(f"{out}/{m['name']}.md", "w", encoding="utf-8").write("\n".join(md) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read", help="photographs -> readings (+ translation)")
    r.add_argument("--photos", required=True, help="folder or glob of photographs")
    r.add_argument("--out", required=True)
    r.add_argument("--model", default=os.path.join(HERE, "models/final/best.pt"))
    r.add_argument("--lm", default=os.path.join(HERE, "models/lm"))
    r.add_argument("--no-lm", action="store_true")
    r.add_argument("--single", action="store_true", help="every photograph shows one leaf (no gutter split)")
    r.add_argument("--rotate180", action="store_true")
    r.add_argument("--translate", action="store_true")
    r.add_argument("--alpha", type=float, default=None, help="decoder settings default to config/decoder.json")
    r.add_argument("--beta", type=float, default=None)
    r.add_argument("--beam", type=int, default=None)
    r.add_argument("--calibration", default=None, help="default: models/lm/calibration.json")
    r.add_argument("--workers", type=int, default=6)
    r.add_argument("--no-rescore", action="store_true",
                   help="skip the re-ranking by the large language model (needs ≈18 GiB of GPU memory); "
                        "the confidence calibration was fitted on re-ranked readings, so confidences are then approximate")
    a = ap.parse_args()
    photos = sorted(p for p in (glob.glob(os.path.join(a.photos, "*")) if os.path.isdir(a.photos) else glob.glob(a.photos))
                    if p.lower().endswith(IMG_EXT))
    print(f"{len(photos)} photographs")
    man = stage_pages(photos, a.out, a.single, a.rotate180); print("pages", len(man))
    stage_lines(man, a.out); print("lines done")
    stage_read(man, a.out, a.model, None if a.no_lm else a.lm, dict(alpha=a.alpha, beta=a.beta, beam=a.beam), a.workers); print("readings done")
    if not a.no_rescore and not a.no_lm:
        stage_rescore(man, a.out, a.model); print("re-ranking done")
    stage_report(man, a.out, a.translate, a.calibration); print("reports in", a.out)


if __name__ == "__main__":
    main()
