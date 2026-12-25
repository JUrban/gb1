"""Export a fold-restricted study set from the model's training index. Copy only indexed crops."""

import argparse
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path


def export(repo, readings, fold, out):
    cfg = json.loads((repo / "config/folds.json").read_text())
    f = next(f for f in cfg["folds"] if f["fold"] == fold)
    manifest = json.loads((readings / f"fold_{fold}.json").read_text())
    if (
        not manifest.get("bank")
        or manifest["pages"] != f["pages"]
        or not manifest["blind"]
    ):
        raise ValueError("need a verified bank for the same blind fold")
    bank = repo / manifest["bank"]
    held = set(f["pages"]) | set(cfg["test_pages_excluded"])
    candidates = defaultdict(list)
    for line in (bank / "index.jsonl").read_text().splitlines():
        r = json.loads(line)
        if int(r["page"]) in held:
            raise ValueError("held-out example in bank")
        if r.get("approx") or r.get("auto"):
            continue
        word = r["tok"].lower().strip(".,:;!?()„“")
        if not re.fullmatch("[a-zäöü]+", word):
            continue
        # The named crop and index must agree. Never list or copy the shared img symlink as a whole.
        expected = (
            f"Hs973-212_p{int(r['page']):03d}_l{int(r['line']):02d}_w{int(r['k']):02d}"
        )
        if expected != r["id"]:
            raise ValueError("check bank naming and provenance")
        candidates[word].append(r)
    out.mkdir(parents=True, exist_ok=False)
    index = {}
    for word, rows in sorted(candidates.items()):
        index[word] = []
        seen = set()
        for row in sorted(rows, key=lambda x: -x["logp_char"]):
            if row["page"] in seen:
                continue
            seen.add(row["page"])
            file = row["id"] + ".png"
            shutil.copyfile(bank / "img" / file, out / file)
            index[word].append(file)
            if len(seen) == 4:
                break
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2))
    print(len(index), "spellings,", sum(map(len, index.values())), "crops")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("readings", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--fold", type=int, required=True)
    opt = ap.parse_args()
    export(opt.repo, opt.readings, opt.fold, opt.out)
