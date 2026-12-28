"""Can a visible application restore a missing argument without spoiling a bare sign?"""

import csv
import json
import re
from collections import Counter, defaultdict

import audit100 as a
import visible100 as v


def letter(token):
    return bool(re.fullmatch(r"[A-Za-z]|(?:FR|SC)[A-Za-z]|\\[A-Za-z]+", token))


def bare(seq):
    return bool(seq and len(seq) == 1 and letter(seq[0]))


def application(seq):
    return (
        len(seq) == 4
        and letter(seq[0])
        and seq[1] == "("
        and letter(seq[2])
        and seq[3] == ")"
    )


def applications(seed, context):
    return {
        f[i : i + 4]
        for f in context
        for i in range(len(f) - 3)
        if f[i] == seed[0] and application(f[i : i + 4])
    }


def offer(seed, left, right):
    if not bare(seed):
        return {}
    before = applications(seed, left)
    after = applications(seed, right)
    both = before | after
    pools = {
        "before": before,
        "after": after,
        "both": both,
        "cautious": both if seed not in left and seed not in right else set(),
    }
    return {name: next(iter(opts)) for name, opts in pools.items() if len(opts) == 1}


def visible_trials(pages, expected=20):
    # Only first/last six lines of adjacent pages occur inside parenthesized sections.
    page = owner = None
    by_section = defaultdict(list)
    seen = set()
    active = False
    extra = set()
    for s in pages.splitlines():
        if s.startswith("## Page "):
            page = owner = int(s.removeprefix("## Page "))
        elif m := re.fullmatch(
            r"\(the (beginning|end) of page (\d+), for the context\)", s
        ):
            owner = int(m[2])
            if abs(page - owner) != 1:
                raise ValueError("context address")
        elif not s.strip() and active:
            owner = page
            active = False
        elif m := v.ROW.fullmatch(s):
            active = True
            address = (owner, int(m[1]))
            if owner == page:
                if address in seen:
                    raise ValueError("duplicate primary row")
                seen.add(address)
            else:
                extra.add(address)
            by_section[page].extend(
                (owner, a.signs(f)) for f in v.MATH.findall(m[2]) if v.shown(f)
            )
    if seen & extra or len(by_section) != expected:
        raise ValueError("page inventory changed")
    for page, items in by_section.items():
        seq = [f for _, f in items]
        for i, (owner, key) in enumerate(items):
            if owner == page and (bare(key) or application(key)):
                yield page, key, seq[:i], seq[i + 1 :]


def tally(group, seed, key, options):
    group["n"] += 1
    group["single_answer"] += int(bare(seed))
    group["start_correct"] += int(seed == key)
    for name in ("before", "after", "both", "cautious"):
        new = options.get(name, seed)
        group[name + "_moves"] += int(new != seed)
        group[name + "_correct"] += int(new == key)
        group[name + "_gain"] += int(new == key and seed != key)
        group[name + "_loss"] += int(new != key and seed == key)


def analyze():
    a.verify(a.H91)
    pages = (a.H91 / "pages.md").read_text()
    views = v.views(pages)
    answers = a.ma.read_answers(a.H91 / "opus/answers.tsv")
    choices = {}
    for i, x in views.items():
        seed = a.ma.kind_of(answers[i][0])[1]
        choices[i] = (
            seed,
            offer(seed, tuple(map(a.signs, x.left)), tuple(map(a.signs, x.right))),
        )
    trial = defaultdict(Counter)
    spread = defaultdict(Counter)
    for page, key, left, right in visible_trials(pages):
        seed = key[:1]
        options = offer(seed, left, right)
        kind = "bare" if bare(key) else "application"
        tally(trial[kind], seed, key, options)
        tally(spread[page], seed, key, options)
    trial["pages"] = dict(n=len(spread))
    for method in ["before", "after", "both", "cautious"]:
        for suffix in ("gain", "loss"):
            trial["pages"][method + "_" + suffix] = sum(
                x[method + "_" + suffix] > 0 for x in spread.values()
            )
    with (a.H91 / "places.tsv").open() as file:
        for x in csv.DictReader(file, delimiter="\t"):
            if x["kind"] == "formula taken out":
                i = int(x["number"])
                seed, offers = choices[i]
                tally(trial["controls"], seed, a.lm.norm(x["key"]), offers)
    real = Counter(n=0)
    for m in a.load(a.H91)["marks"]:
        seed, offers = choices[m["id"]]
        real.update(n=1, single_answer=int(bare(seed)))
        ink = (
            a.signs(next(iter(m["answers"].values()))["answer"])
            if m["blind"] == "printed as doubtful"
            else None
        )
        for name in ("before", "after", "both", "cautious"):
            real[name + "_moves"] += int(name in offers)
            real[name + "_new_agreement"] += int(name in offers and offers[name] == ink)
            real[name + "_lost_agreement"] += int(name in offers and seed == ink)
    return dict(trial, asked=real)


if __name__ == "__main__":
    print(json.dumps(analyze(), sort_keys=True, indent=2))
