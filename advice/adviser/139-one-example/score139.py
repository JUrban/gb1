"""Exact uniform comparison, ordered-letter sensitivity and archived replies."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from statistics import mean

import example139 as e

# isort: split
from joint133 import components


@lru_cache(None)
def full_proofs():
    """Scoring only. Include the unary statements skipped by the binary solver."""
    coords, _, links = e.r.reader.logic132.read()
    return {k: group for group in components(coords, links) for k in group}


def names(s):
    return "".join(e.r.terms(s.upper()))


@dataclass
class Change:
    before: int
    fixes: list
    harms: list
    outside_binary_step: int
    distant: int
    old: int
    contrast: tuple

    @property
    def net(self):
        return len(self.fixes) - len(self.harms)


def evaluate(study, key, base, ask, reply, outside=False):
    after = study.teach(ask, reply, outside)
    other = sorted(set(key) - {ask})
    fixed = [k for k in other if base[k] != key[k] == after[k]]
    harmed = [k for k in other if base[k] == key[k] != after[k]]
    near = next((g for g in study.groups if ask in g), ())
    delta = {k: 1 for k in fixed} | {k: -1 for k in harmed}
    return Change(
        sum(base[k] == key[k] for k in other),
        fixed,
        harmed,
        sum(v for k, v in delta.items() if k not in near),
        sum(v for k, v in delta.items() if k not in full_proofs()[ask]),
        sum(v for k, v in delta.items() if set(names(key[k])) <= set(study.alphabet)),
        tuple(after[k] for k in ("49.29c", "49.29d") if k in other),
    )


def compare(study, key, screen=False):
    sites = e.addresses(study.ops)
    allowed = set(sites) if screen else None
    base = study.initial()
    replies = {reader: e.responses(sites, reader) for reader in ("c", "f")}
    print(
        "screened" if screen else "all",
        "coverage",
        len(sites),
        {r: len(v) for r, v in replies.items()},
    )
    for policy in ("recurring", "unfamiliar", "outside"):
        local = policy == "outside"
        ranking = study.rank(policy, allowed)
        if not ranking:
            print(policy, "no question")
            continue
        ask = ranking[0][0]
        trials = {
            k: evaluate(study, key, base, k, names(key[k]), local) for k, _ in ranking
        }
        print(policy, ask, "ordered reply", names(key[ask]), "top three", ranking[:3])
        print("perfect", trials[ask])
        predicted = study.teach(ask, names(key[ask]), local)
        print(
            "changed readings",
            [
                (k, key[k], base[k], predicted[k])
                for k in study.keys
                if k != ask and base[k] != predicted[k]
            ],
        )
        print("reversed", evaluate(study, key, base, ask, names(key[ask])[::-1], local))
        for reader, archive in replies.items():
            answer = archive.get(ask)
            print(reader, answer, evaluate(study, key, base, ask, answer, local))
        if policy != "unfamiliar":
            print(
                "uniform",
                len(trials),
                "mean net",
                mean(t.net for t in trials.values()),
                "distribution",
                sorted(Counter(t.net for t in trials.values()).items()),
            )
            print(
                "question, fixes, harms, net outside binary step, net outside full proof, net old alphabet"
            )
            for k, t in sorted(trials.items()):
                print(k, t.fixes, t.harms, t.outside_binary_step, t.distant, t.old)


def main():
    for photo, study, key in e.photographs():
        base = study.initial()
        print(
            photo, len(key), sum(s == base[k] for k, s in key.items()), study.alphabet
        )
        print(
            "contrast before",
            [(k, key[k], base[k]) for k in ("49.29c", "49.29d") if k in key],
        )
        compare(study, key)
        compare(study, key, True)


if __name__ == "__main__":
    main()
