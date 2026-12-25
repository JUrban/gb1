"""Reconstruct the vocabulary of G2/G8, bound transfer and optionally measure it with local answers."""

import argparse
import csv
import json
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

from labels_only import QUERY_PAGES, SOURCE_PAGES, gallery_index, unique

# Notebook as of 55dbbca, untrained reader on Bernays 41–43, exact reference positions.
ARMS = {
    "G0": ([], 0, 0, 0, 0, 36),
    "G2": ([3, 5], 129, 172, 93, 70, 95),
    "G8": (sorted(SOURCE_PAGES), 273, 459, 138, 120, 88),
}
TARGET = QUERY_PAGES


def core(w):
    return re.sub(r"[^a-zäöü]", "", w.lower())


def archive(root):
    with tarfile.open(root / "reports/correct_a1_lmb_text_v1.tar.gz") as arc:
        records = json.load(arc.extractfile("a1_lmb/score_opus_f2.json"))["rows"]
    return {tuple(r["key"]): r for r in records if r["key"][0] in TARGET}


def split_data(root):
    refs = {k: [core(w) for w in r["ref"].split()] for k, r in archive(root).items()}
    corpus = Counter(w for row in refs.values() for w in row if w)
    with (root / "transcription/occurrences.tsv").open() as f:
        occ = [
            (int(r["page"]), int(r["line"]), r["alignment"], core(r["written"]))
            for r in csv.DictReader(f, delimiter="\t")
        ]
    gallery = {}
    for name, (pages, n_types, n_crops, n_seen, _, _) in ARMS.items():
        assert not TARGET.intersection(pages)
        bank = Counter(
            w for p, _, flag, w in occ if p in pages and flag == "hand" and w
        )
        assert len(bank) == n_types and sum(min(n, 4) for n in bank.values()) == n_crops
        assert sum(corpus[w] for w in bank) == n_seen
        gallery[name] = set(bank)
    available = Counter(w for p, _, _, w in occ if p in TARGET and w)
    indexed = Counter(((p, line), w) for p, line, _, w in occ if p in TARGET and w)
    scored = Counter((k, w) for k, row in refs.items() for w in row if w)
    assert scored <= indexed and available.total() == 306
    assert len(refs) == 50 and corpus.total() == 256 and gallery["G2"] <= gallery["G8"]
    return refs, corpus, available, gallery


def describe(root):
    refs, corpus, available, g = split_data(root)
    out = {
        "n_rows": len(refs),
        "letter_positions": corpus.total(),
        "types": len(corpus),
    }
    for arm, (_, _, _, n_seen, right_in, right_out) in ARMS.items():
        unseen = Counter({w: n for w, n in corpus.items() if w not in g[arm]})
        assert unseen.total() == corpus.total() - n_seen
        single = sum(n == 1 for n in unseen.values())
        strict_single = sum(available[w] == 1 for w in unseen)
        misses = unseen.total() - right_out
        out[arm] = {
            "covered": n_seen,
            "covered_correct_reported": right_in,
            "uncovered": unseen.total(),
            "uncovered_correct_reported": right_out,
            "uncovered_types": len(unseen),
            "uncovered_singletons_scored": single,
            "minimum_right_on_these": max(0, single - misses),
            "uncovered_singletons_all_indexed": strict_single,
            "minimum_right_all_indexed": max(0, strict_single - misses),
            "minimum_net_gain_uncovered_vs_G0": right_out - ARMS["G0"][-1],
        }
    fh_n, fh_seen, fh_right = 471, 248, 129
    _, _, _, seen, hit_in, hit_out = ARMS["G8"]
    acc = (hit_in + hit_out) / corpus.total()
    reweighted = (
        hit_in / seen * fh_seen + hit_out / (corpus.total() - seen) * (fh_n - fh_seen)
    ) / fh_n
    out["different_hand"] = {
        "coverage_bernays": seen / corpus.total(),
        "coverage_diary": fh_seen / fh_n,
        "accuracy_bernays": acc,
        "accuracy_diary": fh_right / fh_n,
        "accuracy_bernays_with_diary_mix": reweighted,
        "mix_drop_percentage_points": 100 * (acc - reweighted),
        "gap_percentage_points": 100 * (acc - fh_right / fh_n),
    }
    first, strict = archive_readings(root)
    out["archived_text_pass_vs_first"] = compare(root, strict, first)
    return out


def archive_readings(root):
    records = archive(root)
    return [
        {k: [core(w) for w in r[field].split()] for k, r in records.items()}
        for field in ("first", "strict")
    ]


def answer_rows(root, answers, refs):
    # Only use after the visual answers have been fixed. No per-word answers written.
    sys.path[:0] = [str(root / "scripts"), str(root / "src")]
    from htr.charset import normalize

    rows = {}
    for file in sorted(answers.glob("p*.json")):
        d = json.loads(file.read_text(), object_pairs_hook=unique)
        for lid, v in d["rows"].items():
            k = (int(d["page"]), int(lid))
            if k in rows:
                raise ValueError(f"duplicate row {k}")
            if not isinstance(v, dict) or not any(
                isinstance(v.get(f), str) for f in ("reading", "strict")
            ):
                raise ValueError(f"expected raw or converted eye answer at {k}")
            value = v.get("reading", v.get("strict"))
            if not isinstance(value, str):
                raise TypeError(f"non-text reading at {k}")
            text = re.sub(r"⟨[^⟩]*⟩", "⟨?⟩", value.strip()) or "⟨?⟩"
            rows[k] = [core(w) for w in normalize(text).split()]
    if set(refs) - set(rows):
        raise ValueError(f"missing answers for {sorted(set(refs) - set(rows))}")
    return rows


def actual(root, answers, idx, versus=None):
    refs, _, _, g = split_data(root)
    if idx and set(gallery_index(idx)) != g["G8"]:
        raise ValueError(
            "Gallery mismatch. Recompute the position sets for the actual index."
        )
    rows = answer_rows(root, answers, refs)
    base = answer_rows(root, versus, refs) if versus else archive_readings(root)[1]
    return compare(root, rows, base)


def compare(root, rows, baseline):
    """Report each reference position once. Use identical spelling groups for both readings."""
    sys.path.insert(0, str(root / "scripts"))
    from correct import pairs

    refs, corpus, available, g = split_data(root)
    groups = {
        k: Counter()
        for k in ["all", "covered", "uncovered", "single_scored", "single_indexed"]
    }
    for k, ref in refs.items():
        hyp = rows[k]
        align = {i: j for i, j in pairs(ref, hyp) if i is not None}
        before = baseline[k]
        correct_before = {
            i
            for i, j in pairs(ref, before)
            if i is not None and j is not None and ref[i] == before[j]
        }
        for i, w in enumerate(ref):
            if not w:
                continue
            j = align[i]
            hit = int(j is not None and hyp[j] == w)
            kind = "covered" if w in g["G8"] else "uncovered"
            keys = ["all", kind]
            if kind == "uncovered" and corpus[w] == 1:
                keys.append("single_scored")
                if available[w] == 1:
                    keys.append("single_indexed")
            for key in keys:
                groups[key]["n"] += 1
                groups[key]["right"] += hit
                groups[key]["baseline_right"] += int(i in correct_before)
                groups[key]["gained"] += int(hit and i not in correct_before)
                groups[key]["lost"] += int(not hit and i in correct_before)
                if not hit:
                    reason = (
                        "missing"
                        if j is None
                        else "wrong_letters"
                        if hyp[j]
                        else "nonletter_or_gap"
                    )
                    groups[key][reason] += 1
    return groups


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repo", type=Path)
    p.add_argument(
        "--answers",
        type=Path,
        help="Local directory with p041.json etc. for one complete arm",
    )
    p.add_argument(
        "--index",
        type=Path,
        help="Check the real G8 gallery/index.json matches the public reconstruction",
    )
    p.add_argument(
        "--versus",
        type=Path,
        help="Local directory with baseline eye answers. Defaults to archived strict text pass.",
    )
    args = p.parse_args()
    root = args.repo.resolve()
    if (args.index or args.versus) and not args.answers:
        p.error("--index and --versus require --answers")
    result = (
        actual(root, args.answers, args.index, args.versus)
        if args.answers
        else describe(root)
    )
    print(json.dumps(result, indent=2))
