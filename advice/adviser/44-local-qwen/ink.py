"""Generate three additional optical readings of the same pixels. No scoring here."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time

import cv2
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from autoalign import line_logprobs, load_model
from htr.evaluate import greedy_text
from htr.read_pages import model_heldout
from qwen_text import page_rows

DEV = (30, 53, 89, 118)
VIEWS = ("replay", "shift", "narrow", "wide")
NOTE = """
The additional raw-shift, raw-narrow and raw-wide strings, where present, are readings by
the same optical network after shifting the line one pixel or making it slightly narrower or wider.
Use them like raw. They are noisy views of the same ink. Do not count agreement as independent votes.
"""


def views(im):
    h, w = im.shape
    if h != 96:
        raise ValueError(f"Expected height 96, got {h}")
    return (im, np.pad(im, ((0, 0), (1, 0))),
            *(cv2.resize(im, (round(w * factor), h), interpolation=cv2.INTER_LINEAR)
              for factor in (.96, 1.04)))


def add_evidence(block, extra):
    """Preserve all original bytes except for lines inserted after raw."""
    lines = block.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("  raw "):
            seen = {line.partition(":")[2].strip()}
            shown = []
            for view in VIEWS[1:]:
                reading = extra[view]
                if reading and reading not in seen:
                    shown.append(f"  raw-{view} : {reading}")
                    seen.add(reading)
            return "\n".join(lines[:i+1] + shown + lines[i+1:])
    raise ValueError("Missing raw reading")


def generate(base, run):
    cv2.setNumThreads(1)
    torch.set_num_threads(4)
    if not torch.version.hip or not torch.cuda.is_available():
        raise RuntimeError("Use PyTorch with ROCm")
    ckpt = base / "models/f2_joint_a1_p1r6z_s1/last.pt"
    held = model_heldout(str(ckpt))
    if not set(DEV).issubset(held):
        raise ValueError("Development pages must be held out")
    model = load_model(str(ckpt), "cuda")
    if model.hstride != 2:
        raise ValueError("Expected A1 stride of two")
    info = dict(device=torch.cuda.get_device_name(), torch=str(torch.__version__), hip=torch.version.hip,
                sha256=hashlib.sha256(ckpt.read_bytes()).hexdigest(), cv2=cv2.__version__, views=VIEWS)
    source = run / "page/passes/text"
    dest = run / "ink/passes/text"
    (dest / "pages").mkdir(parents=True)
    (dest / "answers").mkdir()
    instructions = (source / "INSTRUCTIONS.md").read_text()
    (dest / "INSTRUCTIONS.md").write_text(NOTE.strip() + "\n\n" + instructions)
    rows = []
    torch.cuda.synchronize()
    start = time.monotonic()
    with tempfile.TemporaryDirectory(dir=run) as tmp:
        for page in DEV:
            name = f"p{page:03d}"
            text = (source / f"pages/{name}.txt").read_text()
            blocks = page_rows(text, page)
            paths = []
            for key, block in blocks.items():
                if "[not read by the recogniser" in block:
                    continue
                path = base / "data/lines" / name / f"l{key}.png"
                im = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
                if im is None:
                    raise FileNotFoundError(path)
                row = dict(page=page, line=int(key), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                for tag, pixels in zip(VIEWS, views(im), strict=True):
                    fn = str(Path(tmp) / f"{name}-{key}-{tag}.png")
                    if not cv2.imwrite(fn, pixels):
                        raise OSError(fn)
                    paths.append(fn)
                rows.append(row)
            values = [greedy_text(lp.cpu().numpy()) for lp in line_logprobs(model, paths, bs=1)]
            this = [r for r in rows if r["page"] == page]
            if len(values) != len(VIEWS) * len(this):
                raise ValueError("Missing optical output")
            for i, r in enumerate(this):
                r.update(zip(VIEWS, values[4*i:4*i+4], strict=True))
                block = blocks[f"{r['line']:02d}"]
                text = text.replace(block, add_evidence(block, r), 1)
            (dest / f"pages/{name}.txt").write_text(text)
            print(name, len(this), "strips", round(time.monotonic() - start, 2), "s", flush=True)
    info.update(seconds=round(time.monotonic() - start, 3), peak_bytes=torch.cuda.max_memory_allocated())
    print(json.dumps(info))
    (run / "ink/views.json").write_text(json.dumps(dict(info=info, rows=rows), ensure_ascii=False))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--base", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path, required=True, help="directory made with prepare.py start")
    a = ap.parse_args()
    generate(a.base, a.out)
