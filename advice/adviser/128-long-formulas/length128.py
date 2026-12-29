"""H109 follow-up. Score frozen H91 formula controls by length, no new model calls."""
from argparse import ArgumentParser
from collections import Counter
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "123-qwen-formulas"))
import score123 as q

study = q.previous.study


def summarize(expected, predictions):
    out = {}
    for size, low, high in (("short", 1, 3), ("long", 4, 6)):
        ids = [i for i, g in expected.items() if low <= len(g) <= high]
        outcomes = {k: {i: study.grade(v[i], expected[i]) for i in ids}
                    for k, v in predictions.items()}
        out[size] = dict(n=len(ids), by_length=Counter(len(expected[i]) for i in ids),
                         grades={k: Counter(v.values()) for k, v in outcomes.items()})
        for name in ("original", "revised"):
            out[size][name] = Counter(
                ("both" if outcomes["opus"][i] == "correct" else "qwen_only")
                if outcomes[name][i] == "correct" else
                ("opus_only" if outcomes["opus"][i] == "correct" else "neither")
                for i in ids)
    return out


def audit(dest):
    # Refuse to score a partial run or hand-ins that differ from the sealed responses.
    result = q.audit(dest)
    gold = study.keys()
    _, mapping, _ = study.packet.packet()
    study.a.verify(study.m.H91)
    def read(folder):
        return {i: study.a.ma.kind_of(x[0]) for i, x in
                study.a.ma.read_answers(folder / "answers.tsv").items()}
    revised = read(dest / "revised")
    predictions = dict(
        opus=read(study.m.H91 / "opus"),
        original=read(dest / "original"),
        revised={mapping[i]: x for i, x in revised.items() if mapping[i]},
    )
    from formulas import fnorm
    with (study.m.H91 / "places.tsv").open() as f:
        lengths = {int(r["number"]): len(fnorm(r["key"])) for r in csv.DictReader(f, delimiter="\t")
                   if r["kind"] == "formula taken out"}
    q.check(lengths == {i: len(g) for i, g in gold.items()})
    q.check(len(lengths) == 28 and all(1 <= n <= 6 for n in lengths.values()))
    return dict(plan=result["plan"], replay=result["replay"], groups=summarize(gold, predictions))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("study123", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.study123.resolve()), indent=2, sort_keys=True))
