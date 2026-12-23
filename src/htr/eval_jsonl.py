"""Character and word error rate of a recogniser on a file of labelled line images (jsonl: img, text).

    python src/htr/eval_jsonl.py --model M --data data/fh/dev_r0.jsonl [--lm models/lm]
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr import evaluate as E  # noqa: E402
from htr.metrics import cer, wer  # noqa: E402


def run(model_path, data, lm=None, model=None):
    items = [json.loads(l) for l in open(data, encoding="utf-8")]
    model = model or E.load_model(model_path)
    lps = [x.cpu().numpy() for x in E.line_logprobs(model, [it["img"] for it in items])]
    from htr.charset import signs_on
    from htr.signs import reduce_text
    rr = reduce_text if signs_on() else (lambda t: t)
    pairs = [(E.greedy_text(lp), rr(it["text"])) for lp, it in zip(lps, items)]
    res = dict(n=len(items), greedy_cer=round(cer(pairs), 4), greedy_wer=round(wer(pairs), 4))
    if lm:
        E._init(lm, {})
        nb = E._decode_page((lps, 1))
        p2 = [(n[0]["text"] if n else "", it["text"]) for n, it in zip(nb, items)]
        res.update(lm_cer=round(cer(p2), 4), lm_wer=round(wer(p2), 4))
    return res, pairs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--data", required=True); ap.add_argument("--lm", default=None)
    ap.add_argument("--show", type=int, default=0)
    a = ap.parse_args()
    res, pairs = run(a.model, a.data, a.lm)
    print(json.dumps(res))
    for h, r in pairs[: a.show]:
        print("REF", r[:110]); print("HYP", h[:110])
