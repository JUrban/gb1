"""What a run says about itself when there is no transcription to score against.

    python scripts/ms1927/indicators.py RUN SUB --pages 17,18,19,22-38 [--per-page] [--json OUT]

RUN is a folder of `pipeline.py read` (with `pages.json`), SUB one of its reading folders (`readings`,
`readings_corrected`, ...); pages are positions in `pages.json`, counted from 1.  Per group of pages:
rows with text, words (formula marks and bare punctuation not counted), the mean calibrated probability
of a word being right, the errors that probability predicts (sum of 1 - p), the shares of the confidence
classes H / M / L / U (>= 0.9, >= 0.6, >= 0.3, below), and for readings that went through the passes the
rows the text reader changed, the rows the image reader listed and the rows it emptied.

The probabilities were calibrated on transcribed rows of the 1929/30 manuscript; on other pages they are
an estimate, and they say nothing about words that are missing or stand at the wrong place.  The use of
this script is to put pages without a transcription beside pages with one: the same figures, the same
code.  It opens no transcription of the pages it is run on; the calibration, and the word counts behind
a first reading's confidences, come from the transcribed 1929/30 pages.  Without a calibration file it
stops: raw scores would be read as probabilities, and a word at exactly 1 would not be counted.
"""
from __future__ import annotations

import argparse, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "src"))


def page_list(spec: str) -> list[int]:
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def page_figures(run: str, sub: str, name: str, cal) -> dict | None:
    from edition import machine
    path = f"{run}/{sub}/{name}.json"
    if not os.path.exists(path):
        return None
    R = json.load(open(path, encoding="utf-8"))
    f = dict(rows=0, words=0, sum_p=0.0, H=0, M=0, L=0, U=0, changed=0, looked=0, emptied=0, passes=0)
    for l in R["lines"]:
        l["_heldout"] = R.get("heldout")
        c = l.get("corrected") or {}
        if c:
            f["passes"] += 1
            f["changed"] += bool(c.get("changed"))
            f["looked"] += bool(c.get("looked"))
        if c.get("emptied") is not None:
            f["emptied"] += 1
            continue
        if not (l.get("nbest") or c):
            continue
        ws = [w for w in machine.words_of(l, cal) if w["p"] < 1.0]
        f["rows"] += bool(ws)
        for w in ws:
            f["words"] += 1
            f["sum_p"] += w["p"]
            f[w["cls"]] += 1
    return f


def add(a: dict, b: dict) -> dict:
    return {k: a[k] + b[k] for k in a}


def confidence_words(f: dict) -> int:
    """The machine-scored population. A collated edition uses words for rendered tokens."""
    count = sum(f[k] for k in "HMLU")
    if "confidence_words" in f and f["confidence_words"] != count:
        raise ValueError("confidence word count disagrees with classes")
    return count


def line(label: str, f: dict) -> str:
    words = confidence_words(f)
    n = max(1, words)
    predicted = words - f["sum_p"]
    s = (f"{label:<22} rows {f['rows']:4d}  words {words:5d}  mean p {f['sum_p'] / n:.3f}  predicted errors {predicted:6.1f} "
         f"= {100 * predicted / n:4.1f} %  H/M/L/U {100 * f['H'] / n:4.1f} {100 * f['M'] / n:4.1f} {100 * f['L'] / n:4.1f} {100 * f['U'] / n:4.1f} %")
    if f["passes"]:
        s += f"  rows changed {f['changed']} looked {f['looked']} emptied {f['emptied']} of {f['passes']}"
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run"); ap.add_argument("sub")
    ap.add_argument("--pages", required=True, help="positions in RUN/pages.json, e.g. 17,18,19,22-38")
    ap.add_argument("--per-page", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    from edition import machine
    import pipeline
    cal = machine.calibration(pipeline.defaults()["calibration"])
    if cal.get("missing"):
        raise SystemExit("no calibration file: the figures of this script would be raw scores")
    man = json.load(open(f"{a.run}/pages.json"))
    total, per = None, {}
    for k in page_list(a.pages):
        f = page_figures(a.run, a.sub, man[k - 1]["name"], cal)
        if f is None:
            print(f"page {k}: no file in {a.sub}")
            continue
        per[k] = f
        total = f if total is None else add(total, f)
        if a.per_page:
            print(line(f"page {k} {man[k - 1]['name']}", f))
    if total:
        print(line(f"{len(per)} pages", total))
    if a.json:
        json.dump(dict(run=a.run, sub=a.sub, pages=per, total=total), open(a.json, "w"), indent=1)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main()
