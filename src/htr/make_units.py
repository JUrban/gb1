"""Learn the BPE unit inventory for the recogniser's targets (see charset.py).

Counts: Bernays's own words on the training pages (weight 3 per token), the 1927
lecture (weight 1; it only feeds synthetic lines and the language model) and the
Ruess dictionary words of grades A/B (weight 0.3 per entry).  Held-out pages
(dev, test) are not used.

    python src/htr/make_units.py --merges 300 --out models/units_bpe300.json
"""
import argparse, json, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.charset import build_units, normalize, pieces, set_units  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402

ROOT = "/project"
W = re.compile(r"[a-zäöü]+")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--merges", type=int, default=300)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cnt = Counter()
    held = set(DEV_PAGES + TEST_PAGES)
    for ln in open(f"{ROOT}/data/lm/bernays_2930.jsonl", encoding="utf-8"):
        r = json.loads(ln)
        if not held & set(r["pages"]):
            for w in W.findall(normalize(r["text"])):
                cnt[w] += 3.0
    for w in W.findall(normalize(open(f"{ROOT}/data/lm/bernays_1927.txt", encoding="utf-8").read())):
        cnt[w] += 1.0
    for ln in open(f"{ROOT}/data/ruess/train_AB.jsonl", encoding="utf-8"):
        for w in W.findall(normalize(json.loads(ln)["text"])):
            cnt[w] += 0.3
    merges = build_units(cnt, a.merges)
    json.dump(dict(merges=merges, n_words=len(cnt)), open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    set_units(merges)
    units = sorted({x + y for x, y in merges}, key=lambda u: (-len(u), u))
    print(len(merges), "merges;", "longest units:", units[:60])
    print("2-letter units:", [u for u in units if len(u) == 2][:80])
    # how long do targets get?
    dev_txt = [json.loads(l) for l in open(f"{ROOT}/data/lm/bernays_2930.jsonl", encoding="utf-8")]
    nch = nsy = nw = one = 0
    for r in dev_txt:
        if set(r["pages"]) & set(DEV_PAGES):
            for w in W.findall(normalize(r["text"])):
                p = pieces(w); nch += len(w); nsy += len(p); nw += 1; one += len(p) == 1
    print(f"dev words: {nw}; symbols per word {nsy / nw:.2f} (characters: {nch / nw:.2f}); words that are a single symbol {one / nw:.2%}")
    print("examples:", {w: "|".join(pieces(w)) for w in ("ableitbar", "wahrheitsfunktion", "prädikatenkalkül", "identische", "schlussschema", "voraussetzung", "nicht", "formeln", "unabhängigkeit", "widerspruchsfrei")})


if __name__ == "__main__":
    main()
