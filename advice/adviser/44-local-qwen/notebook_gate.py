"""Complete private notebook comparison. Require the full receipt graph before opening a page."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys

import notebook_receipts as nr
from notebook_panels import pool
from paired_adapter import Bindings, page_counts
from reader_ledger import checked, receipt, verify
from transfer import order, sha, decode, require
import transfer_qwen


def complete(ledger, pages):
    """Metadata only. No fallback to a partial panel, even if an audit page is ready."""
    hashes = nr.inventory(ledger, nr.expected(), pages)
    require(set(hashes) == set(nr.graph(pages)[0]), "waiting for all six layers on every page")
    records = {}
    for pair, h in hashes.items():
        raw = checked(ledger, receipt(*pair.split("/"))).read_bytes()
        require(sha(raw) == h, "receipt changed during verification")
        records[pair] = decode(raw)
    return hashes, records


def inputs(base, key):
    a = base/"astra-reader"
    q = base/"transfer-qwen"/key[0]
    return dict(image=a/"inbox"/key/"image.png", geometry=a/"inbox"/key/"geometry.json",
                diplomatic=a/"readings"/(key+".json"), optical=base/"transfer-optical/readings"/(key+".json"),
                strict=q/"strict"/(key+".json"))


def assignment(key, paths, records, packet, strips, optical, qwen):
    names = nr.stages(1927 if key[0] == "A" else 1934)
    def digest(stage, role, file):
        return records[names[stage]+"/"+key][role][file.as_posix()]
    d = dict(image=digest("first", "inputs", paths["image"]),
             geometry=digest("first", "inputs", paths["geometry"]),
             diplomatic=digest("first", "outputs", paths["diplomatic"]),
             optical=digest("optical", "outputs", paths["optical"]),
             strict=digest("strict", "outputs", paths["strict"]))
    q = paths["strict"].parent.parent
    for stage, folder in (("replies", "calls"), ("strict", "strict"), ("best", "best")):
        require(digest(stage, "outputs", q/folder/(key+".json")) == qwen[folder], "wrong Qwen seal")
    a = paths["diplomatic"].parent.parent
    require(digest("context", "inputs", paths["diplomatic"]) == d["diplomatic"]
            and digest("context", "outputs", a/"revisions"/(key+".json")), "wrong revision link")
    require(packet == {k: strips[k] for k in ("image_sha256", "geometry_sha256", "rows")}
            and packet["image_sha256"] == d["image"] and packet["geometry_sha256"] == d["geometry"]
            and strips["rows"] == len(strips["lines"]), "different shared page")
    require(optical == d["optical"], "different optical projection")
    return Bindings(rows=packet["rows"], **d)


def sealed(folder, pages):
    raw = (folder/"sealed.json").read_bytes()
    h = sha(raw)
    require(h == (folder/"answers.sha256").read_text().split()[0], "changed batch seal")
    content = decode(raw)
    require(list(content) == pages, "different sealed roster")
    return h, content


def prepare(root, base, ledger, pages):
    hashes, records = complete(ledger, pages)
    # Require the two batch seals too, before verifying any of the individual files.
    o = checked(root, base/"transfer-optical")
    q = checked(root, base/"transfer-qwen")
    digest, optical = sealed(o, pages)
    _, gpu = sealed(q, pages)
    for pair in hashes:
        verify(root, ledger, *pair.split("/"))
    def bound(path, bindings):
        raw = checked(root, path).read_bytes()
        require(sha(raw) == bindings[path.as_posix()], "changed manifest")
        return decode(raw)
    packet = bound(base/"astra-reader/inputs.json", records["packet-prep/batch"]["outputs"])
    for y in (1927, 1934):
        settings = records[nr.stages(y)["optical"]+"/settings"]
        strips = bound(base/"transfer-input/pages.json", settings["inputs"])
        require(settings["outputs"][(base/"transfer-optical/sealed.json").as_posix()] == digest,
                "wrong optical batch")
    require(set(packet) == set(pages) and list(strips) == pages, "different input roster")
    planned = {}
    for k in pages:
        paths = inputs(base, k)
        binding = assignment(k, paths, records, packet[k], strips[k], optical[k], gpu[k])
        planned[k] = (paths, binding)
    # This mode is offline and checks the sealed pages, group decisions and all usable requests.
    with redirect_stdout(io.StringIO()):
        transfer_qwen.run(o, digest, q, "replay")
    require(complete(ledger, pages)[0] == hashes, "receipt set changed during replay")
    return hashes, planned


def evaluate(root, base, ledger):
    pages = order()
    hashes, planned = prepare(root, base, ledger, pages)
    results = {}
    for k, (paths, binding) in planned.items():
        data = {field: checked(root, name).read_bytes() for field, name in paths.items()}
        results[k] = page_counts(k, binding, **data)
    require(complete(ledger, pages)[0] == hashes, "receipt set changed during comparison")
    return pool(results)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True, help="private path root")
    p.add_argument("--base", type=Path, required=True, help="relative path of the reader folders under root")
    p.add_argument("--ledger", type=Path, required=True)
    opt = p.parse_args()
    try:
        counts = evaluate(opt.root, opt.base, opt.ledger)
    except Exception as exc:
        # Keep manuscript data, keys and file names out of the console even on malformed inputs.
        print("Comparison withheld. Check receipt coverage, seals and private schema.",
              type(exc).__name__, file=sys.stderr)
        sys.exit(1)
    print(json.dumps(counts, indent=2, sort_keys=True, allow_nan=False))
