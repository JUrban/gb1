"""Fresh adapted language model from a private fold projection."""
from collections import Counter, defaultdict
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import re
import sys
from unittest.mock import patch

from project_fold import CODE, RESERVED, digest, require, sets, write
from htr.charset import normalize
from lm.build import sentences
import lm.build_adapted as adapted
from lm.ngram import KN, Mix

TEXT = "data/lm/bernays_2930.jsonl"


def inputs(folder):
    require(os.environ.get("GB_NO_1927") == "1" and not os.environ.get("GB_1927_PART"), "Exclusion flag")
    m = json.loads((folder/"projection.json").read_bytes())
    train, targets = sets(json.loads((CODE/"config/folds.json").read_bytes()), m["fold"])
    require(m["train"] == sorted(train) and m["targets"] == sorted(targets) and
            m["heldout"] == sorted(targets | RESERVED), "Unexpected roster")
    require(set(m["files"]) == {TEXT, "lines.json", "bank/index.jsonl"} and
            all(digest(folder/k) == v for k, v in m["files"].items()), "Changed projection")
    with (folder/TEXT).open(encoding="utf-8") as f:
        blocks = list(map(json.loads, f))
    require(len(blocks) == m["templates"] and all(r["pages"] and set(r["pages"]) <= train for r in blocks)
            and {p for r in blocks for p in r["pages"]} == train, "Wrong template sources")
    return m, blocks


def vocabulary(root):
    """External parts of lm.build only. No in-domain lexicon is loaded."""
    lex = defaultdict(set)
    def add(words, label):
        for w in words:
            if re.fullmatch(r"[a-zäöü]+", w):
                lex[w].add(label)
    freqs = Counter()
    with (root/"data/ext/freq/de_full.txt").open(encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if len(p) == 2 and p[1].isdigit():
                w = normalize(p[0])
                if re.fullmatch(r"[a-zäöü]+", w):
                    freqs[w] += int(p[1])
    add((w for w, _ in freqs.most_common(250000)), "general")
    with (root/"data/ruess/pairs.jsonl").open(encoding="utf-8") as f:
        add((normalize(r["word"]) for r in map(json.loads, f)
             if r.get("grade") in ("A", "B") and r.get("word")), "ruess")
    wc = Counter()
    with (root/"data/ext/dewiki/articles.jsonl").open(encoding="utf-8") as f:
        for r in map(json.loads, f):
            for s in sentences(r["text"]):
                wc.update(s)
    add((w for w, c in wc.items() if c >= 2), "wiki")
    wc = Counter()
    for path in sorted((root/"data/agents/logic_texts/text").glob("*.txt")):
        for s in sentences(re.sub(r"(?<=[.!?;:]) ", "\n", path.read_text(encoding="utf-8", errors="replace"))):
            wc.update(s)
    require(wc and freqs, "Missing external material")
    add((w for w, c in wc.items() if c >= 2), "logic")
    return {w: sorted(v) for w, v in lex.items()}


def checked(folder, out, m, blocks):
    model = Mix.load(str(out/"lm.pkl"))
    lex = json.loads((out/"lexicon.json").read_bytes())
    info = json.loads((out/"info.json").read_bytes())
    require(info["heldout"] == m["heldout"] and info["with_1927"] is False
            and not info["part_1927"] and len(model.models) == 3, "Unexpected language sources")
    examples = [s for r in blocks for s in sentences(r["text"])]
    source = {w for s in examples for w in s if adapted.WORD.fullmatch(w)}
    require({w for w, origins in lex.items() if "b2930" in origins} == source and
            all(set(origins) <= {"general", "wiki", "ruess", "logic", "b2930"} for origins in lex.values()),
            "Unexpected lexicon attribution")
    expected = KN(3).train(examples, set(lex) | adapted.SYMBOLS | {"</s>", "<unk>"})
    require(model.models[0].c == model.models[1].c == expected.c, "Different in-domain counts")
    require(info["background_tokens"] > 0 and digest(out/"decoder.json") == digest(CODE/"config/decoder.json"),
            "Missing background or wrong decoder")
    return dict(fold=m["fold"], heldout=m["heldout"], sentences=len(examples), domain=len(source),
                background_tokens=info["background_tokens"], vocabulary=len(lex), projection=digest(folder/"projection.json"),
                files={p:digest(out/p) for p in ("lm.pkl", "lexicon.json", "info.json", "decoder.json")})


def build(root, folder, out):
    m, blocks = inputs(folder)
    out.mkdir(mode=0o700)
    for rel in ("data/ext/dewiki/articles.jsonl", "data/agents/logic_texts"):
        dest = folder/rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.is_symlink():
            dest.symlink_to(root/rel)
        require(dest.resolve(strict=True) == (root/rel).resolve(strict=True), "Different background")
    ex = out/"external"
    ex.mkdir()
    write(ex/"lexicon.json", vocabulary(root))
    args = ["build_adapted.py", "--out", str(out), "--heldout", ",".join(map(str, m["heldout"])),
            "--lexicon-from", str(ex)]
    with patch.object(adapted, "ROOT", str(folder)), patch.object(sys, "argv", args):
        adapted.main()
    (out/"decoder.json").write_bytes((CODE/"config/decoder.json").read_bytes())
    record = checked(folder, out, m, blocks)
    write(out/"receipt.json", record)
    return record


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=Path("/project"))
    cli.add_argument("--folder", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--verify", action="store_true")
    a = cli.parse_args()
    if a.verify:
        result = checked(a.folder, a.out, *inputs(a.folder))
        require(result == json.loads((a.out/"receipt.json").read_bytes()), "Receipt mismatch")
    else:
        result = build(a.root.resolve(), a.folder.resolve(), a.out.resolve())
    print({k:result[k] for k in ("fold", "sentences", "domain", "background_tokens", "vocabulary")})
