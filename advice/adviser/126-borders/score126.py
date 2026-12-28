"""Replay H100 border decisions. Compare neighboring text before inserting anything."""

import argparse
import csv
import difflib
import json
import re
import subprocess
from collections import Counter

import bands126 as b

# isort: split
# bands126 has added the project sources to sys.path.
from formulas import fnorm

BASE = "3e14d01bf938f7d78c0ca99e6a2691b611063961"  # after H103
ROW = re.compile(r"\s*(\+?)l(\d+):\s*(.*)")
UNIT = re.compile(r"\$[^$]+\$|⟨…⟩|\b[A-Za-z]\)|\S+")
GAP = "⟨…⟩"


def tsv(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def context(ns):
    """Only the packet lines with these holes. Keep the immediate preceding
    numbered row for a possible continuation, never cross a page break."""
    found = {}
    for f in b.H100.glob("opus_?/pages.md"):
        prev = None
        for line in f.read_text().splitlines():
            m = ROW.fullmatch(line)
            if m and not m[1]:
                for number in re.findall("⟦([0-9]+)⟧", m[3]):
                    n = int(number)
                    if n not in ns:
                        continue
                    left, right = m[3].split(f"⟦{n}⟧")
                    above = ""
                    if prev and not prev[1] and int(prev[2]) + 1 == int(m[2]):
                        above = prev[3]
                    if n in found:
                        raise ValueError("nonunique packet row")
                    found[n] = (int(m[2]), above, left, right)
            prev = m
    if set(found) != set(ns):
        raise ValueError("missing packet row")
    return found


def units(text):
    # Remove the packet's editorial uncertainty wrappers only.
    return UNIT.findall(re.sub(r"\[([^\[\]]+?)\s*\?\]", r"\1", text))


def plain_ink(unit):
    """Ignore a line drawn under a whole expression for overlap only."""
    while match := re.fullmatch(r"\$\\underline\{([^$]+)\}\$", unit):
        unit = f"${match[1]}$"
    return tuple(fnorm(unit))


def cover(run, side, above, left, right):
    """Match a *whole* new run at the insertion edge, up to two complete
    neighboring expressions or one item label. At most one unknown token.
    Crossing upward is allowed only at the start of a row. A hit means review."""
    seq = units(left if side == "left" else right)
    across = side == "left" and not seq
    if across:
        seq = units(above)
    if side == "left":
        seq.reverse()
    seen = ()
    gap = False
    for unit in seq:
        if unit == GAP and not gap:
            gap = True
            continue
        if re.fullmatch(r"[A-Za-z]\)", unit):
            return "label" if not seen and plain_ink(unit) == tuple(run) else None
        if not unit.startswith("$") or len(seen) >= 2:
            break
        seen = (unit,) + seen if side == "left" else seen + (unit,)
        if sum((plain_ink(t) for t in seen), ()) == tuple(run):
            return ("above" if across else "same row") + (" with gap" if gap else "")
    return None


def immediate(run, side, left, right):
    """H100 adjacent-token check on these packet lines (no adjacent deletions)."""
    seq = units(left if side == "left" else right)
    if not seq:
        return "edge"
    unit = seq[-1] if side == "left" else seq[0]
    if not unit.startswith("$"):
        return "unread" if unit == GAP else "word"
    other = fnorm(unit)
    match = difflib.SequenceMatcher(
        None, run, other, autojunk=False
    ).find_longest_match()
    return "same formula" if 2 * match.size >= len(run) else "formula"


def inspect(x, ctx):
    """Here every longer second typing adds at one end only."""
    row, above, left, right = ctx
    if row != x["row"]:
        raise ValueError("packet location changed")
    a, z = fnorm(x["first"]), fnorm(x["second"])
    if len(a) >= len(z):
        return []
    if z[: len(a)] == a:
        side, run = "right", z[len(a) :]
    elif z[-len(a) :] == a:
        side, run = "left", z[: -len(a)]
    else:
        raise ValueError("expected an extension on one side")
    return [
        {
            "side": side,
            "signs": len(run),
            "adjacent": immediate(run, side, left, right),
            "whole": cover(run, side, above, left, right),
        }
    ]


def edition(rev, name):
    path = "edition/ms1927/" + name
    if rev == "worktree":
        return (b.ROOT / path).read_text()
    return subprocess.check_output(
        ["git", "show", f"{rev}:{path}"], cwd=b.ROOT, text=True
    )


def count_prints(rev, changes):
    # Check the literal long candidate and the surviving neighbor together.
    # Pin the observed rendering including uncertainty marks. If formatting
    # changes, zero occurrences alone do not prove the problem is fixed.
    text = edition(rev, "text.md")
    checks = {}
    for n, x in changes.items():
        p = x["page"]
        short, long = x["first"], x["second"]
        if not long.startswith("$") or not long.endswith("$"):
            raise ValueError("unexpected typography")
        if n == 12:
            prefix = short[:-1] + ", "
            if not long.startswith(prefix):
                raise ValueError("unexpected first implication")
            neighbor = "$" + long[len(prefix) :]
            double = f"[{long}?] {GAP} [{neighbor}?]"
        elif n == 19:
            label = long[1:].removesuffix(short[1:]).strip()
            if label != "a)":
                raise ValueError("unexpected list marker")
            double = f"{label} [{long}?]"
        else:
            raise ValueError(f"check new change {n}")
        page = edition(rev, f"p{p:03}.md").split("## Running German text", 1)[-1]
        section = text.split(f"[page image {p}](p{p:03}.md)", 1)[1].split("\n## ", 1)[0]
        checks[str(n)] = {"page": page.count(double), "running": section.count(double)}
    return checks


def result(rev=BASE):
    ids = {n: (p, leaf, row) for n, p, leaf, row in b.locations()}
    obs = tsv(b.HERE / "observations.tsv")
    votes = tsv(b.HERE / "votes.tsv")
    if any([int(r["n"]) for r in t] != list(ids) for t in (obs, votes)):
        raise ValueError("unpaired records")
    places = {
        int(r["number"]): r
        for r in tsv(b.H100 / "places.tsv")
        if int(r["number"]) in ids
    }
    asked = {
        x["id"]: x
        for x in json.loads((b.H100 / "outcome.json").read_text())["places"]
        if x["id"] in ids
    }
    confirm = {
        x["name"]: x
        for x in json.loads(
            (b.H100.parent / "arbiter_ink_h103/confirm.json").read_text()
        )["places"]
    }
    ctx = context(asked)
    controls, real, changes = [], [], {}
    for v in votes:
        n = int(v["n"])
        t = places[n]
        lengths = [len(fnorm(t[k])) for k in "AB"]
        if lengths[0] == lengths[1] or v["longer"] != (
            "A" if lengths[0] > lengths[1] else "B"
        ):
            raise ValueError(f"check orientation {n}")
        if n not in asked:
            truth = t["true (controls)"]
            if truth not in ("A", "B"):
                raise ValueError("not an end control")
            key = "long" if truth == v["longer"] else "short"
            controls.append(
                {
                    "n": n,
                    "key": key,
                    "vote": v["one_formula"],
                    "right": key == v["one_formula"],
                }
            )
            continue
        x = asked[n]
        if (x["page"], x["pg"], x["row"]) != ids[n] or t["kind"] != "asked: " + x[
            "name"
        ]:
            raise ValueError("join failed")
        for side, raw in zip(
            x["first_is"] + ("B" if x["first_is"] == "A" else "A"), ("first", "second")
        ):
            if fnorm(t[side]) != fnorm(x[raw]):
                raise ValueError("candidate mismatch")
        a = x["argument"]["opus"]["answer"]
        choice = ("long" if a == v["longer"] else "short") if a in ("A", "B") else a
        conf = confirm.get(x["name"])
        if conf and conf["earlier"] != ("first" if a == x["first_is"] else "second"):
            raise ValueError("H103 join failed")
        if x["decision"].startswith("second"):
            changes[n] = x
        real.append(
            {
                "n": n,
                "ink": v["extra_ink"],
                "role": v["role"],
                "vote": v["one_formula"],
                "h100": choice,
                "action": x["decision"],
                "h103": conf["status"] if conf else None,
                "extensions": inspect(x, ctx[n]),
            }
        )
    return {
        "controls": controls,
        "real": real,
        "totals": {
            key: dict(Counter(r[key] for r in real))
            for key in ("ink", "vote", "h100", "action")
        },
        "edition": rev,
        "double_prints": count_prints(rev, changes),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--worktree",
        action="store_true",
        help="scan current rendering instead of the H103 commit",
    )
    print(
        json.dumps(
            result("worktree" if ap.parse_args().worktree else BASE),
            indent=2,
            sort_keys=True,
        )
    )
