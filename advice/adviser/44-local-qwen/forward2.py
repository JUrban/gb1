"""One ordered Qwen CPU choice on development fold 2. No reference or scoring in the reader."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import time

import choice
from choice import ROOT, decode, save_new, require
from fold1 import TEST, PILOT, prepared
from next_pages import eligible, TARGETS

PAGES = (1, 2, 14, 15, 16, 17, 18, 19, 41, 42, 43, 75, 76, 77, 79, 80, 81, 82, 83,
         120, 121, 122, 123, 124, 125)


def sources(data):
    base = data/"cv/a1_lmb"
    fold = decode((ROOT/"config/folds.json").read_bytes())["folds"][2]
    meta = decode((base/"fold_2.json").read_bytes())
    require(fold["fold"] == meta["fold"] == 2 and list(PAGES) == meta["pages"] == fold["pages"]
            and not set(PAGES).intersection(TEST+PILOT+list(TARGETS)), "different development panel")
    require(meta["blind"] is True and meta["model"].endswith("/cv/a1_f2/last.pt")
            and meta["lm"].endswith("/cv/lmb_f2"), "wrong model")
    for p in PAGES:
        raw = (base/f"p{p:03d}.json").read_bytes()
        page = decode(raw)
        require(page["page"] == f"p{p:03d}" and page["model"] == meta["model"] and page["blind"] is True
                and set(page["heldout"]) == set(PAGES).union(TEST), "wrong source")
        ids = [r["line"] for r in page["lines"]]
        require(ids and all(type(i) is int and i >= 0 for i in ids) and ids == sorted(set(ids)), "row order")
        yield p, page["lines"], sha256(raw).hexdigest()


def stage(data, packet):
    packet.mkdir(mode=0o700)
    (packet/"pages").mkdir()
    (packet/"INSTRUCTIONS.md").write_bytes((ROOT/"config/corrector.md").read_bytes())
    hashes = {}
    for p, rows, digest in sources(data):
        (packet/f"pages/p{p:03d}.txt").write_bytes(prepared(p, rows).encode())
        hashes[str(p)] = digest
    save_new(packet/"sources.json", hashes)


def design(packet, p):
    require(p in PAGES and not (packet/"continuations").exists(), "unexpected input")
    text = (packet/f"pages/p{p:03d}.txt").read_text(encoding="utf-8")
    if not eligible(text, p):
        return None
    return choice.render(packet, p, "forward", continuation=False)


def run(packet, out, server, *, plan=False):
    start = time.monotonic()
    work = {p: design(packet, p) for p in PAGES}
    ready = [entry for entry in work.values() if entry]
    print("Planned", len(ready), "requests,", sum(len(e[0]) for e in ready), "decisions,",
          max(len(e[2]["prompt"]) for e in ready), "maximum prompt characters", flush=True)
    if plan:
        return
    if not server.replay:
        server.check()
    seal = {}
    for p, task in work.items():
        rec = choice.send(task, out, p, "forward", server) if task else dict(
            page=p, arm="forward", status="empty", selection={}, calls=[], failures=[])
        rel = f"forward/pages/p{p:03d}.json"
        path = out/rel
        if not path.exists() and not server.replay:
            save_new(path, rec)
        require(decode(path.read_bytes()) == rec, "page differs from replay")
        seal[rel] = sha256(path.read_bytes()).hexdigest()
    frozen = out/"frozen.json"
    if not frozen.exists() and not server.replay:
        save_new(frozen, seal)
    require(decode(frozen.read_bytes()) == seal, "changed seal")
    print("Verified", len(seal), "pages in", round(time.monotonic()-start, 1), "s", flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("stage", "plan", "read", "replay"))
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--data", type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.step == "stage":
        require(a.data and not a.out, "need only the first pass and packet path")
        stage(a.data, a.packet)
    else:
        require(not a.data and a.out, "need only packet and output paths")
        run(a.packet, a.out, choice.Client(a.step == "replay"), plan=a.step == "plan")
