"""Keep H34's component score. Count which claims also have direct row support."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ADVISER = HERE.parent / "44-local-qwen"
sys.path.insert(0, str(ROOT / "scripts/ms1934"))
import compare_rows as worker

M = worker.adviser(str(ADVISER))
require = M.R.require


def compare(visible, local):
    """Each visible item carries its declared rows. Each local word has one row ID."""
    a = tuple(w for w, _ in visible)
    b = tuple(w for w, _ in local)
    free, fixed = M.V.common(a, b)
    prev = [0] * (len(local) + 1)
    for w, rows in visible:
        now = [0]
        for j, (token, k) in enumerate(local):
            # A matching spelling can have the wrong address. Preserve both skip edges.
            match = int(w == token and k in rows)
            now.append(max(now[-1], prev[j + 1], prev[j] + match))
        prev = now
    direct = prev[-1]
    blocked = sum(local[j][1] not in visible[i][1] for i, j in fixed)
    require(0 <= direct <= free and blocked <= len(fixed) <= free, "bad overlap")
    return Counter(
        components=1,
        retained=len(a),
        words=len(b),
        matched=free,
        mandatory=len(fixed),
        indirect_mandatory=blocked,
        direct=direct,
        loss=free - direct,
        affected=int(direct != free),
    )


def layout_events(regs):
    pairs = [(r.role, M.C.project(r.text, True)) for r in regs]
    require(bool(pairs), "missing region")
    return {
        "cancelled_there": any(
            role == "cancellation" or "cancellation" in p.flags for role, p in pairs
        ),
        "addition_there": any(
            role == "addition" or "addition" in p.flags for role, p in pairs
        ),
        "heading_there": any(role == "heading" for role, _ in pairs),
        "no_text_there": all(
            role in M.C.METADATA or not p.literal for role, p in pairs
        ),
    }


def layout(c, record, linked, direct):
    record = record or {"roles": [], "struck": None}
    struck = record["struck"]
    labels = {
        "cancelled_there": "struck_all"
        if struck == "all"
        else "struck_part"
        if struck
        else "not_struck",
        "addition_there": "insertion",
        "heading_there": "heading",
        "no_text_there": "apart",
    }
    x, y = layout_events(linked), layout_events(direct)
    c["rows"] += 1
    c["extended"] += len(linked) > len(direct)
    for event, name in labels.items():
        if event != "cancelled_there" and name not in record["roles"]:
            name = "not_" + name
        key = name + "_" + event
        c[name] += 1
        c[key] += x[event]
        c[key + "_direct"] += y[event]
        c[key + "_lost"] += x[event] and not y[event]
        c[key + "_gained"] += y[event] and not x[event]


def formula_support(c, group, content, links, rows):
    """Reconstruct D1 pairing exactly, carrying the addresses of the two formulas."""
    from formulas import fnorm

    C = M.C
    items = [(i, content[i]) for i in group.regions]
    ref = C.merge(
        [C.project(r.text, True) for _, r in items if r.role not in C.METADATA]
    )
    if (
        any(r.role in C.METADATA for _, r in items)
        or ref.flags & worker.MATH_FLAGS
        or not ref.marks
    ):
        return
    versions = {
        k: C.merge([C.project(rows[j][k], False) for j in group.rows])
        for k in worker.LAYERS
    }
    if (
        any(x.flags & worker.MATH_FLAGS for x in versions.values())
        or versions["final_ink"].marks != ref.marks
    ):
        return
    c["components"] += 1
    left = [(i, tex) for i, r in items for tex in (worker.spans(r.text) or [])]
    right = [
        (j, item) for j in group.rows for item in worker.my_formulas(rows[j]["tokens"])
    ]
    if len(left) != ref.marks or len(right) != ref.marks:
        c["components_not_paired"] += 1
        return
    for (i, s), (j, (token, t)) in zip(left, right, strict=True):
        if token is None:
            c["left_unread_here"] += 1
            continue
        a, b = fnorm(t), fnorm(s)
        cls = (
            "short"
            if len(a) < 4
            else {"same": "agreed", "other": "doubtful", None: "single"}[
                token["second"]
            ]
        )
        for key in (cls, cls + "_same"):
            if key != cls and a != b:
                continue
            c[key] += 1
            c[key + "_direct"] += j in links[i]


def page(rows, dip, *, first_only=False):
    """A frozen H34 input pair, no changes to the registered scorer or the readings."""
    layers = list(worker.LAYERS) if set(rows["layers"]) == set(worker.LAYERS) else []
    if first_only:
        layers = ["first"]
    official = worker.page(rows, dip, M, layers)
    ids, geometry, content = worker.bind(rows, dip, M)
    lines = {item["line"]: item for item in rows["lines"]}
    links = {r.number: frozenset(r.rows) for r in geometry}
    result = defaultdict(Counter)
    sequences = defaultdict(list)
    for g in M.R.link(ids, geometry):
        if not g.rows:
            continue
        regs = [content[i] for i in g.regions]
        result["groups"][g.kind] += 1
        result["groups"][g.kind + "_rows"] += len(g.rows)
        for j in g.rows:
            direct = [content[i] for i in g.regions if j in links[i]]
            layout(result["layout"], lines[j]["layout"], regs, direct)
        if not layers:
            continue
        if "final_ink" in layers:
            formula_support(result["formula_marks"], g, content, links, lines)
        visible = [
            (w, links[i]) for i in g.regions for w in M.V.retain([content[i]])[0]
        ]
        for k in layers:
            local = [
                (w, j) for j in g.rows for w in M.C.project(lines[j][k], False).words
            ]
            sequences[k].append(
                (tuple(w for w, _ in visible), tuple(w for w, _ in local))
            )
            c = compare(visible, local)
            require(
                g.kind == "many" or c["loss"] == c["indirect_mandatory"] == 0,
                "impossible indirect claim",
            )
            result["visible:" + k].update(c)
            if g.kind == "many":
                result["many:" + k].update(c)

    for key, value in official["layout"].items():
        require(result["layout"][key] == value, "layout mismatch")
    for k in layers:
        tag = "visible:" + k
        pairs = sequences[k]
        if len(pairs) > 1:
            c = result[tag]
            for (a, b), (next_a, next_b) in zip(
                pairs, pairs[1:] + pairs[:1], strict=True
            ):
                c.update(
                    control_components=1,
                    control_retained=len(next_a),
                    next_region=M.V.common(next_a, b)[0],
                    next_local=M.V.common(a, next_b)[0],
                )
            require(
                c["control_components"] == official[tag]["control_components"]
                and c["control_retained"] == official[tag]["control_retained"],
                "control population",
            )
            require(
                c["next_region"] == official[tag]["control_matched"],
                "worker rotation changed",
            )
        for key in ("components", "retained", "words", "matched", "mandatory"):
            require(result[tag][key] == official[tag][key], "word mismatch")
    if "final_ink" in layers:
        for key in (
            "components",
            "components_not_paired",
            "left_unread_here",
            "agreed",
            "doubtful",
            "single",
            "short",
            "agreed_same",
            "doubtful_same",
            "single_same",
            "short_same",
        ):
            require(
                result["formula_marks"][key] == official["formula_marks"][key],
                "formula mismatch",
            )
    return result
