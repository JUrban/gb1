"""How far does a change of scope words between machine readings take us?"""

from __future__ import annotations

import json
import re
import tarfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESERVED = {25, 45, 64, 85, 91, 113}
G01 = {89, 90, 92, 93, 102, 103, 104, 105, 119, 120, 121, 122}
STAGES = ("a1", "text", "image")

# No stemming by prefix. Strip only the endings listed here.
ADJ = ("", "e", "en", "er", "es", "em")
LEX = {}


def register(group, *bases, endings=("",)):
    for base in bases:
        for ending in endings:
            if (word := base + ending) in LEX:
                raise ValueError("ambiguous cue")
            LEX[word] = (group, base)


register("negative", "nicht", "ohne", "nie", "niemals", "weder", "noch")
register("negative", "kein", endings=ADJ)
register("scope", "nur", "mindestens", "höchstens", "genau")
register("scope", "all", "jed", "sämtlich", "irgendein", endings=ADJ)
register("condition", "wenn", "falls", "sofern", "dann")
register("condition", "notwendig", "hinreichend", "möglich", endings=ADJ)
for base, forms in {
    "muss": "muss müssen musst müsst musste mussten müsste müssten",
    "kann": "kann können kannst könnt konnte konnten könnte könnten",
    "darf": "darf dürfen darfst dürft durfte durften dürfte dürften",
}.items():
    for form in forms.split():
        LEX[form] = ("condition", base)
register("status", "ob")
register("status", "empirisch", endings=ADJ)
register("status", "frage", endings=("", "n"))
register("status", "problem", endings=("", "s", "e", "en"))
register("status", "beweis", endings=("", "e", "es", "en"))
register(
    "status",
    "beweisbar",
    "ableitbar",
    "gültig",
    "allgemeingültig",
    "erfüllbar",
    endings=ADJ,
)
register("variable", "frei", "gebunden", endings=ADJ)
FAMILIES = sorted({group for group, base in LEX.values()})


def words(text):
    return tuple(re.findall(r"[a-zäöü]+", text.casefold()))


def signature(text, family=None):
    return tuple(
        LEX[w][1]
        for w in words(text)
        if w in LEX and (family is None or LEX[w][0] == family)
    )


def distance(x, y):
    row = list(range(len(y) + 1))
    for i, w in enumerate(x, 1):
        nxt = [i]
        for j, v in enumerate(y, 1):
            nxt.append(min(row[j] + 1, nxt[-1] + 1, row[j - 1] + (w != v)))
        row = nxt
    return row[-1]


@dataclass(frozen=True)
class Line:
    key: tuple[int, int]
    fold: int
    ref: str
    machine: tuple[str, str, str]


def read(tar, member):
    with tar.extractfile(member) as fp:
        lines = json.load(fp)["rows"]
    rows = {tuple(r["key"]): r for r in lines}
    if len(rows) != len(lines) or any(
        n in RESERVED or not 1 <= n <= 125 for n, i in rows
    ):
        raise ValueError("unexpected address")
    return rows


def dataset():
    tables = ROOT / "reports"
    out = {}
    with (
        tarfile.open(tables / "correct_a1_lmb_text_v1.tar.gz") as t,
        tarfile.open(tables / "correct_a1_lmb_look_v1.tar.gz") as m,
    ):
        for fold in range(3):
            a = read(t, f"a1_lmb/score_opus_f{fold}.json")
            b = read(m, f"score_look_opus_f{fold}.json")
            if (
                len(a) != (186, 165, 189)[fold]
                or a.keys() != b.keys()
                or a.keys() & out.keys()
            ):
                raise ValueError("unpaired rows")
            for k in sorted(a):
                if any(a[k][field] != b[k][field] for field in ("ref", "first")):
                    raise ValueError("different inputs")
                out[k] = Line(
                    k,
                    fold,
                    a[k]["ref"],
                    (a[k]["first"], a[k]["strict"], b[k]["strict"]),
                )
    return out


def flags(machine, family=None):
    """Deterministic review selection on the three hypotheses alone."""
    if len(machine) != 3:
        raise ValueError("expected three machine readings")
    return len({signature(s, family) for s in machine}) > 1


def evaluate(rows, family=None):
    picked = {r.key for r in rows if flags(r.machine, family)}
    any_change = {r.key for r in rows if len({words(m) for m in r.machine}) > 1}
    if not picked <= any_change:
        raise ValueError("not a lexical difference")
    ref = {r.key: signature(r.ref, family) for r in rows}
    positive = {k for k, v in ref.items() if v}
    wrong = []
    stats = {}
    for i, name in enumerate(STAGES):
        pred = {r.key: signature(r.machine[i], family) for r in rows}
        bad = {k for k in ref if pred[k] != ref[k]}
        wrong.append(bad)
        stats[name] = dict(
            different=len(bad),
            different_on_positive=len(bad & positive),
            added_on_empty=len(bad - positive),
            edits=sum(distance(ref[k], pred[k]) for k in ref),
        )
    a, t, m = wrong
    review = dict(
        lexical_changes=len(any_change),
        flags=len(picked),
        caught=len(m & picked),
        agreed_error=len(m - picked),
        agreed_despite_other_word_changes=len((m - picked) & any_change),
        earlier_correct=len(m - (a & t)),
        random_expected=round(len(m & any_change) * len(picked) / len(any_change), 3)
        if any_change
        else 0,
    )
    return dict(
        n=len(rows),
        reference_nonempty=len(positive),
        reference_cues=sum(map(len, ref.values())),
        stages=stats,
        review=review,
        transitions=dict(
            text_fixes=len(a - t),
            text_breaks=len(t - a),
            image_fixes=len(t - m),
            image_breaks=len(m - t),
        ),
    )


def lexical(rows):
    """Within-row counts of exact, casefolded words. No stemming or alignment."""
    result = {}
    for group, match in (("cue", True), ("other", False)):

        def bag(s, match=match):
            return Counter(w for w in words(s) if (w in LEX) == match)

        tally = {}
        for j, name in enumerate(STAGES):
            pairs = [(bag(r.ref), bag(r.machine[j])) for r in rows]
            tally[name] = dict(
                reference=sum(a.total() for a, _ in pairs),
                missing=sum((a - b).total() for a, b in pairs),
                added=sum((b - a).total() for a, b in pairs),
            )
        result[group] = tally
    return result


def errors_by_row(rows):
    """Post hoc audit of the residuals. A row reply can concern other words."""
    result = {}
    with tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as arc:
        for r in rows:
            p, i = r.key
            if signature(r.ref) == signature(r.machine[-1]):
                continue
            with arc.extractfile(f"look_v1_opus/f{r.fold}/p{p:03d}.json") as f:
                page = json.load(f)
            replies = {int(k): v for k, v in page["rows"].items()}
            if len(replies) != len(page["rows"]) or int(page["page"]) != p:
                raise ValueError("reply key")
            reply = replies.get(i)
            result[f"{p}.{i:02}"] = dict(
                flagged=flags(r.machine),
                reference=signature(r.ref),
                final=signature(r.machine[-1]),
                image_checks=len(reply["checks"]) if reply else None,
            )
    return result


def analyze():
    rows = list(dataset().values())
    tokens = sum(len(r.ref.split()) for r in rows)
    errors = {
        name: sum(distance(r.ref.split(), r.machine[i].split()) for r in rows)
        for i, name in enumerate(STAGES)
    }
    return dict(
        token_count=tokens,
        lexical=lexical(rows),
        residuals=errors_by_row(rows),
        errors=errors,
        all=evaluate(rows),
        folds=[evaluate([r for r in rows if r.fold == i]) for i in range(3)],
        outside_g01=evaluate([r for r in rows if r.key[0] not in G01]),
        family={f: evaluate(rows, f) for f in FAMILIES},
    )


if __name__ == "__main__":
    print(json.dumps(analyze(), sort_keys=True, indent=2))
