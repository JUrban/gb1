"""Private training projection. Restrict addresses before opening any page or parsing labels."""
from argparse import ArgumentParser
import hashlib
import json
import os
from pathlib import Path
import re
import sys

CODE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CODE/"src"))
import alignfmt
from htr.charset import fix_typos, normalize

RESERVED = {25, 45, 64, 85, 91, 113}
HEAD = re.compile(rb'^\{"pages": *(\[[\d, ]+\]) *, *"text":')
BANK = re.compile(rb'"page": *(\d+),')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(path, obj):
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")


def sets(meta, k):
    require(k in (3, 4) and set(meta["test_pages_excluded"]) == RESERVED, "Wrong exclusion")
    folds = meta["folds"]
    require([r["fold"] for r in folds] == list(range(5)), "Wrong fold order")
    totals = [p for r in folds for p in r["pages"]]
    require(len(totals) == len(set(totals)) == 113 and
            set(totals) <= set(range(1, 126))-RESERVED, "Overlap or coverage")
    targets = set(folds[k]["pages"])
    train = set(totals)-targets
    require(len(targets) == {3: 24, 4: 14}[k] and not (train & (targets | RESERVED)), "Wrong size")
    return train, targets


def select(stream, allowed, bank=False):
    """Read page metadata as bytes, then decode a label only after accepting the entire record."""
    require(not allowed & RESERVED, "Unsafe page list")
    for line in stream:
        m = BANK.findall(line) if bank else HEAD.findall(line)
        require(len(m) == 1, "Ambiguous record header")
        pages = [int(m[0])] if bank else json.loads(m[0])
        require(pages and all(type(p) is int and p > 0 for p in pages), "Bad page metadata")
        if not set(pages) <= allowed:
            continue
        r = json.loads(line)
        require(([r["page"]] if bank else r["pages"]) == pages, "Page mismatch")
        yield r, line


def lines(root, page, allowed, changes):
    require(page in allowed and not allowed & RESERVED, "Forbidden training page")
    labels = alignfmt.load(page)
    path = root/f"data/readings_a1c/p{page:03d}.json"
    doc = json.loads(path.read_bytes())
    require(labels and doc["page"] == path.stem, "Missing hand alignment")
    rows = {r["line"]: r for r in doc["lines"]}
    require(len(rows) == len(doc["lines"]) and set(labels) <= rows.keys(), f"Missing line on {page}")
    for i, label in labels.items():
        r = rows[i]
        spec = "T" if type(label["spec"]) is list else label["spec"]
        # 37f4529 reassigned two U rows to X. Neither label enters training.
        if spec in ("X", "U") and r["spec"] in ("X", "U"):
            continue
        require(r["align"] == "hand" and r["spec"] == spec, f"Source mismatch on {page}.{i}")
        if spec not in ("T", "F"):
            continue
        img = root/f"data/lines/p{page:03d}/l{i:02d}.png"
        require(img.is_file(), f"No crop on {page}.{i}")
        if spec == "T":
            require(bool(r["approx"]) == label["approx"], f"Wrong flag on {page}.{i}")
            original = normalize(r["text"])
            text = fix_typos(original)
            if not label["approx"] and len(text.split()) != len(original.split()):
                changes[page, i] = len(text.split())-len(original.split())
            if not text:
                continue
        else:
            text = "¤"
        # Deliberately omit all recogniser fields, confidence, paths supplied in
        # readings, corrections and neighbouring page information.
        yield dict(img=str(img), text=text, page=page, line=i, approx=spec == "F" or label["approx"],
                   auto=False, score=None)


def stage(root, out, k):
    require(os.environ.get("GB_NO_1927") == "1" and not os.environ.get("GB_1927_PART"), "Exclusion flag")
    meta = json.loads((CODE/"config/folds.json").read_bytes())
    train, targets = sets(meta, k)
    alignfmt.ROOT = str(root)
    changes = {}
    rows = [r for p in sorted(train) for r in lines(root, p, train, changes)]
    expected = {(62, 15): 1, (119, 22): 2}
    require(changes == {k:v for k,v in expected.items() if k[0] in train}, "Unexpected typo deltas")
    require({r["page"] for r in rows} == train, "Lost training page")
    totals = []
    for fold in meta["folds"]:
        if fold["fold"] == k:
            continue
        group = [r for r in rows if r["page"] in fold["pages"]]
        clean = [r for r in group if not r["approx"]]
        counts = [len(group), len(clean), sum(len(r["text"].split()) for r in clean)]
        raw_tokens = counts[2] - sum(n for (p, _), n in changes.items() if p in fold["pages"])
        require([*counts[:2], raw_tokens] == [fold[x] for x in ("lines", "scored_lines", "scored_tokens")],
                f"Alignment totals differ for fold {fold['fold']}: {counts}")
        totals.append(counts)
    bank = root/"data/wordbank_b4a"
    with (bank/"index.jsonl").open("rb") as f:
        crops = list(select(f, train, True))
    with (root/"data/lm/bernays_2930.jsonl").open("rb") as f:
        blocks = list(select(f, train))
    require(crops and blocks, "Missing bank or templates")
    ids = [str(r["id"]) for r, _ in crops]
    require(len(set(ids)) == len(ids) and all(re.fullmatch(r"[a-zA-Z0-9._-]+", i) for i in ids), "Bad crop ID")
    require(all((bank/f"img/{i}.png").is_file() for i in ids), "Missing bank image")
    require(set(p for r, _ in blocks for p in r["pages"]) >= train, "Missing training blocks")
    out.mkdir(mode=0o700)
    (out/"bank").mkdir()
    (out/"bank/img").symlink_to(bank/"img", target_is_directory=True)
    (out/"data/lm").mkdir(parents=True)
    records = "data/lm/bernays_2930.jsonl"
    (out/records).write_bytes(b"".join(line for _, line in blocks))
    (out/"bank/index.jsonl").write_bytes(b"".join(line for _, line in crops))
    # A previous training command already wrote this check on this host.
    previous = root/f"models/cv/bank_wordbank_b4a_f{k}/index.jsonl"
    if previous.is_file():
        require(digest(previous) == digest(out/"bank/index.jsonl"), "Different historical bank subset")
    write(out/"lines.json", rows)
    manifest = dict(fold=k, train=sorted(train), targets=sorted(targets), heldout=sorted(targets | RESERVED),
                    monitor=meta["folds"][(k+1)%5]["pages"][:2], aligned=len(rows),
                    templates=len(blocks), crops=len(crops), counts=totals, training_token_delta=sum(changes.values()),
                    historical_bank=previous.is_file(),
                    files={n: digest(out/n) for n in ("lines.json", records, "bank/index.jsonl")})
    write(out/"projection.json", manifest)
    return manifest


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("k", type=int, choices=(3, 4))
    cli.add_argument("--root", type=Path, default=Path("/project"))
    cli.add_argument("--out", type=Path, required=True)
    a = cli.parse_args()
    report = stage(a.root.resolve(), a.out.resolve(), a.k)
    print({k:report[k] for k in ("fold", "aligned", "templates", "crops", "counts", "historical_bank")})
