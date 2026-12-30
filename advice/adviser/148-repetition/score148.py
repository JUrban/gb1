"""Run from the checkout with the Python dependencies of 146."""

import numpy as np

import pairs148 as p
import teach148 as t


def methods(z):
    return [k[0] for k in z if isinstance(k, tuple) and k[1] == "net"]


def summarize(z, mask, detail=True):
    if not mask.any():
        print("no opportunities")
        return
    print(
        "trials asked repeat multi",
        mask.sum(),
        z["valid"][mask].sum(),
        (z["repeats"][mask] > 0).sum(),
        (z["repeats"][mask] > 1).sum(),
    )

    def mean(key):
        return round(float(z[key][mask].mean()), 5)

    print(
        "base correct/sites and exact/spans (means)",
        *[mean(k) for k in ("before", "sites", "whole", "spans")],
    )
    metrics = ["different", "right", "novel", "fix", "harm", "net", "exact"]
    print("means", *metrics, "net W/T/L vs least")
    for name in methods(z) if detail else ("least", "apart", "alike"):
        diff = (z[name, "net"] - z["least", "net"])[mask]
        print(
            name,
            *[mean((name, k)) for k in metrics],
            (diff > 0).sum(),
            (diff == 0).sum(),
            (diff < 0).sum(),
        )


def cases(table, data, q, y, z):
    state = t.read(table, data, q[:1], y[q[:1]])
    print("fixed pair endpoints by index, prediction, answer, net")
    for i in np.flatnonzero(z["trial"] == 0):
        ids = data.order[z["photo"][i]]
        record = [str(sorted(set(data.pages[ids].tolist()))), str(z["repeats"][i])]
        for name in methods(z):
            if not z["valid"][i]:
                continue
            a, b = [z[name, k][i] for k in ("a", "b")]
            record.append(
                f"{a}/{b} {''.join(state.prediction[0, [a, b]])}>{''.join(y[[a, b]])} {z[name, 'net'][i]:+}"
            )
        print(" | ".join(record))


def trace(data, table, y, q, z):
    """Check where the first repeated pairs on 63 and 66 transfer."""
    state = t.read(table, data, q[:1], y[q[:1]])
    for page in (63, 66):
        photo = np.unique(data.photos[data.pages == page]).item()
        i = np.flatnonzero((z["trial"] == 0) & (z["photo"] == photo)).item()
        for name in ("first", "apart"):
            a, b = (int(z[name, k][i]) for k in ("a", "b"))
            after = t.teach(table, state, np.array([a]), np.array([b]), y[[[a, b]]])[0]
            targets = state.untouched[0] & (data.photos != photo)
            old = state.prediction[0] == y
            new = after == y
            print(
                page,
                name,
                "blanks",
                data.blanks[[a, b]],
                "fix pages",
                data.pages[targets & new & ~old],
                "harm pages",
                data.pages[targets & old & ~new],
            )


def controls(z):
    print("random means by source photo", *methods(z))
    varied = z["trial"] != 0
    for photo in np.unique(z["photo"]):
        mask = varied & (z["photo"] == photo)
        print(
            photo,
            *[round(float(z[name, "net"][mask].mean()), 3) for name in methods(z)],
        )
    for section, mask in [("fixed", ~varied), ("random", varied)]:
        print(
            section,
            "net if taught guesses instead of asking",
            *[
                round(float(z[name, "unverified"][mask].mean()), 5)
                for name in methods(z)
            ],
        )
        print(section, "net when both already right, when at least one wrong")
        for name in methods(z):
            ok = mask & z[name, "right"]
            err = mask & z["valid"] & ~ok
            print(
                name,
                ok.sum(),
                z[name, "net"][ok].sum(),
                err.sum(),
                z[name, "net"][err].sum(),
            )
    for other in ("early", "least", "reuse", "reuse-repeat"):
        a = z["first", "net"] - z[other, "net"]
        diff = a.reshape(-1, int(z["trial"].max()) + 1)[:, 1:].mean(1)
        deleted = (diff.sum() - diff) / (len(diff) - 1)
        print(
            "first minus",
            other,
            "source wins",
            sum(diff > 0),
            "losses",
            sum(diff < 0),
            "drop one source",
            deleted.min(),
            deleted.max(),
        )


def report(data, y, table):
    q = p.galleries(data, table)
    a, b = np.concatenate(data.pairs).T
    alt = p.stream.alternatives(data.sites, y)
    page51 = int(np.unique(data.photos[data.pages == 51]).item())
    print(
        "archive repetitions",
        sum(y[a] == y[b]),
        "of",
        len(a),
        "on",
        len(set(data.photos[a[y[a] == y[b]]])),
        "photos",
    )
    print(
        "changed names", sum(alt != y), "alternative repetitions", sum(alt[a] == alt[b])
    )
    for name, labels, strict, omit in [
        ("primary", y, False, None),
        ("strict", y, True, None),
        ("without 51", y, False, page51),
        ("alternative", alt, False, None),
    ]:
        z = t.evaluate(table, data, q, labels, strict, omit, controls=name == "primary")
        fixed = z["trial"] == 0
        varied = ~fixed
        multi = z["repeats"] > 1
        print(name, "fixed")
        summarize(z, fixed)
        if name == "primary":
            cases(table, data, q, labels, z)
            controls(z)
            trace(data, table, y, q, z)
            print("fixed multiple")
            summarize(z, fixed & multi)
        print(name, "random")
        summarize(z, varied)
        print(name, "random multiple")
        summarize(z, varied & multi, detail=name == "primary")


if __name__ == "__main__":
    data, y = p.inventory()
    report(data, y, p.compare(data))
