"""Count the exact planned comparison bodies on a loopback server without generating answers."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import h15
import h15c
import h19_read
import h20_read
import rival_control
from qwen_local import ALIAS, PORT, Ask, Server, encoded

PANELS = {"control": 680, "h15": 528, "h15c": 264, "h19": 528, "h20": 324}
EXPECTED = {
    "h19": "ab8d28ff209611faf9dc57aa288f212e4e31abac0dd58c9e8a6e403578a1e909",
    "h20": "44f9a1b1b85c72e3d19ddea5d60e1f91e789bdadabdc5bfac20cf920a9fb9262",
}


def requests(panel, packet):
    if panel == "control":
        source = rival_control.reader
        jobs = rival_control.paired(source.jobs(packet, packet))
        for _, prompt, frames in jobs:
            yield dict(system=source.SYSTEM, prompt=prompt, images=frames, schema=source.SCHEMA,
                       max_tokens=64, tag="preflight")
    elif panel in ("h15", "h15c"):
        for _, prompt, frames in (h15 if panel == "h15" else h15c).cases(packet):
            yield dict(system=h15.SYSTEM, prompt=prompt, images=frames, schema=h15.SCHEMA,
                       max_tokens=48, tag="preflight")
    else:
        extra = dict(expected=h20_read.PACKET, count=81) if panel == "h20" else {}
        for _, request in h19_read.cases(packet, **extra):
            yield request


def measure(server, jobs, retry=None):
    server.check()
    window = server.request("/props")["default_generation_settings"]["n_ctx"]
    if type(window) is not int or window <= 0:
        raise ValueError("Invalid context")
    ask = Ask(server, None)
    digests, repeated = [], {}
    images = total = longest = required = visual = 0
    for request in jobs:
        frames = request["images"]
        size = ask.image_size if frames else ask.text_size
        key, count, limit = size(**request)
        if repeated.setdefault(key, count) != count:
            raise ValueError("Unstable count")
        digests.append(key)
        total += count
        longest = max(longest, count)
        images += len(frames)
        visual += bool(frames)
        if retry is not None:
            _, extra, allowance = size(**dict(request, max_tokens=retry))
            if allowance <= limit or count != extra:
                raise ValueError("Inconsistent retry")
            limit = allowance
        required = max(required, count+limit)
    if not digests:
        raise ValueError("Empty packet")
    return dict(requests=len(digests), unique=len(repeated), image_requests=visual, images=images,
                ordered_sha256=sha256(encoded(digests)).hexdigest(), context_per_slot=window,
                prompt_tokens=total, longest_prompt=longest, required=required, minimum_spare=window-required)


def audit(panel, packet):
    control = panel == "control"
    budget = rival_control.reader.BUDGET if control else 0
    server = Server(PORT, ALIAS, reasoning_budget=budget)
    data = measure(server, requests(panel, packet), retry=256 if control else None)
    if data["requests"] != PANELS[panel] or (panel in EXPECTED and data["ordered_sha256"] != EXPECTED[panel]):
        raise ValueError("Unexpected roster or order")
    return data


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("panel", choices=PANELS)
    p.add_argument("packet", type=Path)
    result = audit(**vars(p.parse_args()))
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["minimum_spare"] < 0:
        raise SystemExit("Oversized request")
