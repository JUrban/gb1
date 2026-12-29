"""Verify the sealed objections and their literal witnesses before joining the archive key."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
from dataclasses import dataclass
import io
import json
from pathlib import Path
import unicodedata

import read127 as reader
import prepare127 as prep
from read110 import check, decode, digest
import score125 as previous

PLAN = "07474a429b20329f2f7908bbf2f93dee8695b00f70c0ad1e27c35dd37cb4a439"
SIZES = "28885757e09d3528ce240c8972fe01ec614cbb4afa6872346507fd1052337473"


@dataclass(frozen=True)
class Offer:
    spot: tuple
    word: str
    strength: int


def normal(text):
    return unicodedata.normalize("NFC", text).casefold()


def cites(phrase, rows, current):
    parts = normal(phrase).split()
    if not 1 <= len(parts) <= 5 or not any(w != normal(current) for w in parts):
        return False
    for row in rows:
        words = [normal(w) for w in (row or [])]
        if any(words[i:i + len(parts)] == parts for i in range(len(words) - len(parts) + 1)):
            return True
    return False


def parse(card, key, reply):
    try:
        v = decode(reply.get("content")) if reply.get("finish") == "stop" else None
    except (ValueError, TypeError):
        return "invalid", None
    if (type(v) is not dict or set(v) != set(reader.FIELDS)
            or not all(type(v[k]) is str for k in ("reason", "evidence", "replacement"))
            or type(v["position"]) is not int or type(v["strength"]) is not int
            or not 0 <= v["strength"] <= 100 or not v["reason"].strip()):
        return "invalid", None
    i = v["position"]
    if i == 0:
        return "pass", None
    if i not in card["eligible"]:
        return "outside", None
    old = card["rows"][2][i - 1]
    word = normal(v["replacement"].strip())
    if not word.isalpha() or word == normal(old):
        return "bad_replacement", None
    offer = Offer((*key, i - 1), word, v["strength"])
    return ("cited" if cites(v["evidence"], card["rows"], old) else "uncited"), offer


def rank(items):
    return sorted(items, key=lambda x: (-x.strength, prep.source.tie(x.spot)))


def selection(plan, replies, cards, keys):
    seen, counts, chosen, uncited = set(), Counter(), [], []
    for job, reply in zip(plan, replies, strict=True):
        i = job["number"]
        check(job["arm"] == "review" and i not in seen and 0 <= i < len(cards))
        seen.add(i)
        state, offer = parse(cards[i], keys[i], reply)
        counts[state] += 1
        if offer is not None:
            (chosen if state == "cited" else uncited).append(offer)
    check(len(seen) == len(cards) == len(keys))
    return counts, rank(chosen), rank(uncited)


def join(rows):
    # This is the first point at which reference labels enter.
    historical, refs = prep.source.c.a.load()
    refs = {(p, line): words for (_, p, line), words in refs.items()}
    previous.check_keys(rows, historical, refs)
    labels = {}
    for spot in prep.source.agreements(rows):
        key, i = spot[:2], spot[2]
        current = rows[key].final
        j = prep.source.c.a.singles(current, refs[key]).get(i)
        labels[spot] = ("ambiguous" if j is None else
                        "match" if current[i] == refs[key][j] else "difference")
    check(Counter(labels.values()) == dict(match=1101, difference=80, ambiguous=17))
    return labels, refs


def describe(offers, rows, refs, labels):
    check(len({x.spot[:2] for x in offers}) == len(offers))
    effects = [previous.gain(rows, x.spot, x.word, refs) for x in offers]
    check(set(effects) <= {-1, 0, 1})
    return dict(n=len(offers), pages=len({x.spot[0] for x in offers}),
                difference=sum(labels[x.spot] == "difference" for x in offers),
                match=sum(labels[x.spot] == "match" for x in offers),
                ambiguous=sum(labels[x.spot] == "ambiguous" for x in offers),
                fixes=effects.count(1), harms=effects.count(-1), ties=effects.count(0),
                net=sum(effects), fix_pages=len({x.spot[0] for x, d in zip(offers, effects) if d > 0}))


def tie_range(offers, is_fix, limit=25):
    n = min(len(offers), limit)
    if not n:
        return dict(n=0, minimum=0, maximum=0)
    cutoff = offers[n - 1].strength
    above = [o for o in offers if o.strength > cutoff]
    tied = [o for o in offers if o.strength == cutoff]
    fixed, possible = sum(map(is_fix, above)), sum(map(is_fix, tied))
    slots = n - len(above)
    return dict(n=n, cutoff=cutoff, tied=len(tied), slots=slots,
                minimum=fixed + max(0, slots - (len(tied) - possible)),
                maximum=fixed + min(slots, possible))


def score(plan, replies):
    cards, keys, rows = prep.build()
    counts, chosen, other = selection(plan, replies, cards, keys)
    labels, refs = join(rows)
    def report(offers):
        return dict(cuts={str(n): describe(offers[:n], rows, refs, labels) for n in (10, 25, 50)},
                    all=describe(offers, rows, refs, labels),
                    ties_at_25=tie_range(offers, lambda x: previous.gain(rows, x.spot, x.word, refs) == 1))
    return dict(rows=len(rows), eligible=len(labels), baseline=Counter(labels.values()),
                outcomes=counts, cited=report(chosen), uncited=report(other))


def audit(dest):
    for name, pin in (("plan.json", PLAN), ("sizes.json", SIZES), ("packet.json", reader.PACKET)):
        check(digest((dest / name).read_bytes()) == pin)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = reader.run(dest, "replay")
    check(prep.build()[0] == decode((dest / "packet.json").read_bytes()))
    return dict(plan=PLAN, replay=seal, results=score(plan, replies))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
