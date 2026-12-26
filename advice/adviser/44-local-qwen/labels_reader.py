"""One fixed replacement prompt with shorter labels. No earlier choices or evaluation inputs."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from compact_labels import compress
from no_default import choice, execute, require

ARM = "labels"


def edit(job, server):
    smaller, _, _, _ = compress(job)
    first, options, request = smaller
    req = dict(request, tag=request["tag"].replace("choice/forward/", "choice/labels/"))
    require(req["tag"].startswith("choice/labels/") and smaller[:2] == job[:2], "Wrong reader")
    ask = choice.Ask(server, None)
    digests = {limit: sha256(ask.body(**dict(req, max_tokens=limit))).hexdigest() for limit in (768, 1536)}
    return (first, options, req), digests


def run(packet, out, server, *, size=False):
    return execute(packet, out, server, ARM, edit, size=size, timed=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("size", "read", "replay"))
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    run(a.packet, a.out, choice.Client(a.step == "replay"), size=a.step == "size")
