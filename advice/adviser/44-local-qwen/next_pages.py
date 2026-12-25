"""Private projection of blind fold 0 material into paired local text passes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re

from fold1 import ROOT, TEST, PILOT, prepared, require
from qwen_local import decode, save_new
import qwen_text

RUNS = ((3, 4), (26, 27, 28), (55, 56), (60,), (103, 104, 105, 106, 107, 108), (114, 115))
TARGETS = tuple(p for run in RUNS for p in run)
ARMS = ("near", "far")
SOURCES = sorted(set(TARGETS).union(p+1 for p in TARGETS))


def source(arm, p):
    require(arm in ARMS and p in TARGETS, "Unknown arm or target")
    return TARGETS[(TARGETS.index(p) + 8 * ARMS.index(arm)) % len(TARGETS)] + 1


def records(data):
    base = data / "cv/a1_lmb"
    fold = decode((ROOT / "config/folds.json").read_bytes())["folds"][0]
    meta = decode((base / "fold_0.json").read_bytes())
    require(meta["fold"] == fold["fold"] == 0 and meta["pages"] == fold["pages"]
            and meta["model"].endswith("/cv/a1_f0/last.pt") and meta["lm"].endswith("/cv/lmb_f0")
            and meta["blind"] is True, "Wrong fold or recogniser")
    allowed = set(fold["pages"]).difference(TEST + PILOT + [58, 59, 90])
    require(sorted(p for p in allowed if p+1 in allowed) == list(TARGETS)
            and set(SOURCES) <= allowed, "Unexpected sources")
    for p in SOURCES:
        name = f"p{p:03d}"
        raw = (base / (name + ".json")).read_bytes()
        page = decode(raw)
        require(page["page"] == name and page["model"] == meta["model"] and page["blind"] is True
                and set(page["heldout"]) == set(fold["pages"] + TEST), f"Unexpected provenance {name}")
        rows = page["lines"]
        indices = [r["line"] for r in rows]
        require(indices == sorted(set(indices)), f"Invalid physical row order {name}")
        yield p, rows, sha256(raw).hexdigest()


def excerpt(rows):
    lines = [" ".join((r.get("lm_text") or "").split()) for r in rows]
    text = "\n".join([s for s in lines if s][:8])[:960]
    require(bool(text.strip()), "Empty continuation")
    return text


def eligible(text, p):
    return [int(k) for k, block in qwen_text.page_rows(text, p).items()
            if (m := qwen_text.FIRST.search(block)) and re.search("[a-zäöü]", m[1], re.I)]


def contents(rows):
    for arm in ARMS:
        base = Path(arm) / "passes/text"
        yield base / "INSTRUCTIONS.md", (ROOT / "config/corrector.md").read_bytes()
        for p in TARGETS:
            name = f"p{p:03d}.txt"
            yield base / "pages" / name, prepared(p, rows[p]).encode()
            yield base / "continuations" / name, excerpt(rows[source(arm, p)]).encode()


def prepare(data, root):
    root.mkdir()
    rows, hashes = {}, {}
    for p, lines, digest in records(data):
        rows[p], hashes[str(p)] = lines, digest
    save_new(root / "sources.json", hashes)
    for path, body in contents(rows):
        dest = root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(body)
    lengths = [len(eligible(prepared(p, rows[p]), p)) for p in TARGETS]
    print(f"{len(rows)} projected sources, {len(lengths)} targets, {sum(lengths)} text rows, "
          f"{sum((x + 4)//5 for x in lengths)} requests per arm")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new private directory")
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    prepare(args.data, args.out)
