"""Aggregate H34 sensitivity checks on the sealed independent reader's host. No text output."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from links63 import ADVISER, ROOT, M, page, require, worker

sys.path.insert(0, str(ROOT / "scripts"))

from reader_ledger import checked

EXCHANGE = "14cf3eabcff0fddc2c819ac34a29c2fa9d770f55235e4ad5f86bb728550d7981"
KEYS = [f"B{i:03d}" for i in range(1, 64)]


def exchange(folder):
    """Read only the private bundle linked to the published digest. Keep bytes bound to the index."""

    raw = checked(folder, "SHA256SUMS").read_bytes()
    require(sha256(raw).hexdigest() == EXCHANGE, "wrong exchange")
    entries = {}
    for line in raw.decode().splitlines():
        digest, name = line.split("  ", 1)
        require(name not in entries, "duplicate file")
        entries[name] = digest
    require(
        set(entries) == {"INDEX.json", *(f"rows/{k}.json" for k in KEYS)}, "file set"
    )

    def get(name):
        raw = checked(folder, name).read_bytes()
        require(sha256(raw).hexdigest() == entries[name], "changed file")
        return M.A.decode(raw)

    index = get("INDEX.json")
    require(
        index["schema"] == "gb1-rows-v1"
        and [r["page"] for r in index["pages"]] == KEYS,
        "manifest",
    )
    pages = {}
    for item in index["pages"]:
        k = item["page"]
        value = get("rows/" + k + ".json")
        full = int(k[1:]) not in worker.PANELS["alice_61"]
        require(
            value["page"] == k
            and value["schema"] == index["schema"]
            and value["layers"]
            == item["layers"]
            == (list(worker.LAYERS) if full else ["first"])
            and len(value["lines"]) == value["rows"] == item["rows"],
            "page",
        )
        pages[k] = value
    return pages


def join(original, dip, chain=None):
    old = page(original, dip, first_only=True)
    out = {"groups": old["groups"], "original": old["visible:first"]}
    if chain is None:
        return out
    require(
        [(r["line"], r["bbox"]) for r in original["lines"]]
        == [(r["line"], r["bbox"]) for r in chain["lines"]],
        "different proposals",
    )
    old_tokens = [M.C.project(r["first"], False).words for r in original["lines"]]
    new_tokens = [M.C.project(r["first"], False).words for r in chain["lines"]]
    out["comparison"] = Counter(
        rows=len(old_tokens),
        changed_first_words=sum(
            x != y for x, y in zip(old_tokens, new_tokens, strict=True)
        ),
    )
    observed = page(chain, dip)
    require(observed.pop("groups") == out["groups"], "inconsistent grouping")
    out.update(observed)
    if "visible:first" not in observed:
        out["optical_all_positions"] = page(chain, dip, first_only=True)[
            "visible:first"
        ]
    else:
        out["optical_all_positions"] = observed["visible:first"]
    return out


def summarize(results):
    """E uses all positions. Keep the two optical baselines distinct from the full-layer panel."""
    require(set(results) == set(KEYS), "missing position")
    out = {}
    for label, skip in worker.PANELS.items():
        counters = defaultdict(Counter)
        for i, k in enumerate(KEYS, 1):
            if i in skip:
                continue
            records = results[k]
            counters["pages"].update(positions=1, full=int("visible:first" in records))
            for name, c in records.items():
                counters[name].update(c)
        out[label] = dict(counters)
    return out


def evaluate(root, base, ledger, folder):
    import notebook_checkpoint as ck
    import notebook_gate as gate

    roster = gate.order()
    hashes, bindings = gate.prepare(root, base, ledger, roster)
    require(
        ck.summary(ck.complete(roster), hashes)
        == M.A.decode((ADVISER / "complete-notebooks.json").read_bytes()),
        "changed commitment",
    )
    chain = exchange(folder) if folder else {}
    result = {}
    for key in KEYS:
        paths, binding = bindings[key]
        data = {k: gate.checked(root, v).read_bytes() for k, v in paths.items()}
        M.A.page_counts(key, binding, **data)
        dip = M.A.decode(data["diplomatic"])
        optical = M.A.decode(data["optical"])["lines"]
        rows = [
            {
                "line": g["line"],
                "bbox": g["bbox"],
                "layout": None,
                "first": o["lm_text"],
            }
            for g, o in zip(M.A.decode(data["geometry"]), optical, strict=True)
        ]
        original = {
            "page": key,
            "layers": ["first"],
            "lines": rows,
            "image_size": dip["image_size"],
            "geometry_sha256": binding.geometry,
        }
        result[key] = join(original, dip, chain.get(key))
    require(gate.complete(ledger, roster)[0] == hashes, "receipt changed")
    out = summarize(result)
    paired = M.A.decode((ADVISER / "paired-counts.json").read_bytes())
    visible = M.A.decode((ADVISER / "visible-counts.json").read_bytes())
    for label, panel in (("all_63", "1934"), ("alice_61", "1934_alice_61")):
        old = out[label]["original"]
        v = visible[panel]["first"]
        require(
            all(
                old[k] == v[j]
                for k, j in (
                    ("components", "components"),
                    ("words", "first_words"),
                    ("retained", "astra"),
                    ("matched", "first_matched"),
                    ("mandatory", "first_mandatory"),
                )
            ),
            "original counts",
        )
        require(
            old["next_local"] == visible[panel]["first_shifted"]["first_matched"],
            "earlier shift",
        )
        require(
            all(
                paired[panel]["layout"][k] == n for k, n in out[label]["groups"].items()
            ),
            "layout",
        )
    if chain:
        for name, n in (("all_63", 61), ("alice_61", 61), ("outside_repeats_53", 53)):
            require(out[name]["pages"]["full"] == n, "wrong layer selection")
        require(
            out["all_63"]["layout"]["struck_all"] == 90, "layout population changed"
        )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("root", "base", "ledger", "rows"):
        parser.add_argument("--" + arg, type=Path, required=arg != "rows")
    opts = parser.parse_args()
    try:
        totals = evaluate(opts.root, opts.base, opts.ledger, opts.rows)
    except Exception:  # noqa: BLE001 - suppress private paths and reading content
        sys.exit(
            "No counts released. Check the private inputs, source version and receipts."
        )
    print(json.dumps(totals, indent=2, sort_keys=True))
