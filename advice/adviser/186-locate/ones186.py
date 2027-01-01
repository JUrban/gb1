"""Does one more example of 1 prevent a false call on 11? See ones-plan.md."""

import json

import numpy as np

import locate186 as loc


def singles():
    """Only isolated 1s, so none is cut from a test number."""
    photos = loc.ink.f.pages()
    manifest = json.loads(
        (loc.ink.f.ROOT / "annotations/pages_manifest.json").read_text()
    )
    pages = {}
    for r in manifest:
        p = r["page"]
        if p in (83, 93):
            if r["photo"] != photos[p] or p in pages:
                raise ValueError("check example photographs")
            pages[p] = loc.ink.ink_mask(loc.ink.darkness(loc.ink.from_original(r)))
    refs = []
    sources = []
    for row in (loc.HERE.parent / "162-count/matrix.tsv").read_text().splitlines():
        p, _, label, *coords = row.split()
        if label == "1":
            sources.append(int(p))
            refs.append(
                loc.n.c.t.s.views(pages[int(p)], tuple(map(int, coords)), (0, 0))[0][1]
            )
    if sources != [83] * 6 + [93] * 2:
        raise ValueError("check isolated 1s")
    return np.array(sources), refs


def weights(targets, sources):
    """Equal mass per eligible photo, then per reference in that photo."""
    w = np.zeros((len(targets), len(sources)))
    for i, t in enumerate(targets):
        eligible = sources != t
        if not eligible.any():
            raise ValueError("no independent reference")
        w[i, eligible] = loc.n.by_photo(sources[eligible])
    return w


def experiment(boxes, views, one, twos, sources, refs):
    photos = loc.ink.f.pages()
    w = weights([photos[b.page] for b in boxes], np.array([photos[p] for p in sources]))
    masks = [im for v in views for im in v[0]]
    values = loc.n.c.a.scores(masks, [one, twos[loc.FIXED], *refs]).reshape(
        2, len(boxes), 2, -1
    )
    first = values[..., 0]
    two = values[..., 1]
    # Do not let a second example change which 2 is used.
    calls = {}
    for rule in ("original", "replace", "add"):
        by_ref = []
        for extra in np.moveaxis(values[..., 2:], -1, 0):
            alt = {
                "original": first,
                "replace": extra,
                "add": np.maximum(first, extra),
            }[rule]
            by_ref.append(loc.decide(np.stack([alt, two], axis=-1))[:, 0, :])
        calls[rule] = np.stack(by_ref, axis=1)
    return values, w, calls


def outcomes(target, call, w):
    """Per box × (correct, wrong, skip on a single, false assertion on a control)."""
    single = target[:, None] != loc.SKIP
    answer = call != loc.SKIP
    right = call == target[:, None]
    events = np.stack(
        [right & single, ~right & answer & single, ~answer & single, answer & ~single],
        axis=-1,
    )
    return (w[:, :, None] * events).sum(axis=1)


def report(boxes, views, one, twos):
    sources, refs = singles()
    values, w, calls = experiment(boxes, views, one, twos, sources, refs)
    y = loc.truth(boxes)
    weak = loc.side(values[:, :, 0, 0].mean(0) - values[:, :, 1, 0].mean(0))
    print("less like 35.11", loc.counts(y, weak[:, None, None])[0, 0])
    print("right position, wrong, skip on singles, false single")
    for j in (1, 3):
        print(loc.RULES[j])
        rows = {k: outcomes(y, arr[:, :, j], w) for k, arr in calls.items()}
        for rule, v in rows.items():
            print(rule, v.sum(0).round(5))
        print("changes after adding, by box")
        diff = rows["add"] - rows["original"]
        for i in np.flatnonzero(abs(diff).max(1) > 1e-10):
            b = boxes[i]
            print(b.page, b.row, b.bounds[0], b.label, diff[i].round(5))
    for i, b in enumerate(boxes):
        if b.label == "32" or (
            b.label == "11" and calls["original"][i, 0, 3] != loc.SKIP
        ):
            print("case", b.page, b.row, b.bounds[0], b.label)
            base = values[:, i, :, :2]
            print(
                "similarity to 1 and 2 (rows left and right, mean)",
                base.mean(0).round(5),
            )
            print(
                "2 minus 1 (rows views, columns sides)",
                (base[..., 1] - base[..., 0]).round(5),
            )
            for page in sorted(set(sources)):
                keep = (sources == page) & (w[i] > 0)
                if keep.any():
                    print(
                        "source",
                        page,
                        "strict calls after adding",
                        calls["add"][i, keep, 3].tolist(),
                    )


if __name__ == "__main__":
    report(*loc.inputs())
