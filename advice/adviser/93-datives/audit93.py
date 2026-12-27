"""Retain the original ending? Archive-only replay. No writes or network calls."""

import json
import re
import sys
import tarfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "92-qwen-endings"))
import repair92 as archive  # noqa: E402

CUES = set("aus bei mit nach seit von zu gegenüber vom zum zur im am beim".split())
FAMILY = re.compile(r"(?:jed|dies|solch|welch)e[rmns]?")
TOKEN = re.compile(r"([^\w]*)([^\W\d_]+)([^\w]*)")


@dataclass(frozen=True)
class Site:
    i: int  # A1 slot
    j: int  # Opus slot
    direction: str
    letter: str
    cue: bool
    panel: bool


def shared_cue(a, b, i, j):
    for n in range(1, min(i, j, 3) + 1):
        prev = a[i - n]
        if prev != b[j - n] or re.search(r"[.,;:!?]", prev):
            break
        if prev.lower() in CUES:
            return True
    return False


def forced(a, b, i):
    loc = archive.positions(a, b, i)
    if len(loc) == 1:
        return next(iter(loc))
    return None


def select(a, b):
    """Only the two predictions enter this function. Never use reference indices."""
    for i, first in enumerate(a):
        x = TOKEN.fullmatch(first)
        if not x:
            continue
        j = forced(a, b, i)
        if j is None:
            continue
        y = TOKEN.fullmatch(b[j])
        if not y or x.group(1, 3) != y.group(1, 3):
            continue
        u, v = x[2], y[2]
        s, t = sorted((u, v), key=len)
        if len(s) < 3 or s != t[:-1] or t[-1] not in "nmrse":
            continue
        assert forced(b, a, j) == i
        panel = any(FAMILY.fullmatch(w.lower()) for w in (s, t))
        yield Site(
            i,
            j,
            "add" if u == s else "drop",
            t[-1],
            not x[1] and shared_cue(a, b, i, j),
            panel,
        )


def policies(s):
    yield "all"
    yield s.direction
    if s.direction == "add":
        if s.letter == "n":
            yield "add_n"
            yield "add_n_cue" if s.cue else "add_n_no_cue"
        elif s.cue:
            yield "add_other_cue"


def distance(a, b):
    return archive.costs(a, b)[-1]


def text_pass():
    out = {}
    with tarfile.open(archive.ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as f:
        for fold in range(3):
            rows = json.load(f.extractfile(f"a1_lmb/score_opus_f{fold}.json"))["rows"]
            for r in rows:
                key = tuple(r["key"])
                if key[0] not in archive.RESERVED | archive.EXAMPLES:
                    assert key not in out
                    out[key] = (fold, r["strict"].split())
    return out


def decisions():
    rows, middle = archive.archive(), text_pass()
    assert len(rows) == 519 and rows.keys() == middle.keys()
    for (page, line), r in sorted(rows.items()):
        fold, text = middle[page, line]
        a, b = r["a1"], r["opus_image"]
        loc = list(select(a, b))
        assert len(loc) == len({s.j for s in loc})
        yield page, line, fold, text, a, b, loc, r["ref"]


def audit():
    base = Counter()
    changes = defaultdict(Counter)
    pages = defaultdict(Counter)
    folds = defaultdict(Counter)
    locations = []
    for p, line, fold, text, a, b, loc, ref in decisions():
        original = distance(ref, b)
        base.update(rows=1, words=len(ref), final=original, a1=distance(ref, a))
        edits = defaultdict(dict)
        for s in loc:
            single = b.copy()
            single[s.j] = a[s.i]
            gain = original - distance(ref, single)
            result = {1: "fix", 0: "tie", -1: "harm"}[gain]
            k = forced(b, text, s.j)
            stage = (
                "unknown"
                if k is None
                else "already"
                if text[k] == b[s.j]
                else "later"
                if text[k] == a[s.i]
                else "third"
            )
            group = "study_families" if s.panel else "other"
            for tag in policies(s):
                key = f"{group}/{tag}"
                changes[key].update([result, stage])
                edits[key][s.j] = a[s.i]
            locations.append(
                [
                    p,
                    line,
                    s.i,
                    s.j,
                    group,
                    s.direction,
                    s.letter,
                    int(s.cue),
                    stage,
                    result,
                ]
            )
        for key, updates in edits.items():
            combined = [updates.get(j, w) for j, w in enumerate(b)]
            saved = original - distance(ref, combined)
            pages[key][p] += saved
            folds[key][fold] += saved
            changes[key]["edited_rows"] += 1
    scores = {}
    for group in ("other", "study_families"):
        for tag in (
            "all",
            "add",
            "drop",
            "add_n",
            "add_n_cue",
            "add_n_no_cue",
            "add_other_cue",
        ):
            key = f"{group}/{tag}"
            c, by_page = changes[key], pages[key]
            n = sum(c[k] for k in ("fix", "tie", "harm"))
            assert n == sum(c[k] for k in ("already", "later", "third", "unknown"))
            net = sum(by_page.values())
            scores[key] = dict(
                sites=n,
                **c,
                net_saved=net,
                errors=base["final"] - net,
                pages=dict(sorted(by_page.items())),
                fold_net=[folds[key][f] for f in range(3)],
            )
    return dict(baseline=base, scores=scores, locations=locations)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
