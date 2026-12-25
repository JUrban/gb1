"""Measure agreement of frozen proposals with the machine index, after prediction."""

import argparse
import csv
import json
from pathlib import Path

from parallels import ROOT, gaps, matches


def machine():
    from experiment import score

    d = json.loads((ROOT / "config/folds.json").read_text())
    pages = {p for rec in d["folds"] for p in rec["pages"]}
    if pages & set(d["test_pages_excluded"]):
        raise ValueError("reserved pages")
    allowed = set(gaps(pages))
    ref = {}
    with (ROOT / "transcription/machine_readings.tsv").open() as f:
        for record in csv.DictReader(f, delimiter="\t"):
            k = int(record["page"]), int(record["line"])
            if k not in allowed:
                continue
            if k in ref:
                raise ValueError("repeated row")
            ref[k] = score.words(record["proposal"])
    return ref


def comparison(items, ref):
    take = [x for x in items if x["triple"]]
    result = []
    for j, item in enumerate(take):
        k = tuple(item["q"])
        if k not in ref:
            continue
        a, b = matches(ref[k], item["triple"])
        result.append({"rank": j + 1, "q": list(k), "pair": a, "triple": b})
    return {
        "size": len(take),
        "compared": len(result),
        "pairs": sum(d["pair"] for d in result),
        "triples": sum(d["triple"] for d in result),
        "details": result,
    }


def run(private):
    ref = machine()
    proposals = json.loads((Path(__file__).parent / "proposals.json").read_text())
    full = json.loads(private.read_text())
    pages = {
        p
        for rec in json.loads((ROOT / "config/folds.json").read_text())["folds"]
        for p in rec["pages"]
    }
    allowed = set(gaps(pages))
    result = {}
    for tag in ("forward", "reverse"):
        short = proposals[tag]["top10"]
        values = [x for x in full[tag] if tuple(x["q"]) in allowed and x["triple"]]
        if values[:10] != short or len(values) != proposals[tag]["main"]:
            raise ValueError("changed proposals")
        result[tag] = {"top": comparison(short, ref), "all": comparison(values, ref)}
    result["extra"] = [
        {"q": list(k), "prediction": t, "exact": matches(ref[k], t)[1]}
        for k, t in [
            ((107, 8), ["so", "bekommen", "wir"]),
            ((81, 5), ["exportation", "und", "importation"]),
        ]
    ]
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("private", type=Path)
    print(json.dumps(run(p.parse_args().private), indent=2, ensure_ascii=False))
