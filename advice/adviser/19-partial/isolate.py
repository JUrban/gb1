"""Audit partial-vocabulary provenance and isolate the effect of decoder adaptation on frozen runs."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from htr.charset import fix_typos, normalize
from lm.ngram import tokenize
from score1927 import infix, not_found, words

LATER = (12, 13, 14, 16, 20, 21, 78, 90, 91, 104)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def vocabulary(text):
    # Boundaries between sentences do not affect the set of words.
    return {
        w
        for line in text.split("\n")
        for w in tokenize(fix_typos(normalize(line)))
        if re.fullmatch("[a-zäöü]+", w)
    }


def checked(base, part, text):
    if any("b1927" in sources for sources in base.values()):
        raise ValueError("baseline has 1927 labels")
    tagged = {w for w, sources in part.items() if "b1927" in sources}
    expected = vocabulary(text)
    if tagged != expected:
        raise ValueError(
            f"1927 credits differ: {len(tagged - expected)} extra, {len(expected - tagged)} absent"
        )
    if set(part) != (base.keys() | expected):
        raise ValueError("vocabulary changes beyond the requested part")
    if any(set(part[w]) - {"b1927"} != set(src) for w, src in base.items()):
        raise ValueError("other credits changed")
    if any(set(part[w]) != {"b1927"} for w in part.keys() - base.keys()):
        raise ValueError("a new word has another origin")
    return part.keys() - base.keys()


def same_file(value, path):
    # Run from the build directory when provenance paths are relative.
    return bool(value) and Path(value).resolve() == Path(path).resolve()


def audit_model(base, partial, excerpt):
    bi, pi = [load(d / "info.json") for d in (base, partial)]
    if bi.get("with_1927") is not False or bi.get("part_1927"):
        raise ValueError("unexpected baseline metadata")
    if pi.get("with_1927") is not False or not same_file(pi.get("part_1927"), excerpt):
        raise ValueError("unexpected partial metadata or path")
    for k in ("heldout", "weights", "unigram_weight", "beta"):
        if bi.get(k) != pi.get(k):
            raise ValueError(f"unmatched model property {k}")
    lex, plus = [load(d / "lexicon.json") for d in (base, partial)]
    return checked(lex, plus, excerpt.read_text(encoding="utf-8"))


def read(d, name, model, excerpt=None):
    r = load(d / "readings" / (name + ".json"))
    if r["page"] != name or not r["blind"] or not same_file(r["lm"], model):
        raise ValueError(f"unexpected page or LM for {name}")
    for channel in ("lm", "vocab"):
        part = r.get(channel + "_part_1927")
        if r[channel + "_with_1927"] is not False or (
            not same_file(part, excerpt) if excerpt else part is not None
        ):
            raise ValueError(f"unexpected {channel} provenance for {name}")
    lines = r["lines"]
    ids = [l["line"] for l in lines]
    if ids != sorted(set(ids)):
        raise ValueError(f"unordered or duplicated rows at {name}")
    return r["model"], lines


def window(ref, pairs, new):
    a, b, c = [], [], []
    count = 0
    affected = 0
    for line, alt in pairs:
        if (line["line"], line["w"], line["greedy"]) != (
            alt["line"],
            alt["w"],
            alt["greedy"],
        ):
            raise ValueError("different lines, widths or greedy letters")
        x = words(line["lm_text"])
        y = words(alt["lm_text"])
        a.extend(x)
        b.extend(y)
        count += int(x != y)
        use = bool(new.intersection(y))
        affected += int(use)
        c.extend(x if use else y)

    def score(h):
        return [infix(ref, h)[0], not_found(ref, h)]

    return {
        "n": len(ref),
        "rows": len(pairs),
        "word_sequence_changed": count,
        "rows_using_new": affected,
        "reference_new_tokens": sum(w in new for w in ref),
        "original": score(a),
        "partial": score(b),
        "restore_rows_using_new": score(c),
    }


def report(op, new):
    refs = load(op.reference)
    m = load(ROOT / "annotations/ms1927/mapping.json")["pages"]
    runs = [op.clean_run, op.partial_run]
    pages = [{r["name"] for r in load(d / "pages.json")} for d in runs]
    out = {}
    for i, r in enumerate(refs):
        p = r["page"]
        if p not in LATER:
            continue
        end = refs[i + 1]["page"] if i + 1 < len(refs) else p + 2
        chosen = sorted(
            (q, name) for name, q in m.items() if q is not None and p <= q < end
        )
        if not chosen or chosen[0][0] != p:
            raise ValueError(f"no own page for block {p}")
        pairs = []
        for _, name in chosen:
            if not all(name in s for s in pages):
                raise ValueError(f"unpaired page {name}")
            a, x = read(runs[0], name, op.clean_lm)
            b, y = read(runs[1], name, op.partial_lm, op.excerpt)
            if a != b:
                raise ValueError(f"recogniser differs on {name}")
            pairs.extend(zip(x, y, strict=True))
        out[p] = window(words(r["text"]), pairs, new)
    # The reference before def872a had two extra heading tokens in block 20.
    if set(out) != set(LATER) or sum(s["n"] for s in out.values()) not in (1418, 1420):
        raise ValueError(
            "expected the 1,418 word comparison or its 1,420 word predecessor"
        )
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for arg in ("clean_lm", "partial_lm", "excerpt"):
        ap.add_argument(arg, type=Path)
    ap.add_argument("--clean-run", type=Path)
    ap.add_argument("--partial-run", type=Path)
    ap.add_argument(
        "--reference", type=Path, help="existing reference.json, offline evaluator only"
    )
    op = ap.parse_args()
    optional = [op.clean_run, op.partial_run, op.reference]
    if any(optional) and not all(optional):
        ap.error("supply both runs and the key or none")
    new = audit_model(op.clean_lm, op.partial_lm, op.excerpt)
    print(len(new), "new entries. All credits for 1927 match the supplied excerpt")
    if all(optional):
        print(json.dumps(report(op, new), indent=2))
