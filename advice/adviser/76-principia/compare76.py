"""Replay the H41 retrieval comparison without using the key to generate candidates."""

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE),
    str(HERE.parent / "67-formulas"),
    str(HERE.parent / "66-repairs"),
]
from audit66 import RESERVED, ROOT, trials
from compare67 import credit, galleries, rank
from controls67 import PLANT, index, read
from inverse66 import analyze, inverse, sl

from pm76 import catalog, fingerprint, labels, skeleton

PANEL = "bf420544b91553cf636cd39e6b1cfeffa4b14dde"


@contextmanager
def snapshot():
    """The five later page edits change the old study's denominator. Read only public pages."""
    assert RESERVED == set(sl.TEST2930) == {25, 45, 64, 85, 91, 113}
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "edition/pages").mkdir(parents=True)
        for n in range(1, 126):
            if n in RESERVED:
                continue
            f = f"edition/pages/p{n:03}.md"
            raw = subprocess.check_output(["git", "show", PANEL + ":" + f], cwd=ROOT)
            (Path(tmp) / f).write_bytes(raw)
        current = sl.edition_rows

        def archived(n):
            with patch.object(sl, "HERE", tmp):
                return current(n)

        with patch.object(sl, "edition_rows", archived):
            yield


def public_rows():
    with snapshot():
        for n in range(1, 126):
            if n not in RESERVED:
                yield n, sl.edition_rows(n)[0]


def frozen():
    with snapshot():
        return read()


def options(damage):
    return {analyze(e.text)[0] for e in inverse(damage)}


def restrict(choices, hits):
    return (choices & hits) or choices


def decide(choices, book, blind, other):
    direct = {t for t in choices if fingerprint(t) in book}
    erased = {t for t in choices if skeleton(fingerprint(t)) in blind}
    lecture = {t for t in choices if fingerprint(t) in other}
    return direct, erased, lecture


def compare(choices, truth, direct, erased, lecture):
    random = credit(choices, truth)
    book = credit(restrict(choices, direct), truth)
    base = credit(restrict(choices, lecture), truth)
    return dict(
        mass=1,
        ambiguous=int(len(choices) > 1),
        uniform=random,
        erased=credit(restrict(choices, erased), truth),
        book=book,
        lecture=base,
        lecture_then_book=credit(restrict(restrict(choices, lecture), direct), truth),
        any_book=int(bool(direct)),
        any_lecture=int(bool(lecture)),
        unique_book_right=int(len(choices) > 1 and direct == {truth}),
        # Exploratory agreement counts, independent sources can repeat the same mistake.
        both_unique_right=int(len(choices) > 1 and direct == lecture == {truth}),
        both_unique_wrong=int(
            len(choices) > 1
            and len(direct) == 1
            and direct == lecture
            and truth not in direct
        ),
        no_lecture_book_right=int(
            not lecture and len(choices) > 1 and direct == {truth}
        ),
        no_lecture_book_wrong=int(
            not lecture
            and len(choices) > 1
            and len(direct) == 1
            and truth not in direct
        ),
        unique_book_wrong=int(
            len(choices) > 1 and len(direct) == 1 and truth not in direct
        ),
        narrowed=int(0 < len(direct) < len(choices)),
        gain=max(book - random, 0),
        loss=max(random - book, 0),
    )


def summary(c):
    return {k: round(float(v), 5) for k, v in sorted(c.items())}


def readers(text, planted):
    omit = {x.address for x in planted}
    parts = galleries(text, index(PLANT), omit)
    by_page = defaultdict(set)
    for a, source in text.items():
        t = analyze(source)[0]
        if t and a not in omit:
            by_page[fingerprint(t)].add(a[0])
    return parts, by_page


def outside(by_page, n):
    return {sig for sig, pages in by_page.items() if pages - {n}}


def actual(text, layer, planted, book, blind, units, by_page):
    entries = []
    groups = defaultdict(Counter)
    for x in planted:
        choices = options(x.damage)
        d, e, lecture = decide(choices, book, blind, outside(by_page, x.page))
        local = rank(choices, units[x.unit])
        ties = restrict(local, d)
        first = rank(restrict(choices, d), units[x.unit])
        truth = analyze(text[x.address])[0]
        assert truth in choices
        a = compare(choices, truth, d, e, lecture)
        a.update(
            local=credit(local, truth),
            local_then_book=credit(ties, truth),
            book_then_local=credit(first, truth),
            local_tie_narrowed=int(len(ties) < len(local)),
            tie_help=int(credit(ties, truth) > credit(local, truth)),
            tie_harm=int(credit(ties, truth) < credit(local, truth)),
        )

        def refs(t):
            return labels(book.get(fingerprint(t), []))

        scores = (
            "uniform",
            "local",
            "book",
            "erased",
            "lecture",
            "local_then_book",
            "book_then_local",
        )
        entries.append(
            dict(
                item=x.label,
                layer=layer[x.address],
                choices=len(choices),
                book_hits=len(d),
                local_hits=len(local),
                other_hits=len(lecture),
                key_refs=refs(truth),
                rival_refs=sorted({z for t in d - {truth} for z in refs(t)}),
                **summary({s: a[s] for s in scores}),
            )
        )
        for group in (
            "all",
            x.kind,
            layer[x.address],
            x.unit,
            "no lecture match" if not lecture else "lecture match",
        ):
            groups[group].update(a)
    return dict(by={k: summary(c) for k, c in groups.items()}, items=entries)


def weighted(text, layer, book, blind, by_page):
    # Every address contributes unit mass. Within an address, balance corruption types.
    sources = []
    for a, src in text.items():
        truth, valid, eligible = analyze(src)
        if not valid or not eligible:
            continue
        batch = list(trials(src))
        if not batch:
            continue
        assert sum(w for _, _, _, w in batch) == 1
        sources.append((a, truth, batch))
    reps = Counter(t for a, t, b in sources)
    units = defaultdict(Counter)
    for a, truth, batch in sources:
        other = outside(by_page, a[0])
        for kind, damage, _, weight in batch:
            choices = options(damage)
            assert truth in choices
            d, e, lecture = decide(choices, book, blind, other)
            counts = compare(choices, truth, d, e, lecture)
            for name, w in [
                ("all", weight),
                ("equal_tree", weight / reps[truth]),
                (kind, weight),
                (layer[a], weight),
                ("lecture match" if lecture else "no lecture match", weight),
                (f"p{a[0]:03}", weight),
            ]:
                units[name].update({k: w * v for k, v in counts.items()})
    return {k: summary(c) for k, c in units.items()}


def historical(book):
    data = json.loads(
        (ROOT / "annotations/gaps2930/transcription_formulas.json").read_text()
    )["places"]
    assert not {int(r["page"]) for r in data} & RESERVED
    counts = defaultdict(Counter)
    cases = []
    for row in data:
        t, r = [analyze(row[k])[0] for k in ("transcription", "first")]
        cat = "unparsed"
        if t and r:
            m, n = [labels(book.get(fingerprint(z), [])) for z in (t, r)]
            if bool(m) != bool(n):
                cat = "transcription only" if m else "first only"
                cases.append([row["page"], row["row"], row["kind"], cat, m or n])
            else:
                cat = "both" if m else "neither"
        counts[row["kind"]][cat] += 1
        counts["all"][cat] += 1
    return dict(counts=counts, identified=cases)


def main(folder):
    book = catalog(folder)
    blind = {skeleton(k) for k in book}
    text, layer, planted, _ = frozen()
    units, by_page = readers(text, planted)
    result = dict(
        panel=PANEL,
        signatures=len(book),
        propositions=len(labels(sum(book.values(), []))),
        displays=sum(map(len, book.values())),
        actual=actual(text, layer, planted, book, blind, units, by_page),
        weighted=weighted(text, layer, book, blind, by_page),
        historical=historical(book),
    )
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", required=True, type=Path)
    main(parser.parse_args().books)
