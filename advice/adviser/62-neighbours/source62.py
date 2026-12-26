"""Reconcile the public Opus rows. Optional Qwen mode requires the worker's sealed inputs."""

import json
import sys
import tarfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "56-reread"))
from compare import (
    HISTORY,
    canon,
    check,
    decode,
    digest,
    projection,
    reader,
    roster,
    two_pass,
    word_edits,
)
from conjectures import primary

QWEN = {
    0: (186, 1076, 327, 297, 283),
    1: (165, 1078, 303, 272, 274),
    2: (189, 1093, 321, 295, 294),
}


@dataclass(frozen=True)
class Row:
    fold: int
    page: int
    line: int
    ref: str
    initial: str
    strict: str
    final: str
    reply: dict | None


def extract(arc, name):
    with arc.extractfile(name) as f:
        return json.load(f)


def page_answers(arc, path, p):
    obj = extract(arc, path + f"/p{p:03d}.json")
    check(int(str(obj.get("page", p)).removeprefix("p")) == p)
    return canon(obj["rows"])


def historical():
    groups, by_page = roster()
    with (
        tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as a,
        tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as b,
    ):
        for f, pages in groups.items():
            x = extract(a, f"a1_lmb/score_opus_f{f}.json")["rows"]
            y = extract(b, f"score_look_opus_f{f}.json")["rows"]
            for left, right in zip(x, y, strict=True):
                check(
                    by_page[left["key"][0]] == f
                    and all(left[k] == right[k] for k in ("key", "ref", "first"))
                )
            for p in pages:
                text = page_answers(a, f"a1_lmb/text_v1_opus/f{f}", p)
                reply = page_answers(b, f"look_v1_opus/f{f}", p)
                pairs = [(s, t) for s, t in zip(x, y, strict=True) if s["key"][0] == p]
                first = {f"{s['key'][1]:02d}": s["first"] for s, _ in pairs}
                strict, final = two_pass(first, text, reply)
                for s, t in pairs:
                    line = s["key"][1]
                    k = f"{line:02d}"
                    check(strict[k] == s["strict"] and final[k] == t["strict"])
                    yield Row(
                        f,
                        p,
                        line,
                        s["ref"],
                        first[k],
                        strict[k],
                        final[k],
                        reply.get(k),
                    )


def local(root, base, ledger):
    """Mirror the worker's receipt checks. Do not open private material in public mode."""
    answer, _, previous = primary(root, base, ledger, "complete")
    for p, f in sorted(roster()[1].items()):
        prior, _, _ = reader(base, answer, "qwen", p, f)
        original, pin = projection(root / "data", p)
        first = {f"{r['line']:02d}": r.get("lm_text") or "" for r in original}
        strict, final = two_pass(first, *prior)
        body = (root / f"data/cv/a1_lmb/p{p:03d}.json").read_bytes()
        check(digest(body) == pin)
        page = Counter()
        for item in decode(body)["lines"]:
            if not item.get("text") or item.get("approx"):
                continue
            line = item["line"]
            k = f"{line:02d}"
            ref = item["text"]
            page.update(
                rows=1,
                words=len(ref.split()),
                before=word_edits(ref, strict[k])["errors"],
                after=word_edits(ref, final[k])["errors"],
            )
            yield Row(f, p, line, ref, first[k], strict[k], final[k], prior[1].get(k))
        expected = previous[str(p)]
        check(
            (page["rows"], page["words"], page["before"], page["after"])
            == (
                expected["rows"],
                expected["words"],
                expected["errors"]["qwen_text"],
                expected["errors"]["qwen_ink"],
            )
        )


def load(paths=None):
    rows = list(historical() if not paths else local(*paths))
    check(len(rows) == len({(r.page, r.line) for r in rows}) == 540)
    for f, totals in (QWEN if paths else HISTORY).items():
        batch = [r for r in rows if r.fold == f]
        actual = [len(batch), sum(len(r.ref.split()) for r in batch)]
        for attr in ("initial", "strict", "final"):
            actual.append(
                sum(word_edits(r.ref, getattr(r, attr))["errors"] for r in batch)
            )
        check(tuple(actual) == totals)
    return rows
