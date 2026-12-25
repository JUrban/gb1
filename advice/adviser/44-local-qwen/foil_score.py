"""Aggregate foil diagnostics. Use original generated checks before conservative filtering."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from foil import PAGES, decode, shuffled
import score
from summary import compare, performance


def details(base, page, foil):
    storage = base if foil else base / "local"
    record = decode((storage / f"pages/p{page:03d}.json").read_bytes())
    answer = decode((base / f"answers/p{page:03d}.json").read_bytes())
    generated = {}
    for c in record["calls"]:
        reply = decode((storage / "requests" / (c["sha256"] + ".json")).read_bytes())
        if reply["sha256"] != c["sha256"] or reply["answer"]["page"] != page:
            raise ValueError("Wrong reply")
        for key, row in reply["answer"]["rows"].items():
            if key in generated:
                raise ValueError("Duplicate request")
            generated[key] = row
    return record, answer["rows"], generated


def confirmations(rows, minimum=0, full=False):
    counts = Counter()
    for key, row in rows.items():
        for check in row["checks"]:
            if check["verdict"] != "confirmed" or check["sure"] < minimum:
                continue
            word = " ".join(check["word"].lower().replace("ß", "ss").split())
            if word:
                match = tuple(sorted(check.items())) if full else word
                counts[key, match] += 1
    return counts


def analyze(run):
    original = run / "page/passes/look"
    foil = run / "foil"
    counter = Counter()
    for page in PAGES:
        _, aligned, gen = details(original, page, False)
        meta, wrong, other = details(foil, page, True)
        if list(gen) != list(other) or meta["mapping"] != dict(zip(gen, shuffled(list(gen)), strict=True)):
            raise ValueError("Unpaired image requests")
        counter["targets"] += len(gen)
        counter["different_images"] += meta["different"]
        for k in gen:
            counter["accepted_reading_changed"] += (aligned.get(k, {}).get("final") != wrong.get(k, {}).get("final"))
            counter["generated_reading_changed"] += gen[k]["final"] != other[k]["final"]
            counter["row_no_original_checks"] += not gen[k]["checks"]
            counter["row_no_foil_checks"] += not other[k]["checks"]
        for name, threshold, exact in (("span", 0, False), ("high_span", 85, False), ("complete", 0, True)):
            a = confirmations(gen, threshold, exact)
            b = confirmations(other, threshold, exact)
            counter[name + "_original"] += a.total()
            counter[name + "_wrong"] += b.total()
            counter[name + "_both"] += (a & b).total()

    def errors(folder):
        table = score.evaluate(run / "readings", run / "page/passes/text/answers", folder / "answers")
        return {(r["page"], r["row"]): r["stages"]["image_strict"]["word_errors"]["total"]
                for r in table["rows"]}, table["overall"]["comparisons"]["image_strict_vs_strict"]

    a, versus = errors(original)
    b, foil_versus = errors(foil)
    result = dict(checks=counter, aligned_errors=sum(a.values()), foil_errors=sum(b.values()),
                  aligned_vs_wrong=compare(b, a), aligned_vs_text=versus, wrong_vs_text=foil_versus,
                  inference=performance(foil, PAGES, selector=True))
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    print(json.dumps(analyze(parser.parse_args().out), indent=2))
