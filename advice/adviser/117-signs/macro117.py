"""Exploratory check of grouped Fraktur in the 1927 candidate pairs and displays."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import focus117 as f

s, q = f.s, f.q
p = q.p
GROUP = re.compile(r"(?<!\\)\\mathfrak\s*\{((?:\s*[a-zA-Z]){2,}\s*)\}")
WORDS = re.compile(r"\\[A-Za-z]+|\\.|[^\s]")


def expand(text):
    """Only flat Fraktur arguments consisting of two or more literal letters."""
    return GROUP.sub(
        lambda m: " ".join("\\mathfrak{" + z + "}" for z in m[1] if z.isalpha()), text
    )


def independent(text):
    """Lex whole TeX commands first and inject normalized sign names directly."""
    tokens = WORDS.findall(text)
    out = []
    i = 0
    while i < len(tokens):
        if tokens[i : i + 2] == [r"\mathfrak", "{"]:
            j = i + 2
            while j < len(tokens) and re.fullmatch("[a-zA-Z]", tokens[j]):
                j += 1
            if j >= i + 4 and tokens[j : j + 1] == ["}"]:
                out.extend("FR" + v for v in tokens[i + 2 : j])
                i = j + 1
                continue
        out.append(tokens[i])
        i += 1
    return p.fnorm(" ".join(out))


def repair(text):
    expanded = expand(text)
    if expanded != text and p.fnorm(expanded) != independent(text):
        raise ValueError("two group expansions disagree")
    return expanded


def printed_kind(a, b):
    x, y = s.j.fprinted(a), s.j.fprinted(b)
    if x == y:
        return "same"
    if q.fit(x, y) == 0:
        return "ends"
    return s.j.differ_in(a, b)[0]


def tally(rows):
    return dict(
        places=len(rows),
        leaves=len({r["pg"] for r in rows}),
        ordinary_one_edit=sum(r["ordinary"] == 1 for r in rows),
        free_end_one_edit=sum(r["free"] == 1 for r in rows),
        argument=Counter(r["argument"] for r in rows),
        nearest_original=Counter(r["nearest"] for r in rows),
        nearest_expanded=Counter(r["updated"] for r in rows),
        runs_original=Counter(r["run"] for r in rows),
        runs_expanded=Counter(r["updated_run"] for r in rows),
        lengths=Counter(r["length"] for r in rows),
        focus=Counter(r["focus"] for r in rows),
    )


def transfer(new):
    source = (q.h.H93 / "pages.md").read_text()
    before = q.pages93()
    after = q.h.adapt(expand(source))
    changes = Counter(groups=len(GROUP.findall(source)))
    for x, y in zip(before, after, strict=True):
        if x.page != y.page or x.gaps != y.gaps:
            raise ValueError("H93 layout changed")
        changes["contexts"] += sum(
            a != b for a, b in zip(x.context, y.context, strict=True)
        )
        changes["pairs"] += sum(x.pairs[k] != y.pairs[k] for k in x.pairs)
    earlier = s.join93(s.frozen(new)["H93"])
    replacement = {r["number"]: r for r in q.predict(after)}
    nearest = {r["number"]: r for r in p.predict(1, after)}
    for r in earlier:
        k = r["old"]["number"]
        changes["run_changes_on_scored"] += int(
            r["new"]["both"] != replacement[k]["both"]
        )
        changes["nearest_changes_on_scored"] += int(
            r["old"]["both"][1] != nearest[k]["both"][1]
        )
        r.update(old=nearest[k], new=replacement[k])
    return dict(
        counts=changes,
        updated={
            g: {
                rule: s.count([r for r in earlier if r["kind"] == g], rule)
                for rule in ("nearest", "run")
            }
            for g in ("readers", "made")
        },
    )


def report(old, new):
    signs, _ = s.join92(old, s.frozen(new)["H92"])
    chosen = {t["old"]["number"]: t for t in signs}
    result = Counter()
    display = {}
    for n in (1, 2):
        source = (p.H92 / f"opus_{n}/pages.md").read_text()
        for orig, page in zip(p.parse(source), p.parse(expand(source)), strict=True):
            if orig.gaps != page.gaps or orig.page != page.page:
                raise ValueError("changed gap or page")
            result["context_formulas_changed"] += sum(
                x != y for x, y in zip(orig.context, page.context, strict=True)
            )
            for k, pair in page.pairs.items():
                display[k] = (pair, page.context)
                result["display_pairs_changed"] += int(orig.pairs[k] != pair)
    checked = []
    bodies = set()
    locations = set()
    for r in s.j.joined(old):
        k = r["id"]
        raw = (r["first"], r["second"])
        clean = tuple(map(repair, raw))
        result["post_brace_pairs"] += 1
        result["changed_raw_pairs"] += int(raw != clean)
        result["changed_kind"] += int(s.j.differ_in(*clean)[0] != r["kind"])
        if k not in chosen:
            continue
        t = chosen[k]
        pair, context = display[k]
        a, b = map(lambda txt: tuple(p.fnorm(txt)), clean)
        if (a, b) != (pair if t["target"] == "A" else pair[::-1]):
            raise ValueError("display and archived readings disagree")
        kind = s.j.differ_in(*clean)[0]
        alt = printed_kind(*clean)
        if kind == "style":
            bodies.update("".join(body.split()) for body in GROUP.findall(raw[0]))
            locations.add((r["pg"], r["row"]))
            if len(a) < 4 or len(a) != len(b):
                raise ValueError("unexpected new style pair")
            for x, y in zip(a, b, strict=True):
                if x != y:
                    if x != "FR" + y or len(y) != 1:
                        raise ValueError("unexpected direction")
                    result[
                        "capital_contrasts" if y.isupper() else "lowercase_contrasts"
                    ] += 1
        if raw != clean:
            result["changed_long_signs"] += 1
            result["group_count"] += sum(len(GROUP.findall(z)) for z in raw)
            result["spurious_prefixes"] += sum(
                tuple(tokens[i : i + 3]) == ("FRa", "k", "{")
                for tokens in map(p.fnorm, raw)
                for i in range(len(tokens))
            )
        nearest = p.decide(pair, context)[1]
        vote = q.vote(
            [q.distinctive(q.trim(pair, c)) for c in q.cuts(*pair)], q.index(context)
        )

        def side(ans, target=t["target"]):
            return s.j.side(ans, target)

        checked.append(
            dict(
                pg=r["pg"],
                kind=kind,
                printed=alt,
                argument=t["argument"],
                ordinary=p.dist(a, b),
                free=q.fit(a, b),
                length="equal"
                if len(a) == len(b)
                else "first_longer"
                if len(a) > len(b)
                else "second_longer",
                nearest=side(t["old"]["both"][1]),
                updated=side(nearest),
                run=side(t["new"]["both"]),
                updated_run=side(vote),
                focus=f.focus(a, b),
            )
        )
    return dict(
        audit=result,
        reclassified_rows=len(locations),
        distinct_group_bodies=len(bodies),
        h93=transfer(new),
        after_group_expansion={
            k: tally([r for r in checked if r["kind"] == k])
            for k in sorted({r["kind"] for r in checked})
        },
        using_printed_containment=Counter(r["printed"] for r in checked),
        nearest_changed=sum(r["nearest"] != r["updated"] for r in checked),
        runs_changed=sum(r["run"] != r["updated_run"] for r in checked),
    )


if __name__ == "__main__":
    first, second = map(Path, sys.argv[1:])
    print(
        json.dumps(
            report(first.read_bytes(), second.read_bytes()), sort_keys=True, indent=2
        )
    )
