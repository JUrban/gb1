"""The words the transcriber marked doubtful: what the ink says according to the recogniser.

For every word marked `?` in the expert transcription (annotations/examine/lines.tsv, why =
doubtful) the reading file of its page gives, on the stretch of the line that a forced alignment
of the transcribed line assigns to the word:

  support   share of the transcribed word among all candidate words, without language model
  rank      its rank among the candidates
  optical   the best candidates at that place

and, independently, the recogniser's own reading of the whole line.

Only for words on pages the recogniser has never been trained on (the dev and test pages) is this
an independent statement.  On all other pages the recogniser was trained on the line with the
transcriber's word as its label, so agreement is expected and means nothing; only a lack of
support despite that training is worth reporting.  (A model fine-tuned without these lines does
not help: it starts from weights that have seen them.)

    python src/edition/doubtful.py [--readings=readings]   ->  reports/doubtful_words.md, reports/data/doubtful_words.json
"""
from __future__ import annotations

import csv, difflib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.calibrate import PUNCT  # noqa: E402

ROOT = "/project"


def norm(w: str) -> str:
    return w.lower().replace("ß", "ss").strip(PUNCT)


def judge(e, in_reading):
    """supported | plausible | not supported | no statement"""
    if e is None:
        return "no statement"
    if e.get("rank") is None:                  # the word occurs nowhere in what the recogniser knows
        return "plausible" if in_reading else "word unknown to the recogniser"
    if e["rank"] <= 2 and e["support"] >= 0.2:
        return "supported"
    if e["rank"] <= 10 and e["support"] >= 0.01 or in_reading:
        return "plausible"
    return "not supported"


def collect(sub="readings"):
    rows = []
    for r in csv.DictReader(open(f"{ROOT}/annotations/examine/lines.tsv", encoding="utf-8"), delimiter="\t"):
        if r["why"] != "doubtful":
            continue
        pg, ln, word = int(r["page"]), int(r["line"]), r["what"]
        f = f"{ROOT}/data/{sub}/p{pg:03d}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f, encoding="utf-8"))
        l = next((x for x in R["lines"] if x["line"] == ln), None)
        if l is None:
            continue
        ev = [e for e in (l.get("evidence") or []) if norm(e["tok"]) == norm(word)]
        e = ev[0] if ev else None
        reading = l.get("lm_text", "")
        hyp, ref = [norm(t) for t in reading.split()], [norm(t) for t in (l.get("text") or "").split()]
        at = None                                           # what the free reading has in the place of the word
        if norm(word) in ref:
            k = ref.index(norm(word))
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=hyp, b=ref, autojunk=False).get_opcodes():
                if j1 <= k < j2:
                    at = norm(word) if tag == "equal" else " ".join(hyp[i1:i2]) or "∅"
        rows.append(dict(page=pg, line=ln, word=word, text=l.get("text"), reading=reading, at=at,
                         support=None if e is None else round(e["support"], 4), rank=None if e is None else e["rank"],
                         optical=[] if e is None else [(a, round(q, 3)) for a, q in e["alts"][:5]],
                         judgement=judge(e, at == norm(word)), model=R.get("model", ""),
                         out_of_sample=pg in (R.get("heldout") or [])))
    return rows


def main():
    sub = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--readings=")), "readings")
    rows = collect(sub)
    os.makedirs(f"{ROOT}/reports/data", exist_ok=True)
    json.dump(rows, open(f"{ROOT}/reports/data/doubtful_words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    oos = [r for r in rows if r["out_of_sample"]]
    ins = [r for r in rows if not r["out_of_sample"]]
    c = Counter(r["judgement"] for r in oos)
    weak = [r for r in ins if r["judgement"] in ("not supported", "word unknown to the recogniser")]

    def table(rs):
        t = ["| page, line | transcribed | judgement | support | rank | optically best candidates | free reading at that place |",
             "|---|---|---|---|---|---|---|"]
        for r in rs:
            opt = ", ".join(f"{a} {q:.2f}" for a, q in r["optical"])
            t.append(f"| p. {r['page']}, l{r['line']:02d} | {r['word']}? | {r['judgement']} | "
                     f"{'' if r['support'] is None else format(r['support'], '.3f')} | {r['rank'] or ''} | {opt} | {r['at'] or ''} |")
        return t

    md = ["# The transcriber's doubtful words: what the recogniser sees in the ink\n",
          f"The expert transcription marks words with a question mark; {len(rows)} of them could be located on a "
          "manuscript line (`annotations/examine/lines.tsv`).  For each the table gives the optical evidence at the "
          "place of the word: the share of the transcribed word among all candidate words without any language model "
          "(*support*) and its *rank*, the optically best candidates, and what the recogniser reads at that place "
          "when it reads the line on its own.  *supported* = best or second-best candidate with support ≥ 0.2; "
          "*plausible* = among the ten best, or read by the recogniser on its own; *not supported* = neither.\n",
          "This is evidence, not a ruling: the recogniser gets about three words in four right, it knows only "
          "words it has met, and the stretch of ink it assigns to a word can be off.\n",
          f"## Words on pages the recogniser has never seen ({len(oos)})\n",
          "These are independent statements (dev and test pages; split model).  "
          f"Summary: {', '.join(f'{k} {v}' for k, v in c.most_common())}.\n"] + table(oos) + [
          f"\n## Words on training pages ({len(ins)})\n",
          "The recogniser was trained on these lines with the transcriber's word as the label.  Support for the word "
          "is therefore expected and proves nothing; these rows are listed for completeness.  What may be worth a "
          f"look is a lack of support *despite* that training ({len(weak)} words: "
          + ", ".join(f"p. {r['page']} {r['word']}?" for r in weak) + ").  A cleaner test would need a model trained "
          "from the start without these lines (about eight GPU hours; not done).\n"] + table(ins)
    md.append("\nLines in full (transcription / free reading):\n")
    for r in rows:
        md.append(f"* p. {r['page']}, l{r['line']:02d}: {r['text']}  \n  → {r['reading']}")
    open(f"{ROOT}/reports/doubtful_words.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"{len(rows)} doubtful words; out of sample {len(oos)}: {dict(c)}; in training without support: {len(weak)}")


if __name__ == "__main__":
    main()
