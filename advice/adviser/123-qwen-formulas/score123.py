"""A single answer translated into the same validated TSV and reference checks as 110."""
from argparse import ArgumentParser
import contextlib
import io
import json
import os
from pathlib import Path

import read123 as reader
import score110 as previous
from read110 import check, decode, digest, PAGES

PLAN = "f8fac986d79862684694ed2f464333936b90291f7c0f6cf35572095fdbb4dadc"
SIZES = "1f8c9d6c2a6e7e583e17f6c3bc4a44c160c8a45fda53fb2d14b6fe2ba802d574"


def parse(reply):
    invalid = ("not determined", 0, "Invalid response", True)
    if reply.get("finish") != "stop":
        return invalid
    try:
        v = decode(reply.get("content"))
    except (TypeError, ValueError):
        return invalid
    if type(v) is not dict or set(v) != set(reader.FIELDS) or type(v["answer"]) is not str:
        return invalid
    answer = v.pop("answer").strip()
    if answer in ("nothing", "not determined"):
        v.update(choice=answer, expression="-")
    else:
        v.update(choice="formula", expression=answer)
    return previous.parse(dict(reply, content=json.dumps(v)))


def audit(dest):
    check(digest((dest / "plan.json").read_bytes()) == PLAN)
    check(digest((dest / "sizes.json").read_bytes()) == SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = reader.run(dest, "replay")
    output = previous.evaluate(plan, replies, {name: dest / name for name in PAGES}, parse_reply=parse)
    return dict(plan=PLAN, replay=seal, scores=output)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
