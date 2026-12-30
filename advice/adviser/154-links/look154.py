"""Exploratory test. Can one line borrowed from another figure repair a proof?"""

from collections import Counter, defaultdict

from layout154 import blocks, f, material


def sources(b, key, photos, scope):
    """Exclude the whole target panel, including all its skipped lines."""
    if scope not in ("past", "both", "other_photo"):
        raise ValueError(scope)
    for (p, n), s in sorted(key.items()):
        if p == b.page and b.upper[0] <= n <= b.result:
            continue
        if scope == "past" and (p, n) >= (b.page, b.upper[0]):
            continue
        if scope == "other_photo" and photos[p] == photos[b.page]:
            continue
        yield (p, n), s


def check(suppliers, lower, result):
    """Keep all literal links. Concurrent substitution, merging duplicates."""
    left = lower[:-1]
    if len(set(left)) != len(left):
        raise ValueError("repeated term on last premise")
    used = {}
    for s in suppliers:
        if s[-1] in left:
            if s[-1] in used:
                raise ValueError("ambiguous suppliers")
            used[s[-1]] = s[:-1]
    antecedent = set().union(*(used.get(letter, letter) for letter in left))
    valid = bool(used) and lower[-1] == result[-1] and antecedent == set(result[:-1])
    return valid, set(left) - used.keys()


def repairs(suppliers, lower, result, donors):
    valid, free = check(suppliers, lower, result)
    compatible = defaultdict(list)
    fixed = {}
    for addr, s in donors:
        if s[-1] in free:
            compatible[s].append(addr)
    for s, addresses in compatible.items():
        if check([*suppliers, s], lower, result)[0]:
            fixed[s] = addresses
    return valid, compatible, fixed


def parallels(b, panels, key, remaining, agree):
    """Same major premise/result. Optionally require all surviving linked minors."""
    lower, result = key[b.page, b.lower], key[b.page, b.result]
    known = {s for s in remaining if s[-1] in lower[:-1]}
    for d in panels:
        if d.page == b.page and max(d.upper[0], b.upper[0]) <= min(d.result, b.result):
            continue
        if (key[d.page, d.lower], key[d.page, d.result]) != (lower, result):
            continue
        rows = {(d.page, n): key[d.page, n] for n in d.upper}
        if not agree or known.issubset(rows.values()):
            yield from rows.items()


def tasks(scope):
    layout, occupied, key = material()
    photos = f.pages()
    panels = list(blocks(layout, occupied))
    for b in panels:
        panel = [key[b.page, n] for n in b.upper]
        lower, result = key[b.page, b.lower], key[b.page, b.result]

        def attempt(remaining, b=b, lower=lower, result=result):
            if scope in ("same", "agree"):
                donors = parallels(b, panels, key, remaining, scope == "agree")
            else:
                donors = sources(b, key, photos, scope)
            return repairs(remaining, lower, result, donors)

        if b.address == "33.06":
            # Known from the row note, used only for evaluation.
            yield b.address, 2, "natural", "abu", attempt(panel)
            continue
        if not check(panel, lower, result)[0]:
            raise ValueError("expected an intact figure")
        for i, n in enumerate(b.upper):
            remaining = panel[:i] + panel[i + 1 :]
            target = panel[i]
            group = "link" if target[-1] in lower[:-1] else "decoy"
            yield b.address, n, group, target, attempt(remaining)


def run(scope):
    counts = defaultdict(Counter)
    trivial = Counter()
    for a, n, group, target, (valid, raw, fixed) in tasks(scope):
        if group == "link":
            trivial[target[-1] in target[:-1], valid] += 1
        if group == "natural":
            print(
                scope, a, "valid", valid, "donor types", sorted(raw), "solutions", fixed
            )
        if scope == "both" or (scope in ("same", "agree") and not valid and fixed):
            print(
                a,
                n,
                group,
                target,
                "passes" if valid else "fails",
                len(raw),
                sorted(fixed),
            )
        for method, proposals in (("end", raw), ("proof", fixed)):
            c = counts[group, method]
            c["total"] += 1
            c["valid"] += valid
            c["available"] += target in raw
            if valid:
                continue
            c["present"] += target in proposals
            if not proposals:
                c["empty"] += 1
            elif len(proposals) > 1:
                c["many"] += 1
            elif target in proposals:
                c["correct"] += 1
            else:
                c["wrong"] += 1
    fields = [
        "total",
        "valid",
        "available",
        "present",
        "empty",
        "many",
        "correct",
        "wrong",
    ]
    print("(trivial, passes) for linked deletions", dict(trivial))
    print("scope group method", *fields)
    for (group, method), c in sorted(counts.items()):
        print(scope, group, method, *(c[k] for k in fields))


if __name__ == "__main__":
    for scope in ("past", "both", "other_photo", "same", "agree"):
        run(scope)
