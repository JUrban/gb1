"""Recompute a shareable count-only summary after freezing all four-page answers."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import median

import score
from qwen_local import decode, encoded


def compare(first, second):
    if set(first) != set(second):
        raise ValueError("Unpaired rows")
    differences = [first[k] - second[k] for k in first]
    return dict(saved=sum(differences), helped=sum(i > 0 for i in differences),
                harmed=sum(i < 0 for i in differences), ties=differences.count(0),
                gross_saved=sum(max(i, 0) for i in differences), gross_cost=sum(max(-i, 0) for i in differences))


def performance(folder, pages, selector=False):
    """Count cached tokens and actual evaluations separately. Never sum times as wall time."""
    calls = []
    for p in pages:
        name = f"p{p:03d}.json"
        base = folder if selector else folder / "local"
        record = decode((base / "pages" / name).read_bytes())
        ans = decode((folder / "answers" / name).read_bytes())
        if hashlib.sha256(encoded(ans)).hexdigest() != record["answer_sha256"]:
            raise ValueError("Wrong provenance")
        calls.extend(record["calls"])
    return dict(calls=len(calls), images=sum(c["images"] for c in calls),
                prompt_tokens=sum(c["usage"]["prompt_tokens"] for c in calls),
                cached_tokens=sum(c["timings"]["cache_n"] for c in calls),
                prefill_tokens=sum(c["timings"]["prompt_n"] for c in calls),
                generated_tokens=sum(c["usage"]["completion_tokens"] for c in calls),
                median_generation_tps=round(median(c["timings"]["predicted_per_second"] for c in calls), 2),
                median_seconds=round(median(c["seconds"] for c in calls), 3))


def summary(run):
    page = run / "page/passes/text"
    look = run / "page/passes/look"
    group = run / "group/passes/text"
    ink = run / "ink/passes/text"
    choose = run / "select"
    geometry = run / "geometry/passes/layout"
    perf = {name: performance(folder, score.PAGES, name == "select") for name, folder in
            (("page", page), ("group", group), ("ink", ink), ("look", look), ("select", choose))}
    accepted = [p for p in range(1, 5) if (geometry / f"answers/p{p:03d}.json").is_file()]
    # Geometry is a separate smoke test. Never impute an answer for a failed page.
    perf["geometry"] = performance(geometry, accepted) if accepted else {}
    perf["geometry"]["valid_positions"] = accepted
    perf["geometry"]["missing_positions"] = sorted(set(range(1, 5)) - set(accepted))
    readings = run / "readings"
    totals, errors, changes = {}, {}, {}
    for name, folder in (("page", page), ("group", group), ("ink", ink), ("select", choose)):
        report = score.evaluate(readings, folder / "answers", look / "answers" if name == "page" else None)
        stages = ["strict"] if name == "select" else ["strict", "best"]
        if name == "page":
            stages.extend(["first", "image_strict", "image_best"])
        for stage in stages:
            key = "first" if stage == "first" else name + "_" + stage
            overall = report["overall"]
            info = overall["stages"][stage]
            totals[key] = dict(info["word_errors"],
                               per_page=[report["per_page"][p]["stages"][stage]["word_errors"]["total"]
                                         for p in score.PAGES], formula_errors=info["formula_errors"])
            if stage != "first":
                baseline = "strict" if stage == "image_strict" else "best" if stage == "image_best" else "first"
                stats = overall["comparisons"][f"{stage}_vs_{baseline}"]
                changes[key] = dict(relative_to=baseline, edits=stats["word_edits"]["total"],
                                    formulas=stats["formula_changes"])
            errors[key] = {(r["page"], r["row"]): r["stages"][stage]["word_errors"]["total"]
                           for r in report["rows"]}
    deltas = {key + "_vs_first": compare(errors["first"], values)
              for key, values in errors.items() if key != "first"}
    for better, base in (("page_strict", "group_strict"), ("ink_strict", "page_strict"),
                         ("page_image_strict", "page_strict"), ("page_image_best", "page_best"),
                         ("select_strict", "page_strict")):
        deltas[better + "_vs_" + base] = compare(errors[base], errors[better])
    return dict(pages=list(score.PAGES), rows=sum(score.PAGES.values()), tokens=score.TOKENS,
                totals=totals, comparisons=deltas, changes=changes, inference=perf)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(summary(args.out), indent=2))
