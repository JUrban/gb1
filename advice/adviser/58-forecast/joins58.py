"""Find a candidate's added indices already present in a neighbouring physical row.

Post hoc review for 39.17 and 59.09. Generate possible links, never edit either row.
"""

import json
from collections import defaultdict

from forecast58 import candidates, gap, page, sym


def sites(old, new, source):
    """Enumerate every insertion map for all the source fragments, in order.

    The only permitted operations are copying a token or consuming a whole
    superscript/subscript with the next source fragment as its argument.
    """
    if not old or not source or any(not piece for piece in source):
        return

    def walk(i, j, k, links):
        if k == len(source):
            if old[i:] == new[j:]:
                yield links
            return
        if j >= len(new):
            return
        if i < len(old) and old[i] == new[j]:
            yield from walk(i + 1, j + 1, k, links)
        if not i or new[j] not in ("_", "^"):
            return
        arg = source[k]
        if len(arg) > 1:
            arg = ("{", *arg, "}")
        end = j + 1 + len(arg)
        if new[j + 1 : end] == arg:
            yield from walk(i, end, k + 1, [*links, (j, new[j])])

    yield from walk(0, 0, 0, [])


def report():
    total = 0
    unique = 0
    pairs = 0
    links = []
    for (p, r, t), occ, (first, b, c) in candidates():
        total += 1
        if len(occ) != 1:
            continue
        unique += 1
        versions = defaultdict(list)
        for label, v in (("second", b), ("third", c)):
            if v and sym(v) != sym(first):
                versions[sym(v)].append(label)
        pairs += len(versions)
        for s in (r - 2, r - 1, r + 1, r + 2):
            fragment = gap(p)["rows"].get(f"{s:02}", {})
            if not fragment.get("formulas_only"):
                continue
            between = (s + r) // 2
            if abs(s - r) == 2 and (
                page(p).get(between) != ["$=$"]
                or not gap(p)["rows"].get(f"{between:02}", {}).get("formulas_only")
            ):
                continue
            parts = list(map(sym, page(p)[s]))
            for new, labels in versions.items():
                borrowed = s == r - 2 and new[:1] == ("=",) and sym(first)[:1] != ("=",)
                for mapping in sites(sym(first), new[int(borrowed) :], parts):
                    links.append(
                        {
                            "page": p,
                            "row": r,
                            "occurrence": occ[0],
                            "entry": t,
                            "from_row": s,
                            "also_copies_equals_from": between if borrowed else None,
                            "versions": labels,
                            "offsets_after_optional_equals": mapping,
                        }
                    )
    return {
        "listed": total,
        "located": unique,
        "distinct_alternatives_by_place": pairs,
        "links": links,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
