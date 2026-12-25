"""Audit the A1 bank sentence sampling pool without opening target photographs or printing text."""

import contextlib
import csv
import hashlib
import io
import json
import runpy
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


def photos(root):
    # Raw bytes only. No image decoding. The supplied originals are elsewhere.
    sources = {
        name: sha
        for sha, name in (
            r.split("  ", 1)
            for r in (root / "SOURCES.sha256").read_text().splitlines()
            if r
        )
    }
    out = {}
    hashes = set()
    for path in sorted((root / "photos").glob("*/MANIFEST.tsv")):
        with path.open() as f:
            items = list(csv.DictReader(f, delimiter="\t"))
        assert len(items) == len({r["file"] for r in items})
        for row in items:
            p = path.parent / row["file"]
            assert p.stat().st_size == int(row["bytes"])
            assert hashlib.sha256(p.read_bytes()).hexdigest() == row["sha256"]
            assert (
                sources[str(p.relative_to(root / "photos"))]
                == row["sha256_of_original"]
            )
            hashes.add(row["sha256"])
        out[path.parent.name] = {
            "files": len(items),
            "orientation_tags": dict(
                sorted(Counter(r["orientation"] for r in items).items())
            ),
        }
    assert sorted(x["files"] for x in out.values()) == [33, 61, 68]
    return {"manifests": out, "unique_copy_hashes": len(hashes)}


def sampler(path, folder, deny=False):
    """Run just the pure lm_sentences helper, with a temporary data/lm and no GPU imports."""

    def read_only(p, encoding):
        assert str(p) in (
            "/project/data/lm/bernays_1927.txt",
            "/project/data/lm/bernays_2930.jsonl",
        )
        if deny and str(p).endswith("_1927.txt"):
            raise AssertionError("attempted to open 1927")
        return (folder / Path(p).name).open(encoding=encoding)

    # Only the sampler is used. Supply stubs for unrelated image and training imports.
    data = SimpleNamespace(Dataset=object, IterableDataset=object)
    modules = {
        "cv2": object(),
        "numpy": object(),
        "torch": SimpleNamespace(utils=SimpleNamespace(data=data)),
        "torch.utils.data": data,
        "htr.data": SimpleNamespace(augment=None),
        "htr.aug2": SimpleNamespace(augment2=None, thickness=None),
    }
    with patch.dict(sys.modules, modules):
        return runpy.run_path(str(path), init_globals={"open": read_only})[
            "lm_sentences"
        ]


def audit(root, training_args=None):
    sys.path.insert(0, str(root / "src"))
    import lmtext

    dev = {30, 53, 89, 118}
    held = (
        set(json.loads((root / "config/folds.json").read_text())["test_pages_excluded"])
        | dev
    )
    synth, bank, bs = 0.35, 0.8, 24
    units = None
    if training_args:
        args = json.loads(training_args.read_text())
        extra = {int(x) for x in (args.get("heldout") or "").split(",") if x}
        held = (
            extra
            if args.get("all_pages")
            else held
            | extra
            | {int(x) for x in (args.get("eval_pages") or "").split(",") if x}
        )
        synth = float(args["synth"])
        bank = float(args["bank_prob"]) if args["bank"] else 0
        units = bool(args.get("units"))
        bs = int(args["bs"])
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        shutil.copyfile(root / "PB-MathLog27-30.tex", base / "PB-MathLog27-30.tex")
        with (
            patch.object(lmtext, "ROOT", str(base)),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            lmtext.main()
        folder = base / "data/lm"
        previous = [
            s.split()
            for s in (folder / "bernays_1927.txt").read_text().splitlines()
            if s.split()
        ]
        target = [
            s.split()
            for row in (folder / "bernays_2930.jsonl").read_text().splitlines()
            for item in [json.loads(row)]
            if not held.intersection(item["pages"])
            for s in item["text"].splitlines()
            if s.split()
        ]
        all_rows = sampler(root / "src/htr/synth.py", folder)(held)
        assert all_rows == target + previous
        share = len(previous) / len(all_rows)
        return {
            "source": "args.json with stock sampler"
            if training_args
            else "example recipe, not a checkpoint inspection",
            "held_2930": sorted(held),
            "synth_probability": synth,
            "bank_probability": bank,
            "uses_external_units": units,
            "bank_sequence_pool_2930": len(target),
            "bank_sequence_pool_1927": len(previous),
            "pool_share_1927": share,
            "bank_first_attempt_1927": 0.8 * share,
            "batch_size": bs,
            "expected_1927_first_attempts_per_step": bs * synth * bank * 0.8 * share,
        }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("--training-args", type=Path)
    parser.add_argument("--check-manifests", action="store_true")
    args = parser.parse_args()
    root = args.repo.resolve()
    data = {"sampler": audit(root, args.training_args)}
    if args.check_manifests:
        data.update(photos(root))
    print(json.dumps(data, indent=2))
