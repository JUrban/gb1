"""What the sign-level scheme costs before any image is read.

    python src/htr/signs_check.py [--pages dev]

For every transcribed line of the chosen pages: a recogniser output that puts all its weight on the
correct sign sequence, decoded with the lexicon and language model.  Errors that remain are words
the script does not tell apart and the language model resolves wrongly (or words not in the lexicon,
which the character scheme loses too: the same check is run for plain spelling as the yardstick).
"""
import argparse, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr import charset  # noqa: E402
from htr import evaluate as E  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES, bernays_items  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402


def perfect(text, eps=1e-4):
    ids = charset.encode(text)
    V = charset.vocab_size()
    seq, prev = [], None
    for i in ids:
        if i == prev:
            seq.append(0)
        seq.append(i); prev = i
    seq = [0] + seq + [0]
    lp = np.full((len(seq), V), np.log(eps / V), np.float32)
    for t, i in enumerate(seq):
        lp[t, i] = np.log(1 - eps)
    return lp


def run(pages, signs, lm="/project/models/lm"):
    from htr.signs import MERGES
    charset.set_units(MERGES if signs else None, signs=signs)
    items = [it for it in bernays_items(pages) if it.get("text")]
    bypage = {}
    for it in items:
        bypage.setdefault(it["page"], []).append(it)
    E._init(lm, dict(alpha=0.9, beta=1.5, beam=96, general_top=20000))
    pairs = []
    for p, its in sorted(bypage.items()):
        nb = E._decode_page(([perfect(it["text"]) for it in its], 1))
        pairs += [(n[0]["text"] if n else "", it["text"]) for n, it in zip(nb, its)]
    charset.set_units(None)
    return dict(lines=len(pairs), cer=round(cer(pairs), 4), wer=round(wer(pairs), 4)), pairs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="dev")
    a = ap.parse_args()
    pages = DEV_PAGES if a.pages == "dev" else DEV_PAGES + TEST_PAGES
    r0, _ = run(pages, False)
    r1, pairs = run(pages, True)
    print("spelling targets:", json.dumps(r0))
    print("sign targets:    ", json.dumps(r1))
    n = 0
    for h, r in pairs:
        hw, rw = h.split(), r.split()
        if len(hw) == len(rw):
            for x, y in zip(hw, rw):
                if x != y and n < 40:
                    print(f"   {y} -> {x}"); n += 1
