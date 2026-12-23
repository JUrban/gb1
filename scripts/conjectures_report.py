#!/usr/bin/env python
"""reports/conjectures.md from the likelihood comparisons of alternative wordings (src/htr/compare.py).

Two result files: reports/data/conjectures.json (model trained on everything except the lines under
examination) and reports/data/conjectures_split.json (split model: has not seen the dev and test pages).
For every line the result of the model that has NOT seen the line is used.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srcs = [json.load(open(f"{ROOT}/reports/data/{f}")) for f in ("conjectures.json", "conjectures_split.json")]
by, seen = {}, {}
for s in srcs:
    for r in s["results"]:
        (by if "held out" in r["status"] else seen).setdefault((r["page"], r["line"]), (r, s["model"]))
seen = {k: v for k, v in seen.items() if k not in by}
md = ["# Alternative wordings of single lines, weighed by the recogniser\n",
      "Where the hand alignment, the translation review or the recogniser itself suggested that a line reads "
      "differently from the expert transcription, the candidates were written down "
      "(`annotations/examine/conjectures.tsv`) together with a control wording, and the recogniser was asked how "
      "well each wording fits the ink of the line: the CTC log-likelihood of the whole line, in nats, relative "
      "to the best candidate (`src/htr/compare.py`).\n",
      "A difference of a few nats means nothing; tens of nats are a clear statement **about what the recogniser "
      "sees in this line image** — which is evidence, not proof: it shares the recogniser's blind spots "
      "(words it has never seen, misplaced line boundaries).  The transcription is not changed.\n"]
def section(items):
    for (pg, ln), (r, model) in sorted(items.items()):
        md.append(f"### p. {pg}, line {ln}\n")
        md.append(f"Raw reading without lexicon: `{r['raw_reading']}`  \n(model `{os.path.relpath(model, ROOT) if os.path.isabs(model) else model}`; {r['status']})\n")
        md.append("| Δ log-likelihood | wording | |")
        md.append("|---|---|---|")
        for c in sorted(r["candidates"], key=lambda c: -c["delta"]):
            md.append(f"| {c['delta']:+.1f} | {c['text']} | {c['label']} |")
        md.append("")


md.append(f"## Lines on pages the recogniser has never seen ({len(by)})\n")
section(by)
md.append(f"## Lines the recogniser was trained on ({len(seen)}): no independent test\n")
md.append("These lines are on training pages.  The recogniser has learnt them with the transcription as the label "
          "(also the model fine-tuned without them: it starts from weights that have seen them), so that the "
          "transcription comes out best is expected and says nothing about the conjecture.  The numbers are given "
          "only so that nobody repeats the run in the belief that it is a test.\n")
section(seen)
open(f"{ROOT}/reports/conjectures.md", "w", encoding="utf-8").write("\n".join(md))
print(len(by), "lines out of sample;", len(seen), "seen in training")
