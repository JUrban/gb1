"""Error rates of reading files against the expert transcription.

    python src/htr/score.py --readings data/readings_blind --pages test [--out reports/data/test_scores.json]

Only lines whose transcription is placed exactly (no `!` in the alignment) are scored.
CER = character error rate, WER = word error rate (tokens separated by blanks; a formula
region is the single token ¤).  "oracle" is the best entry of the n-best list: how often the
right reading of a line is at least among the alternatives.  Words are also counted by
whether their type occurs in the lines the recogniser was trained on.
"""
from __future__ import annotations

import argparse, difflib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.calibrate import PUNCT, pages_of, train_counts  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402


def score(readings_dir, pages, heldout=None):
    import editdistance
    counts = train_counts(heldout if heldout is not None else DEV_PAGES + TEST_PAGES)
    g, l, o = [], [], []
    seen = [0, 0]; unseen = [0, 0]
    n_lines = n_exact = 0
    per_page = {}
    for pg in pages:
        R = json.load(open(f"{readings_dir}/p{pg:03d}.json"))
        pg_pairs = []
        for x in R["lines"]:
            if x.get("spec") != "T" or x.get("approx"):
                continue
            ref = x["text"]
            hyp = x.get("lm_text", x["greedy"])
            g.append((x["greedy"], ref)); l.append((hyp, ref)); pg_pairs.append((hyp, ref))
            nb = [d["text"] for d in x.get("nbest") or []] or [hyp]
            o.append((min(nb, key=lambda h: editdistance.eval(h.split(), ref.split())), ref))
            n_lines += 1; n_exact += int(hyp == ref)
            rt, ht = ref.split(), hyp.split()
            ok = [False] * len(rt)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=rt, b=ht, autojunk=False).get_opcodes():
                if tag == "equal":
                    for k in range(i1, i2):
                        ok[k] = True
            for w, k in zip(rt, ok):
                c = w.strip(PUNCT)
                if not c or c == "¤":
                    continue
                b = seen if counts.get(c, 0) else unseen
                b[0] += 1; b[1] += int(k)
        per_page[pg] = dict(lines=len(pg_pairs), cer=round(cer(pg_pairs), 4), wer=round(wer(pg_pairs), 4)) if pg_pairs else None
    return dict(pages=list(pages), lines=n_lines, words=sum(len(r.split()) for _, r in l),
                raw_cer=round(cer(g), 4), raw_wer=round(wer(g), 4), cer=round(cer(l), 4), wer=round(wer(l), 4),
                oracle_wer=round(wer(o), 4), lines_exact=n_exact,
                words_seen_type=seen[0], recall_seen=round(seen[1] / max(1, seen[0]), 4),
                words_unseen_type=unseen[0], recall_unseen=round(unseen[1] / max(1, unseen[0]), 4), per_page=per_page)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", required=True)
    ap.add_argument("--pages", default="dev")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    res = score(a.readings, pages_of(a.pages))
    print(json.dumps({k: v for k, v in res.items() if k != "per_page"}))
    for pg, r in res["per_page"].items():
        print(f"  p{pg:03d}: {r}")
    if a.out:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
