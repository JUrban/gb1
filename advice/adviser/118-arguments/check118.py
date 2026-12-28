"""Post-hoc coverage checks and the two ways of applying the substitution on 94."""

import json
import re
from collections import Counter

from predict118 import LOWER, Item, decisions, sample, slots, src
from score118 import key, score


def is_name(t, k=0):
    """Conservative exclusion of the w of Zw and similar strings."""
    i = t.args[k].pos
    return t.seq[i - 1] != "(" and t.seq[i + 1 : i + 2] == ("(",)


def changes(a, b):
    """Exactly one different Latin lowercase argument. All other signs fixed."""
    if len(a) != len(b) or slots(a) != slots(b):
        return None
    idx = [i for i in range(len(a)) if a[i] != b[i]]
    if len(idx) != 1:
        return None
    return next((k for k, s in enumerate(slots(a)) if s.pos == idx[0]), None)


def extra(book):
    files = src.files27() if book == "27" else src.files29()
    skip = {
        (r["pg"], r["row"])
        for r in json.loads((src.p.H92 / "outcome.json").read_bytes())["places"]
    }
    lower = []
    differences = Counter(
        paired=0,
        unequal=0,
        single_slot=0,
        first=0,
        left_vote=0,
        two_vote=0,
        would_choose=0,
    )
    for leaf, (one, two) in sorted(files.items()):
        a, b = src.edits(one), src.edits(two)
        for row, word in sorted(a.keys() & b.keys()):
            if (leaf, row) in skip or len(a[row, word]) != 1 or len(b[row, word]) != 1:
                continue
            ((x, c),), ((y, d),) = a[row, word], b[row, word]
            if min(c, d) < 60 or not src.usable(x) or not src.usable(y):
                continue
            f, g = tuple(src.fnorm(x)), tuple(src.fnorm(y))
            if len(src.plain_letters(f)) != len(f) or len(src.plain_letters(g)) != len(
                g
            ):
                continue
            differences["paired"] += 1
            item = Item(leaf, row, word, f, slots(f))
            if f == g:
                if item.args and min(c, d) < 80:
                    lower.append(item)
                continue
            differences["unequal"] += 1
            k = changes(f, g)
            if k is not None and not is_name(item, k):
                differences["single_slot"] += 1
                if not k:
                    differences["first"] += 1
                    answers = decisions(item)
                    differences["left_vote"] += int(bool(answers["left_mode"]))
                    differences["two_vote"] += int(bool(answers["two"]))
                    differences["would_choose"] += int(
                        bool(answers["left_mode"] or answers["two"])
                    )
    return lower, differences


def evaluated(items):
    rows = [(t, decisions(t)) for t in items]
    extra = [t for t, d in rows if d["two"] and not d["left_mode"]]
    return {
        "n": len(rows),
        "left": score((key(t), d["left_mode"]) for t, d in rows),
        "two": score((key(t), d["two"]) for t, d in rows),
        "left_then_two": score((key(t), d["left_mode"] or d["two"]) for t, d in rows),
        "extra": score((key(t), d["two"]) for t, d in rows if not d["left_mode"]),
        "extra_photos": len({t.photo for t in extra}),
        "extra_keys": len({key(t) for t in extra}),
        "extra_bare": sum(t.seq[t.args[0].pos - 1] != "(" for t in extra),
        "conflicts": sum(
            bool(d["left_mode"] and d["two"] and d["left_mode"] != d["two"])
            for t, d in rows
        ),
        "right_only": score(
            (key(t), d["right_two"]) for t, d in rows if not d["left_mode"]
        ),
    }


def cohort(book):
    lower, pairs = extra(book)
    high = sample(book)
    if {t.address for t in high} & {t.address for t in lower}:
        raise ValueError("reused trial")
    results = {"differences_at_60_and_up_outside_H92": pairs}
    for kind, items in (("high", high), ("lower", lower)):
        clean = [t for t in items if not is_name(t)]
        results[kind] = {
            "all": evaluated(items),
            "filtered": evaluated(clean),
            "filtered_off_photo": evaluated(
                [t for t in clean if t.photo != "IMG_1141"]
            ),
        }
    return results


def substitute(template, rules, schematic):
    """Local check for the displayed unquantified chain only, not a TeX parser."""
    if any(t in ("E", "_", "^") for t in template):
        raise ValueError("out of scope")
    result = []
    i = 0
    while i < len(template):
        h = template[i]
        if h not in rules:
            result.append(h)
            i += 1
            continue
        param, body = rules[h]
        if i + 1 == len(template):
            raise ValueError("missing argument")
        x = template[i + 1]
        if not LOWER.fullmatch(x):
            raise ValueError("expected bare application")
        if h in schematic or x == param:
            result.extend(x if t == param else t for t in body)
        else:
            result.extend((h, x))
        i += 2
    return tuple(result)


def substitution():
    text = (src.p.H92 / "opus_2/pages.md").read_text()
    pages = {s.page: s for s in src.p.parse(text)}

    def line(n, k):
        section = text.split(f"## Page {n}\n")[1].split("## Page")[0]
        (row,) = re.findall(f"^    l{k:02d}: (.*)$", section, re.MULTILINE)
        return [tuple(src.fnorm(x)) for x in re.findall(r"\$[^$]+\$", row)]

    (template,) = line(94, 24)
    (expected,) = line(95, 1)
    head, change = line(94, 26)
    # Check the only grouping edit: remove the first arrow and outer parentheses.
    if (
        template[:2] != ("→", "(")
        or template[-1] != ")"
        or len(head) != 2
        or len(change) != 2
        or head[1] != change[1]
    ):
        raise ValueError("different chain")
    original = template[2:-1]
    if (
        original.count("B") != 2
        or original.count("A") != 1
        or any(v in ("(", ")") for v in original)
    ):
        raise ValueError("expected flat step")
    options = pages[94].pairs[90]

    def test(param, body, scheme):
        rules = {head[0]: (head[1], change), "B": (param, ("(", *body, ")"))}
        return substitute(original, rules, scheme) == expected

    h, other = options
    if (
        h[0] != "B"
        or changes(h, other) != 0
        or h[2:] != other[2:]
        or {h[1], other[1]} != {"b", "c"}
        or h[2:] != ("FRS", "c", "→", "FRT", "c")
    ):
        raise ValueError("candidate changed")
    return {
        mode: {
            param + "_" + body_var: test(
                param, tuple(body_var if v == "c" else v for v in h[2:]), scheme
            )
            for param in "bc"
            for body_var in "bc"
        }
        for mode, scheme in (
            ("literal", set()),
            ("schema_A_only", {"A"}),
            ("schema", {"A", "B"}),
        )
    }


if __name__ == "__main__":
    data = {book: cohort(book) for book in ("27", "29")}
    data["substitution"] = substitution()
    print(json.dumps(data, indent=2, sort_keys=True))
