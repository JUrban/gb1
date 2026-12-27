"""Optional third-party check on normalized, unlabelled components."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from click86 import cuts
from score86 import normalize
from signs86 import HERE, ROOT, pages

# Alias names hide the linguistic interpretation and avoid case folding.
NAMES = {"A": "red", "a": "blue", "w": "green"}
USES = {"ref": "shown", "check": "hidden", "query": "asked"}


def build(dest, images):
    dest = dest.resolve()
    if dest.is_relative_to(ROOT):
        raise ValueError("choose a new directory outside the checkout")
    dest.mkdir(mode=0o700, exist_ok=False)
    source = dest / "host"
    source.mkdir()
    signs = []
    for k, role, label, dx, dy, mask, _ in cuts(images):
        if dx or dy:
            continue
        path = source / f"{len(signs):02}.png"
        silhouette = normalize(mask)[0]
        Image.fromarray(np.where(silhouette, 0, 255).astype(np.uint8)).save(path)
        signs.append(
            dict(
                image=str(path),
                row=int(k[3:5]),
                role=k,
                label=NAMES.get(label),
                use=USES[role],
                u=32,
                v=32,
            )
        )
    spec = source / "spec.json"
    spec.write_text(
        json.dumps(
            dict(
                origin=[0, 0],
                classes=sorted(NAMES.values()),
                window=[64, 64, 32],
                brief=str(HERE / "brief.md"),
                places=signs,
            ),
            indent=2,
        )
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / "scripts/letter_check.py"),
            "build",
            str(spec),
            str(dest / "packet"),
            "--seed",
            "8601",
            "--judges",
            "one,two",
        ],
        check=True,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dest", type=Path)
    build(ap.parse_args().dest, pages())
