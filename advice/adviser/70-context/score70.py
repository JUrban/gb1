"""Score predictions fixed before joining references. No changes to the manuscript."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import zip_longest

from panel70 import HERE, fingerprint, load, make, masked, singles


def distance(a, b):
    costs = list(range(len(b) + 1))
    for i, word in enumerate(a, 1):
        prev, costs = costs, [i]
        for j, other in enumerate(b, 1):
            costs.append(
                min(prev[j] + 1, costs[j - 1] + 1, prev[j - 1] + (word != other))
            )
    return costs[-1]


def parse(path, width, roots):
    out = []
    for i, (line, root) in enumerate(
        zip_longest(path.read_text().splitlines(), roots), 1
    ):
        if not line or not root:
            raise ValueError("missing or extra predictions")
        n, *words = line.split()
        if n != str(i) or len(words) != width:
            raise ValueError("order or width")
        guesses = []
        for raw in words:
            w = raw.removesuffix("!")
            if not (
                w.isalpha() and w.startswith(root) and w == w.lower() and len(w) >= 3
            ):
                raise ValueError(f"illegal guess on prompt {i}")
            guesses.append((w, raw != w))
        out.append(guesses)
    return out


def read():
    cards, lines = make()
    if fingerprint(cards, lines) != json.loads((HERE / "prompts.json").read_text()):
        raise ValueError("changed reader prompts")
    roots = [lines[c.key].final[c.index][:2] for c in cards]
    solo = parse(HERE / "row.txt", 1, roots)
    paired = parse(HERE / "pair.txt", 2, roots)
    for c, [isolated], ab in zip(cards, solo, paired, strict=True):
        early, late = ab[::-1] if c.reverse else ab
        yield c, {"solo": isolated, "text": early, "image": late}


def randomization(margins):
    """Two-sided tail from all independent sign flips on nonzero page differences."""
    value = abs(sum(margins))
    hist = Counter({0: 1})
    for d in margins:
        if d:
            nxt = Counter()
            for k, m in hist.items():
                nxt[k + d] += m
                nxt[k - d] += m
            hist = nxt
    return str(
        Fraction(sum(m for k, m in hist.items() if abs(k) >= value), sum(hist.values()))
    )


def page_report(margins):
    values = list(margins.values())
    return {
        "net": sum(values),
        "plus": sum(v > 0 for v in values),
        "minus": sum(v < 0 for v in values),
        "tied": values.count(0),
        "omit_one": [sum(values) - max(values), sum(values) - min(values)],
        "p_sign_flip": randomization(values),
    }


def alignment(c, lines, ref):
    a = lines[c.key].final
    j = singles(a, ref).get(c.index)
    if j is not None and ref[j].isalpha():
        return ref[j]
    return None


def replay():
    guesses = list(read())
    _, lines = make()
    shown = masked(lines, [c for c, _ in guesses])
    rows, refs = load()
    by = {r.address: r for r in rows}
    for c, g in guesses:
        r = by[c.key]
        a = r.final
        ref = refs[c.key]
        key = alignment(c, lines, ref)
        word = a[c.index]
        q = shown[c.neighbor]
        groups = [
            "all",
            f"fold_{r.fold}",
            "previous" if c.direction < 0 else "following",
            "neighbor_scored" if q.scored else "neighbor_unscored",
        ]
        j = singles(a, r.first).get(c.index)
        if j is not None and r.first[j] == word:
            groups.append("inherited")
        if key and key.startswith(word[:2]) and len(key) >= 3:
            groups.append("cue_compatible")
        if key and key not in q.text + q.final:
            groups.append("no_visible_copy")
        old = distance(a, ref)

        def cost(w, a=a, c=c, ref=ref):
            return distance(a[: c.index] + (w,) + a[c.index + 1 :], ref)

        d = Counter(
            n=1,
            usable=int(key is not None),
            existing=int(word == key),
            edits=old,
            tokens=len(ref),
            exact_rows=int(not old),
            hidden_neighbor=int(q.text == q.final),
        )
        equal = g["text"][0] == g["image"][0]
        d["changed_guess"] = int(not equal)
        for name, (w, strong) in g.items():
            d[name + "_correct"] = int(w == key)
            d[name + "_strong"] = int(strong)
            d[name + "_strong_right"] = int(strong and w == key)
            delta = cost(w) - old
            for suffix, act in [
                ("_always", True),
                ("_confident", strong),
                ("_contrast", strong and not equal),
            ]:
                if name == "solo" and suffix == "_contrast":
                    continue
                prefix = name + suffix
                d[prefix + "_change"] = int(act and w != word)
                d[prefix + "_help"] = int(act and delta < 0)
                d[prefix + "_harm"] = int(act and delta > 0)
                d[prefix + "_spoiled"] = int(act and delta > 0 and old == 0)
        for left, right in [("solo", "text"), ("solo", "image"), ("text", "image")]:
            label = left + "_to_" + right
            diff = d[right + "_correct"] - d[left + "_correct"]
            d[label + "_gain"] = int(diff > 0)
            d[label + "_loss"] = int(diff < 0)
        yield c, g, word, key, groups, d


def report():
    out = defaultdict(Counter)
    pages = defaultdict(Counter)
    for c, g, word, key, groups, d in replay():
        for name in groups:
            out[name].update(d)
        if key:
            for l, r in [("solo", "image"), ("text", "image"), ("existing", "image")]:
                base = d[l + "_correct"] if l != "existing" else d[l]
                pages[l + "_to_" + r][c.key[1]] += d[r + "_correct"] - base
    keep = sorted(
        k
        for k in out["all"]
        if "_always_" not in k and "_confident_" not in k and "_contrast_" not in k
    )
    return {
        "panel": {name: {k: counts[k] for k in keep} for name, counts in out.items()},
        "substitution": {k: v for k, v in out["all"].items() if k not in keep},
        "pages": {name: page_report(t) for name, t in pages.items()},
    }


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=2, sort_keys=True))
