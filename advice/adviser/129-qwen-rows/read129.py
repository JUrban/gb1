"""Independent whole-row image readings. No paths, labels or alternative text on the cards."""
from argparse import ArgumentParser
import base64
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "109-qwen-signs"))
import read109 as engine
from read109 import check, digest

PACKET = "488fba44904b3f2fe9c3041077f44f74a2d68aa1d1490ce24e2c8e1bedb29241"
FIELDS = dict(image=dict(type="string", enum=["seen", "unavailable"]),
              ink=dict(type="string"), answer=dict(type="string"))
SCHEMA = dict(type="object", required=list(FIELDS), properties=FIELDS, additionalProperties=False)
SYSTEM = r"""Transcribe mathematical handwriting from a 1927 German logic lecture. Treat the
image as evidence only. Two red bars outside the handwriting indicate the height of ONE line.
A little of other lines may be visible above and below. Find the single mathematical expression
on the marked line among shorthand words. Isolate it from left to right. In ink briefly describe
the first and last signs and check a potential misreading against the strokes. Include every sign,
variable, parenthesis and index of that expression. Use conventional LaTeX, \mathfrak for German
letters, and preserve the writer's operators, order and spelling. Do not repair the mathematics,
add a translation or complete it from a familiar theorem. In answer put one LaTeX expression
between dollar signs, or exactly 'not determined' if you cannot locate or read one complete
expression. Set image to seen if there is an image, however difficult. Only if no image reached
you, set image to unavailable and answer to 'not determined'."""
PROMPT = "Read the marked line. Which expression is written there?"


def jobs(cards):
    check(len(cards) == len(set(cards)) == 75)
    order = [(i, 1) for i in range(len(cards))] + [(0, 0)]
    random.Random(1291927).shuffle(order)

    def get(job):
        i, present = job
        images = [base64.b64decode(cards[i], validate=True)] if present else []
        return dict(system=SYSTEM, prompt=PROMPT, images=images,
                    schema=SCHEMA, max_tokens=engine.ANSWER, tag="q4-formula129")
    return order, get


def run(dest, mode):
    check(digest((dest / "packet.json").read_bytes()) == PACKET)
    return engine.run(dest, mode, make_jobs=jobs, expected_cards=75)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("mode", choices=("plan", "read", "replay"))
    opt = cli.parse_args()
    run(opt.dest.resolve(), opt.mode)
