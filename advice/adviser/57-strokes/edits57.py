"""Recover marked and additional formulas in the 128 paired public G3 rows."""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/ms1927"), str(ROOT / "scripts"), str(ROOT / "src")]
import collate
import formulas
import gaps2930

DATA = ROOT / "annotations/gaps2930"
ANS = DATA / "answers"
RESERVED = {25, 45, 64, 85, 91, 113}
SHEFFER = {(9, r) for r in range(10, 14)}
LONG = r"\outerstroke"


def read(run, only=None):
    out = defaultdict(list)
    used = set()
    for f in sorted((ANS / run).glob("*/page???.edits.tsv")):
        page = int(f.name[4:7])
        if page in RESERVED or (only is not None and page not in only):
            continue
        if page in used:
            raise ValueError("duplicate page")
        used.add(page)
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            rid, op, where, text, cert, *note = line.split("\t")
            r = int(rid.removeprefix("r"))
            out[page, r].append(
                {
                    "row": r,
                    "op": op,
                    "where": where,
                    "text": text,
                    "cert": int(cert),
                    "note": " ".join(note),
                }
            )
    return dict(out)


def key_rows(p, macros):
    s = (ROOT / f"edition/pages/p{p:03d}.md").read_text()
    block = s.split("## C. Formulas\n", 1)[1].split("## D.", 1)[0]
    by_row = defaultdict(list)
    for r, tex in re.findall(r"^\| l(\d+) \| `(.+)` \| *$", block, re.MULTILINE):
        by_row[int(r)].append(formulas.expand(tex, macros))
    return dict(by_row)


def parts(ops, marks):
    """Word numbers from the recheck reader. Fill non-math positions with inert words."""
    if any(o["op"] == "insert" and o["where"] != f"after {marks[-1]}" for o in ops):
        raise ValueError("insertion separated from the final mark")
    if [int(o["where"]) for o in ops if o["op"] == "formula"] != marks or any(
        o["op"] not in ("formula", "insert")
        or not re.fullmatch(r"\$[^$]+\$", o["text"])
        for o in ops
    ):
        raise ValueError("unexpected edit pattern")
    r = ops[0]["row"]
    base = [
        {"text": "¤" if i in marks else "w", "row": r, "k": i, "struck": False}
        for i in range(1, max(marks) + 1)
    ]
    tokens, missed = collate.apply(base, ops, rows={r})
    tokens, n = gaps2930.repair_formula_lines(tokens, ops)
    line = gaps2930.row_formulas(tokens)
    if missed or n or [t for _, _, t, _ in line] != [o["text"] for o in ops]:
        raise ValueError("failed replay or changed edit order")
    return [(k, t) for _, _, t, k in line]


def panel():
    macros = formulas.macros_of(
        (ROOT / "PB-MathLog27-30.tex").read_text().split(r"\begin{document}", 1)[0]
    )
    second = read("recheck")
    pages = {p for p, _ in second}
    first = read("third", pages)
    refs = {p: key_rows(p, macros) for p in pages}
    for k, b in sorted(second.items()):
        p, r = k
        if any(o["op"] != "formula" for o in b):
            raise ValueError("recheck edits changed")
        marks = [int(o["where"]) for o in b]
        ref = list(zip(marks, refs[p][r], strict=True))
        if marks != sorted(set(marks)):
            raise ValueError("ambiguous mark order")
        yield k, (ref, parts(first[k], marks), parts(b, marks))


def label(x, y, z):
    if x == y:
        return "all" if x == z else "second_only"
    if x == z:
        return "first_only"
    return "both" if y == z else "three"


def sym(s):
    return tuple(formulas.fnorm(s))


def stream(parts, normal=sym):
    return tuple(z for _, t in parts for z in normal(t))


def notation(tex, sheffer=False):
    """Local comparisons only. Keep the scope of any enclosing bar or subscript."""
    # Expand Fraktur words only at a term boundary, never after a scope command.
    tex = re.sub(
        r"(^|\\sim\s*|\\&\s*|\$\s*)\\mathfrak\{([A-Za-z]{2,})\}",
        lambda m: m[1] + " ".join(r"\mathfrak{" + c + "}" for c in m[2]),
        tex,
    )
    # The two separate predicate names on 81.18. Never drop arbitrary braces.
    tex = re.sub(r"(^|\.)\{\\it (Zw|Kg)\}(?=\()", r"\1\2", tex)
    if sheffer:
        tex = re.sub(r"\{\\Big\s*\\vert\}|\\big/", lambda m: " " + LONG + " ", tex)
        tex = re.sub(r"\\vert\b", "/", tex)
    return sym(tex)


def annotated(k, edits):
    """For 9.11–13 the first reader supplied the length distinction in a note."""
    record = []
    for e in edits:
        tex = e["text"]
        if k in SHEFFER and tex.count("/") >= 2:
            where = re.search(r"\b(first|middle) stroke (?:is )?longer\b", e["note"])
            if not where:
                raise ValueError("missing stroke observation")
            i = {"first": 0, "middle": 1}[where[1]]
            pos = [m.start() for m in re.finditer("/", tex)][i]
            tex = tex[:pos] + r"\big" + tex[pos:]
        record.append((None, tex))
    return record


def score():
    rows = dict(panel())
    extra = read("third", {9})
    original = defaultdict(Counter)
    streams = defaultdict(Counter)
    by_site = defaultdict(list)
    fixes = defaultdict(list)
    controls = Counter()
    for k, (ref, a, b) in rows.items():
        addr = f"{k[0]}.{k[1]:02}"
        sites = [(m, sym(t), sym(dict(a)[m]), sym(dict(b)[m])) for m, t in ref]
        suspect = any(len(x) >= 4 and x != y for _, x, y, _ in sites)
        for m, x, y, z in sites:
            lab = label(x, y, z)
            cond = (
                ("different" if suspect else "sampled_same") if len(x) >= 4 else "short"
            )
            original[cond][lab] += 1
            if cond == "different" and lab != "all":
                by_site[lab].append([*k, m])
        projected = [
            [(m, tex) for m, tex in seq if m is not None] for seq in (ref, a, b)
        ]
        if any(m is None for m, _ in a):
            fixes["has_insert"].append(addr)
            if len(ref) == 1:
                if len(a) != 2 or a[1][0] is not None:
                    raise ValueError("unexpected one-mark split")
                checks = {
                    "intact": a,
                    "delete_first": a[1:],
                    "delete_second": a[:1],
                    "swap": a[::-1],
                }
                for mode, seq in checks.items():
                    controls[mode] += int(stream(seq) == stream(ref) == stream(b))
                if stream(ref) == stream(a) == stream(b):
                    fixes["one_mark_exact"].append(addr)

        def norm(t, sheffer=k in SHEFFER):
            return notation(t, sheffer)

        annotated_a = annotated(k, extra[k]) if k in SHEFFER else a
        layers = {
            "marked": [tuple((m, sym(t)) for m, t in s) for s in projected],
            "ordered": [stream(s) for s in (ref, a, b)],
            "notation": [stream(s, norm) for s in (ref, a, b)],
            "notes": [stream(s, norm) for s in (ref, annotated_a, b)],
        }
        prev = None
        for stage, sides in layers.items():
            now = label(*sides)
            streams[stage][now] += 1
            if prev and now != prev:
                fixes[f"{stage} {prev} -> {now}"].append(addr)
            prev = now
        if prev in ("first_only", "second_only", "three"):
            fixes["remaining_reader_disagreements"].append(addr)
    confirmed = {
        (r["page"], r["row"])
        for r in json.loads((DATA / "transcription_formulas.json").read_text())[
            "places"
        ]
    }
    if {(p, r) for p, r, _ in by_site["both"]} != confirmed:
        raise ValueError("different confirmed sites")
    return {
        "paired_rows": len(rows),
        "paired_pages": len({p for p, _ in rows}),
        "by_original_mark": original,
        "by_row": streams,
        "events": fixes,
        "one_mark_controls": controls,
        "unconfirmed_long_marks": {k: v for k, v in by_site.items() if k != "both"},
    }


if __name__ == "__main__":
    print(json.dumps(score(), indent=2, sort_keys=True, ensure_ascii=False))
