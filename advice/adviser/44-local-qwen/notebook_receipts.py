"""Cross-check only reader metadata for the two private notebook experiments."""
import argparse
import csv
import json
from pathlib import Path
import re

from transfer import decode, order, require, sha
from reader_ledger import checked, receipt

HERE = Path(__file__).resolve().parent
REVISIONS = {
    "4877874": "4877874b06d7f1dc92000285213d16977cd25b09",
    "1cedfa1": "1cedfa168ba2f4843dcee9e570e53c6c49ade854",
    "4958c65": "4958c651b3ae3f8a12448e960d82acfa5a7e6ccd",
}


def stages(year):
    a, q = f"astra-{year}-v1", f"q4-{year}-v1"
    return dict(first=a, context=a+"-context", optical=f"a1c-{year}-v1",
                replies=q, strict=q+"-strict", best=q+"-best")


def expected():
    readers = decode((HERE/"readers.json").read_bytes())
    wanted = {r for y in (1927, 1934) for r in stages(y).values()}
    plans = {}
    with (HERE/"runs.csv").open(newline="", encoding="utf-8") as f:
        for entry in csv.DictReader(f):
            run = entry["run"]
            if run not in wanted:
                continue
            require(run not in plans, "duplicate run")
            entry.pop("report")
            if entry["reasoning_tokens"]:
                entry["reasoning_tokens"] = int(entry["reasoning_tokens"])
            else:
                del entry["reasoning_tokens"]
            entry["revision"] = REVISIONS[entry["revision"]]
            plans[run] = {**readers[entry["reader"]], **entry}
    require(set(plans) == wanted, "missing run plan")
    plans["packet-prep"] = dict(run="packet-prep", model="none", pipeline="stage-image-geometry-v1",
                                revision=REVISIONS["4877874"], parents="")
    return plans


def graph(pages):
    """Children first so a live publisher cannot add a child after we check its parent."""
    edges, feeds = {}, {}
    for year, volume in [(1927, "A"), (1934, "B")]:
        names = stages(year)
        for key in pages:
            if key[0] != volume:
                continue
            first, context, optical, replies, strict, best = (run+"/"+key for run in names.values())
            edges[context] = first
            edges[first] = "packet-prep/batch"
            edges[strict] = edges[best] = replies
            edges[replies] = optical
            edges[optical] = names["optical"]+"/settings"
            feeds[context] = [(first, "readings")]
            feeds[strict] = feeds[best] = [(optical, "readings"), (replies, "calls")]
            feeds[replies] = [(optical, "readings")]
        edges[names["optical"]+"/settings"] = None
    edges["packet-prep/batch"] = None
    return edges, feeds


def inventory(root, plans, pages):
    edges, feeds = graph(pages)
    # Snapshot names of the downstream layers before sampling their parents.
    units = set()
    for year in (1927, 1934):
        names = stages(year)
        for stage in ("context", "first", "strict", "best", "replies", "optical"):
            run = names[stage]
            folder = checked(root, Path(run)/"units")
            units.update(run+"/"+p.stem for p in folder.glob("*.json"))
    units.add("packet-prep/batch")
    require(units <= set(edges), "unknown unit or foreign page")
    require(all(p is None or p in units for k, p in edges.items() if k in units), "missing parent")
    readers, records, hashes = {}, {}, {}
    for name in sorted(units):
        run, key = name.split("/")
        if run not in readers:
            data = checked(root, Path(run)/"reader.json").read_bytes()
            r = decode(data)
            require(r["format"] == 1 and r["identity"] == plans[run], "identity differs from public plan")
            readers[run] = sha(data)
        data = checked(root, receipt(run, key)).read_bytes()
        u = decode(data)
        require((u["format"], u["run"], u["unit"], u["reader_sha256"]) == (1, run, key, readers[run]),
                "misbound receipt")
        for field in ("inputs", "outputs"):
            require(u[field] and all(re.fullmatch("[0-9a-f]{64}", s) for s in u[field].values()), "bad file hash")
        records[name], hashes[name] = u, sha(data)
    for name, u in records.items():
        parent = edges[name]
        require(u["parents"] == ({parent: hashes[parent]} if parent else {}), "wrong parent or parent hash")
        for source, folder in feeds.get(name, []):
            paths = [p for p in records[source]["outputs"] if Path(p).parent.name == folder
                     and Path(p).name == u["unit"]+".json"]
            require(len(paths) == 1 and u["inputs"].get(paths[0]) == records[source]["outputs"][paths[0]],
                    "wrong upstream page input")
    return hashes


def report(root):
    pages = order()
    hashes = inventory(root, expected(), pages)
    result = {}
    for year, volume in [(1927, "A"), (1934, "B")]:
        keys = [k for k in pages if k[0] == volume]
        names = stages(year)
        records = {stage: {k for k in keys if run+"/"+k in hashes} for stage, run in names.items()}
        result[str(year)] = dict(planned=len(keys), **{s: len(ks) for s, ks in records.items()},
                                 all_six=len(set.intersection(*records.values())))
    return dict(volumes=result, all_receipts_present=all(v["planned"] == v["all_six"] for v in result.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger", required=True, type=Path)
    opt = p.parse_args()
    print(json.dumps(report(opt.ledger), indent=2))
