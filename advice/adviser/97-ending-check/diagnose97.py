"""After scoring, check image delivery and terminal answers without exposing a crop or vote."""
import argparse
from collections import Counter
import contextlib
import io
import json
from pathlib import Path
from statistics import median

from PIL import Image

from score97 import PLAN, SIZES, check, decode, digest, parse, run


def describe(root, dest):
    check(digest((dest / "plan.json").read_bytes()) == PLAN)
    blob = (dest / "sizes.json").read_bytes()
    check(digest(blob) == SIZES)
    sizes = decode(blob)["sizes"]
    with contextlib.redirect_stdout(io.StringIO()):
        cases, plan, replies, seal = run(root, dest, "replay")
    dimensions = []
    for case in cases:
        with Image.open(io.BytesIO(case["image"])) as im:
            im.load()
            dimensions.append(im.size)
    tokens = {}
    out = {}
    for job, reply in zip(plan, replies, strict=True):
        view = job["view"]
        summary = out.setdefault(view, dict(visible=Counter(), literal=Counter(), invalid=0))
        v = decode(reply["content"])
        summary["visible"][v["visible"]] += 1
        summary["literal"][v["literal"]] += 1
        summary["invalid"] += parse(reply, view) is None
        n = reply["usage"]["prompt_tokens"]
        check(n == sizes[job["pin"]][0])
        tokens[job["case"], job["reverse"], view] = n
    extra = [tokens[i, j, "ink"] - tokens[i, j, "text"]
             for i in range(len(cases)) for j in (0, 1)]
    check(min(extra) > 0)

    def bounds(values):
        return dict(low=min(values), median=median(values), high=max(values))

    widths, heights = zip(*dimensions)
    return dict(replay=seal, cases=len(cases), usage_checked=len(tokens),
                width=bounds(widths), height=bounds(heights),
                extra_prompt_tokens=bounds(extra), answers=out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(describe(opt.root.resolve(), opt.dest.resolve()), sort_keys=True, indent=2))
