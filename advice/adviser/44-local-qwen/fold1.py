"""Conditional follow-up to the four-page local trial. Separate preparation and scoring."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
from correct import page_file
from qwen_local import decode, save_new

FOLD = decode((ROOT / "config/folds.json").read_bytes())["folds"][1]
PAGES = FOLD["pages"]
TEST = [25, 45, 64, 85, 91, 113]
PILOT = [30, 53, 89, 118]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def qualifies(report):
    """Use only the original full-page strict arm, no comparison-based selection."""
    def errors(group, stage):
        return group["stages"][stage]["word_errors"]["total"]

    whole = report["overall"]
    require(report["pages"] == PILOT and whole["rows"] == 61 and whole["reference_tokens"] == 420
            and errors(whole, "first") == 76, "Unexpected pilot")
    pages = report["per_page"]
    wins = sum(errors(pages[str(p)], "strict") < errors(pages[str(p)], "first") for p in PILOT)
    return errors(whole, "strict") <= 68 and wins >= 2


def records(data):
    require(len(set(PAGES)) == len(PAGES) == 22 and FOLD["fold"] == 1
            and not set(PAGES).intersection(PILOT + TEST), "Unexpected fold")
    folder = data / "cv/a1_lmb"
    meta = decode((folder / "fold_1.json").read_bytes())
    require(meta["fold"] == 1 and meta["blind"] is True and meta["pages"] == PAGES
            and meta["model"].endswith("/cv/a1_f1/last.pt") and meta["lm"].endswith("/cv/lmb_f1"),
            "Unexpected manifest")
    for p in PAGES:
        source = (folder / f"p{p:03d}.json").read_bytes()
        page = decode(source)
        require(page["page"] == f"p{p:03d}" and page["model"] == meta["model"]
                and page["blind"] is True and set(page["heldout"]) == set(PAGES + TEST),
                f"{p}: unexpected split or checkpoint")
        yield p, page["lines"], hashlib.sha256(source).hexdigest()


def prepared(page, rows):
    clean = []
    for line in rows:
        item = {key: line[key] for key in ("line", "greedy", "lm_text") if key in line}
        item["nbest"] = [{"text": a["text"]} for a in line.get("nbest") or []]
        clean.append(item)
    text, _, known = page_file(dict(blind=True, lines=clean), page, known=False, n_alts=8)
    require(not known, "Unexpected known material")
    return text


def prepare(data, run):
    require(qualifies(decode((run / "page.json").read_bytes())), "The pilot did not qualify")
    dest = run / "fold1/passes/text"
    (dest / "pages").mkdir(parents=True)
    (dest / "answers").mkdir()
    shutil.copyfile(ROOT / "config/corrector.md", dest / "INSTRUCTIONS.md")
    hashes = {}
    for p, rows, sha in records(data):
        hashes[str(p)] = sha
        (dest / f"pages/p{p:03d}.txt").write_text(prepared(p, rows), encoding="utf-8")
    save_new(run / "fold1/source.json", hashes)
    print("Prepared all 22 fold 1 pages")


def bootstrap(deltas, sizes, seed=4441):
    import numpy as np
    # Resample whole pages. Units are percentage points of WER saved.
    rng = np.random.default_rng(seed)
    i = rng.integers(0, len(deltas), size=(10000, len(deltas)))
    values = 100 * np.asarray(deltas)[i].sum(1) / np.asarray(sizes)[i].sum(1)
    return np.percentile(values, [2.5, 97.5]).tolist()


def verify_answers(run):
    folder = run / "fold1/passes/text"
    answers = {}
    for p in PAGES:
        raw = (folder / f"answers/p{p:03d}.json").read_bytes()
        stats = decode((folder / f"local/pages/p{p:03d}.json").read_bytes())
        require(hashlib.sha256(raw.rstrip()).hexdigest() == stats["answer_sha256"], "Changed answer")
        answers[p] = (decode(raw), hashlib.sha256(raw).hexdigest())
    return answers


def evaluate(data, run):
    from score import load_page, parse_answers, word_edits, formula_edits
    from collections import Counter
    answers = verify_answers(run)
    for p, (obj, _) in answers.items():
        load_page(obj, p, "text")
    inputs = decode((run / "fold1/source.json").read_bytes())
    all_rows = {}
    for p, rows, sha in records(data):
        require(sha == inputs[str(p)], "Input changed")
        saved = run / f"fold1/passes/text/pages/p{p:03d}.txt"
        require(saved.read_text() == prepared(p, rows), "Different prepared input")
        for r in rows:
            key = p, r["line"]
            require(key not in all_rows, "Duplicated row")
            all_rows[key] = r
    text, digests = parse_answers(answers, "text", all_rows)
    pages = {p: Counter() for p in PAGES}
    for key, row in all_rows.items():
        if not row.get("text") or row.get("approx"):
            continue
        p = key[0]
        ref, first = row["text"], row.get("lm_text") or ""
        by = pages[p]
        by.update(rows=1, tokens=len(ref.split()))
        for stage, hyp in [("first", first), ("strict", text.get(key, {}).get("strict", first)),
                           ("best", text.get(key, {}).get("best", first))]:
            errors = word_edits(ref, hyp)
            by.update({stage + "_" + name: n for name, n in errors.items()})
            if stage != "first":
                diff = errors["total"] - word_edits(ref, first)["total"]
                by[stage + ("_helps" if diff < 0 else "_harms" if diff > 0 else "_ties")] += 1
                by[stage + "_formula_rows"] += int(any(formula_edits(first, hyp).values()))
    total = sum(pages.values(), Counter())
    require((total["rows"], total["tokens"], total["first_total"]) == (165, 1078, 303),
            "Historical fold 1 baseline mismatch")
    checks = {}
    for stage in ("strict", "best"):
        saved = [r["first_total"] - r[stage + "_total"] for r in pages.values()]
        sizes = [r["tokens"] for r in pages.values()]
        checks[stage] = dict(improved=sum(n > 0 for n in saved), worsened=sum(n < 0 for n in saved),
                             saved=sum(saved), wer_points_saved=100*sum(saved)/sum(sizes),
                             ci95=bootstrap(saved, sizes))
    report = dict(pages=pages, total=total, comparisons=checks, answer_sha256=digests)
    save_new(run / "fold1/result.json", report)
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("prepare", "evaluate"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    args = ap.parse_args()
    (prepare if args.step == "prepare" else evaluate)(args.data, args.out)
