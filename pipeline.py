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

Confidence classes used in the report (posterior of the word among the n-best readings):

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


def stage_read(man, out, model_path, lm_dir, dec_kw, nbest=20):
    from autoalign import line_logprobs, load_model
    from htr.decode import Decoder, Lexicon, confusion
    from htr.evaluate import greedy_text
    from lm.ngram import Mix
    os.makedirs(f"{out}/readings", exist_ok=True)
    todo = [m for m in man if not os.path.exists(f"{out}/readings/{m['name']}.json") and os.path.exists(f"{out}/lines/{m['name']}.json")]
    if not todo:
        return
    model = load_model(model_path)
    dec = None
    if lm_dir:
        dec = Decoder(Mix.load(f"{lm_dir}/lm.pkl"), Lexicon(json.load(open(f"{lm_dir}/lexicon.json")).keys()), **dec_kw)
    for m in todo:
        L = json.load(open(f"{out}/lines/{m['name']}.json"))["lines"]
        lps = line_logprobs(model, [f"{out}/lines/{m['name']}/l{l['line']:02d}.png" for l in L]) if L else []
        ctx = ("<s>", "<s>")
        res = []
        for l, lp in zip(L, lps):
            lp = lp.cpu().numpy()
            rec = dict(line=l["line"], greedy=greedy_text(lp))
            if dec is not None:
                nb = dec.decode(lp, ctx=ctx, nbest=nbest)
                if nb:
                    ctx = nb[0]["ctx"]
                rec["nbest"] = [dict(text=d["text"], score=round(d["score"], 2), am=round(d["am"], 2), lm=round(d["lm"], 2)) for d in nb[:5]]
                rec["words"] = [dict(w=w, p=round(p, 3), alts=[(a, round(q, 3)) for a, q in alts]) for w, p, alts in confusion(nb)]
            res.append(rec)
        json.dump(dict(page=m["name"], model=model_path, lines=res), open(f"{out}/readings/{m['name']}.json", "w"), ensure_ascii=False, indent=1)


def render_line(words):
    """(diplomatic string with confidence markup, translatable string, alternatives list)"""
    dip, plain, alts = [], [], []
    for w in words:
        c = conf_class(w["p"])
        if c in "HM":
            dip.append(w["w"]); plain.append(w["w"])
        elif c == "L":
            dip.append(f"[{w['w']}?]"); plain.append(f"[{w['w']}?]")
        else:
            dip.append(f"⟨{w['w']}?⟩"); plain.append("⟨…⟩")
        if c != "H" and w["alts"]:
            alts.append(f"{w['w']} {w['p']:.2f} / " + " / ".join(f"{a} {q:.2f}" for a, q in w["alts"]))
    return " ".join(dip), " ".join(plain), alts


def stage_report(man, out, translate=False):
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
              "`[Wort?]` doubtful (posterior 0.3–0.6), `⟨Wort?⟩` unreliable (< 0.3), `¤` formula region.\n"]
        text = []
        for l in R["lines"]:
            if "words" in l:
                dip, plain, alts = render_line(l["words"])
                text.append(plain)
            else:
                dip, alts = l["greedy"], []
                text.append(l["greedy"])
            md.append(f"- **l{l['line']:02d}** {dip}  \n  <sub>optical only: `{l['greedy']}`" + ("; alternatives: " + "; ".join(alts) if alts else "") + "</sub>")
        german = " ".join(t for t in text if t)
        md += ["", "## Running German text (machine reading)\n", german + "\n"]
        if tr is not None:
            md += ["## English (machine translation of the machine reading; unread words are left out)\n", tr.translate(german) + "\n"]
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
    r.add_argument("--alpha", type=float, default=0.6)
    r.add_argument("--beta", type=float, default=1.5)
    r.add_argument("--beam", type=int, default=32)
    a = ap.parse_args()
    photos = sorted(p for p in (glob.glob(os.path.join(a.photos, "*")) if os.path.isdir(a.photos) else glob.glob(a.photos))
                    if p.lower().endswith(IMG_EXT))
    print(f"{len(photos)} photographs")
    man = stage_pages(photos, a.out, a.single, a.rotate180); print("pages", len(man))
    stage_lines(man, a.out); print("lines done")
    stage_read(man, a.out, a.model, None if a.no_lm else a.lm, dict(alpha=a.alpha, beta=a.beta, beam=a.beam)); print("readings done")
    stage_report(man, a.out, a.translate); print("reports in", a.out)


if __name__ == "__main__":
    main()
