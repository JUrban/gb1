"""Reconstruct seven more scored pages. Respect the earlier S record at IMG_1144."""

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "18-ownership"))
from reconstruct import ROOT, cv2, extract

EXTRA = (12, 14, 15, 16, 78, 91, 104)


def make(folder, pages=EXTRA):
    names = json.loads((ROOT / "annotations/ms1927/mapping.json").read_text())["pages"]
    lookup = {p: n for n, p in names.items() if p in pages}
    if set(lookup) != set(pages):
        raise ValueError("check map")
    folder.mkdir(parents=True, exist_ok=False)
    cv2.setNumThreads(1)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        for ph in sorted({n.rsplit("_", 1)[0] for n in lookup.values()}):
            data = extract(
                ROOT / "photos/PB-Vorl1927" / (ph + ".jpeg"),
                tmp,
                single=ph + "_S" in lookup.values(),
            )
            by = {Path(r.out).stem: Path(r.out) for r in data}
            for p, n in lookup.items():
                if n.startswith(ph + "_"):
                    shutil.move(by[n], folder / f"p{p:03d}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    make(ap.parse_args().out)
