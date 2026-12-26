"""Use two presentations of the same text to assess edited token reliability."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout, redirect_stderr
from fractions import Fraction
import io
import json
from math import lcm
from pathlib import Path

import choice_eval as ce
import confidence_audit as ca
import selective1_eval as fold
from page_bootstrap import bootstrap
from shared_words import unique_pairs
from score import ROOT, require
from qwen_local import decode

ARM = {False: "unsupported", True: "supported"}
PREDICTORS = ("short", "constant", "raw", "table")
HERE = Path(__file__).parent


def edited(first, strict, forward, ref, changes, page):
    before, after, choice = (s.split() for s in (first, strict, forward))
    support = {j for j, k in unique_pairs(after, choice).items() if after[j] == choice[k]}
    truth = ref.split() if ref is not None else None
    for event in ca.events(before, after, truth, ca.declarations(changes)):
        if event["kind"] != "deleted":
            event.update(page=page, supported=event["position"] in support, kept=before == choice)
        yield event


def count(events, cal):
    emitted = [e for e in events if e["kind"] != "deleted"]
    paired = [e for e in emitted if e["correct"] is not None and e["sure"] is not None]
    result = ca.summarize(events, cal)
    result["support"] = {}
    for flag, name in ARM.items():
        rows = [e for e in emitted if e["supported"] == flag]
        sample = [e for e in paired if e["supported"] == flag]
        result["support"][name] = dict(emitted=len(rows), unscored=sum(e["correct"] is None for e in rows),
            undeclared=sum(e["sure"] is None for e in rows), n=len(sample),
            hits=sum(e["correct"] for e in sample), short_kept=sum(e["kept"] for e in sample))
    require(sum(v["n"] for v in result["support"].values()) == result["paired"]["n"], "Lost cases")
    return result, paired


def fit_parameters(sample):
    groups = {}
    for flag, name in ARM.items():
        rows = [e for e in sample if e["supported"] == flag]
        hits = sum(e["correct"] for e in rows)
        groups[name] = dict(hits=hits, n=len(rows), ratio=[hits+1, len(rows)+2])
    return groups


def calibration():
    return decode((ROOT/"config/corrector_calibration.json").read_bytes())["strict"]


def fit(packet, choice, data, pilot, later):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        require(ce.evaluate(packet, choice, data, pilot) == decode((HERE/"choice-counts.json").read_bytes()),
                "Changed short results")
        previous = ca.evaluate(data, pilot, later)
        require(previous == decode((HERE/"confidence-counts.json").read_bytes()), "Changed full results")
        records, _ = ca.visibility.collect(data, pilot, later)
    refs = ce.references(packet, data, pilot)
    panels, both = {}, []
    cal = calibration()
    for name, arm, base in (("pilot", "pilot", pilot/"b2048"), ("fold0", "near", later/"near")):
        pages = ce.PANELS[name][0]
        choices, usage = ce.applications(packet, choice, pages)
        folder = base/"passes/text/answers"
        answers = {p: decode((folder/f"p{p:03d}.json").read_bytes())["rows"] for p in pages}
        events = []
        for (p, i), row in records[arm].items():
            if row["strict"] == row["first"]:
                continue
            pick = choices[p, i]
            require(pick["first"].split() == row["first"].split(), "Different input")
            ref = refs[name].get((p, i), (None, None))[1]
            change = answers[p][f"{i:02d}"]["changes"]
            events.extend(edited(row["first"], row["strict"], pick["forward"], ref, change, p))
        result, paired = count(events, cal)
        require({k: v for k, v in result.items() if k != "support"} == previous["panels"][arm],
                "Changed audit sample")
        panels[name] = dict(groups=result["support"], short_failed=usage["forward"]["failed"])
        both.extend(paired)
    require((len(both), sum(e["correct"] for e in both)) == (59, 27), "Changed fit")
    return dict(panels=panels, groups=fit_parameters(both), constant=[28, 61])


def predictions(event, model, cal):
    cell = model["groups"][ARM[event["supported"]]]
    estimates = dict(short=Fraction(*cell["ratio"]), constant=Fraction(*model["constant"]),
                     raw=Fraction(event["sure"], 100),
                     table=Fraction(str(round(ca.category_p(cal, event["category"]), 4))))
    require(all(0 <= p <= 1 for p in estimates.values()), "Invalid probability")
    return estimates


def qualify(n, hits, groups, mean, loss):
    if n < 35 or min(v["n"] for v in groups.values()) < 10:
        return False
    low, high = (Fraction(groups[k]["hits"], groups[k]["n"]) for k in ("unsupported", "supported"))
    return (high-low >= Fraction(15, 100) and abs(mean-Fraction(hits, n)) <= Fraction(1, 10)
            and all(loss[k]-loss["short"] >= Fraction(1, 100) for k in PREDICTORS[1:]))


def report(sample, model, cal, pages=None):
    if not sample:
        return dict(n=0, qualified=False)
    n = len(sample)
    hits = sum(e["correct"] for e in sample)
    cells = fit_parameters(sample)
    for cell in cells.values():
        del cell["ratio"]
    preds = [predictions(e, model, cal) for e in sample]
    losses = [{k: (p-e["correct"])**2 for k, p in pred.items()} for e, pred in zip(sample, preds, strict=True)]
    means = {k: sum(pred[k] for pred in preds)/n for k in PREDICTORS}
    mse = {k: sum(row[k] for row in losses)/n for k in PREDICTORS}
    scores = {k: dict(mean=round(float(means[k]), 6), brier=round(float(mse[k]), 6)) for k in PREDICTORS}
    result = dict(n=n, hits=hits, groups=cells, scores=scores,
                  qualified=qualify(n, hits, cells, means["short"], mse))
    if pages is not None:
        sizes = Counter(e["page"] for e in sample)
        require(set(sizes) <= set(pages) and len(pages) == len(set(pages)), "Wrong pages")
        savings = Counter()
        for event, loss in zip(sample, losses, strict=True):
            savings[event["page"]] += loss["constant"] - loss["short"]
        scale = lcm(*(x.denominator for x in savings.values()))
        deltas = [int(savings[p]*scale) for p in pages]
        ci, empty = bootstrap(deltas, [sizes[p] for p in pages])
        result["vs_constant"] = dict(saving=round(float(mse["constant"]-mse["short"]), 6),
                                     ci95=[round(x/(100*scale), 6) for x in ci], redraws=empty,
                                     pages_with_changes=len(sizes))
    return result


def test_fold(packet, out, gpu, data):
    model = decode((HERE/"support-fit.json").read_bytes())
    require(model["constant"] == [28, 61] and set(model["groups"]) == set(ARM.values()),
            "Unexpected fit")
    groups = model["groups"].values()
    require(sum(c["n"] for c in groups) == 59 and sum(c["hits"] for c in groups) == 27 and
            all(0 <= c["hits"] <= c["n"] and c["ratio"] == [c["hits"]+1, c["n"]+2]
                for c in groups), "Invalid training data")
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        original = fold.evaluate(packet, out, gpu, data)
        require(original == decode((out/"counts.json").read_bytes()), "Prior fold result changed")
        _, choices, usage = fold.short.rank(packet, out)
    failed = Counter(short=usage["forward"]["failed"], full=0)
    events = []
    for p, rows, _ in fold.short.records(data):
        page = decode((gpu/f"pages/p{p:03d}.json").read_bytes())
        failed["full"] += sum(c["status"] != "read" for c in page["calls"])
        by_id = {r["line"]: r for r in rows}
        for key, rec in page["rows"].items():
            i = int(key)
            source, pick = by_id[i], choices[p, i]
            first = (source.get("lm_text") or "").strip()
            require(first == pick["first"] and key == f"{i:02d}", "Changed fold input")
            text = (source.get("text") or "").strip()
            ref = text if text and not source.get("approx") else None
            events.extend(edited(first, rec["strict"], pick["forward"], ref, rec["changes"], p))
    cal = calibration()
    audit, sample = count(events, cal)
    main = report(sample, model, cal, fold.short.PAGES)
    anchored = report([r for r in sample if r["addressed"]], model, cal)
    for result, key in ((main, "paired"), (anchored, "anchored")):
        old = audit[key]
        # Legacy summaries accumulate floats. Allow a one-unit rounding
        # discrepancy at the sixth decimal when reproducing those diagnostics.
        require(result["n"] == old["n"] and (not old["n"] or
                result["hits"] == old["hits"] and all(
                    abs(result["scores"][k][m]-old[k][m]) < 1.01e-6
                    for k in ("raw", "table") for m in ("mean", "brier"))),
                "Inconsistent calibration")
    return dict(fallbacks=failed, counts=audit["counts"], coverage=audit["support"], main=main, anchored=anchored)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    steps = parser.add_subparsers(dest="step", required=True)
    for step, names in (("fit", ("packet", "choice", "data", "pilot", "later")),
                        ("test", ("packet", "out", "gpu", "data"))):
        command = steps.add_parser(step)
        for name in names:
            command.add_argument("--"+name, type=Path, required=True)
    args = vars(parser.parse_args())
    fn = fit if args.pop("step") == "fit" else test_fold
    print(json.dumps(fn(**args), indent=2, allow_nan=False))
