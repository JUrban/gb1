"""Aggregate the exploratory lettering choices after both passes have been frozen."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import letter111 as letters_only
import score111 as s

FROZEN = "f0e005d84854fee1cebf5b12b98caed39d4121846f9c1962bca87f0d7e36f921"


def panel(items, by_id):
    votes = [{**t, **by_id[t["number"]]} for t in items]
    out = s.panel(items, "collator")
    out["aligned"] = sum(t["aligned"] for t in votes)
    for i, key in enumerate(("letter", "unanimous", "pooled")):
        out[key] = {
            name: s.triple(votes, "collator", i, name)
            for name in ("earlier", "later", "both", "excluded", "distant")
        }
    return out


def fraktur(pair):
    """Only if every differing sign changes in the same direction between Latin and Fraktur."""
    tags = {(x[:-1], y[:-1]) for x, y in letters_only.alignment(pair)}
    if tags == {("FR", "")}:
        return "A"
    if tags == {("", "FR")}:
        return "B"
    return "-"


def diagnose(rows, by_id):
    """Post-hoc after pooling over scripts gave the opposite of all 26 decisions."""
    pages = s.p.H92
    sections = {
        k: page
        for i in (1, 2)
        for page in s.p.parse((pages / f"opus_{i}/pages.md").read_text())
        for k in page.pairs
    }
    aligned = []
    for row in rows:
        idx = row["number"]
        pair = sections[idx].pairs[idx]
        option = fraktur(pair)
        if option != "-":
            bases = {x[-1] for x, y in letters_only.alignment(pair)}
            aligned.append(dict(row, fraktur=option, bases=bases))
    real = [t for t in aligned if "collator" in t]
    controls = [t for t in aligned if "key" in t]
    if set(by_id) != {t["number"] for t in aligned}:
        raise ValueError("script-only group includes other changes")

    def summary(group):
        decided = [t for t in group if t["reader"] in ("A", "B")]

        def key(t):
            return t["key"] if "key" in t else t["collator"]

        return dict(
            n=len(group),
            pages=len({t["page"] for t in group}),
            target_fraktur=sum(t["fraktur"] == key(t) for t in group),
            decided=len(decided),
            reader_fraktur=sum(t["fraktur"] == t["reader"] for t in decided),
            reader_latin=sum(t["fraktur"] != t["reader"] for t in decided),
            agrees_with_target=sum(t["reader"] == key(t) for t in decided),
            by_page=sorted(Counter(t["page"] for t in decided).values(), reverse=True),
        )

    def available(item):
        # Potential visible references to any of the disputed base letters.
        seen = {token for seq in sections[item["number"]].context for token in seq}
        fr = any("FR" + c in seen for c in item["bases"])
        plain = bool(seen & item["bases"])
        return ("none", "latin", "fraktur", "both")[2 * int(fr) + int(plain)]

    def common(u, v):
        return u["page"] == v["page"] and bool(u["bases"] & v["bases"])

    return dict(
        visible_decided=Counter(
            available(t) for t in real if t["reader"] in ("A", "B")
        ),
        visible_long_decided=Counter(
            available(t)
            for t in real
            if t["kind"] == "long" and t["reader"] in ("A", "B")
        ),
        real=summary(real),
        controls=summary(controls),
        made=summary([t for t in controls if t["kind"] == "near"]),
        third=summary([t for t in controls if t["kind"] == "third"]),
        broken=sum(t["broken"] for t in controls),
        controls_on_real_pages=sum(
            any(u["page"] == v["page"] for v in real) for u in controls
        ),
        controls_same_page_letter=sum(
            any(common(u, v) for v in real) for u in controls
        ),
        controls_opposite_same_page_letter=sum(
            any(
                common(u, v)
                and (u["key"] == u["fraktur"]) != (v["collator"] == v["fraktur"])
                for v in real
            )
            for u in controls
        ),
    )


def audit(predictions, letters):
    if sha256(letters).hexdigest() != FROZEN:
        raise ValueError("letter votes differ from frozen file")
    by_id = {t["number"]: t for t in json.loads(letters)}
    rows = list(s.join(predictions))
    real = [t for t in rows if "collator" in t]
    group = [t for t in real if t["number"] in by_id]
    others = [t for t in real if t["number"] not in by_id and t["reader"] in ("A", "B")]
    return dict(
        posthoc=diagnose(rows, by_id),
        all=panel(group, by_id),
        long=panel([t for t in group if t["kind"] == "long"], by_id),
        decided=panel([t for t in group if t["reader"] in ("A", "B")], by_id),
        open=panel([t for t in group if t["reader"] == "either"], by_id),
        remaining_decisions=s.panel(others, "reader", True),
    )


if __name__ == "__main__":
    print(
        json.dumps(
            audit(Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_bytes()),
            sort_keys=True,
            indent=2,
        )
    )
