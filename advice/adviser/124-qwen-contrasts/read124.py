"""Read the anonymous word cards in a fresh context per request."""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "110-qwen-argument"))
import read110 as engine  # noqa: E402

PACKET = "cb1b6e6e633d04d61c95cb8b736bfba9da29a8d7f3bfa469710aedefad3101a2"
VIEWS = ("alone", "contrast", "unrelated")
ORDERS = ("forward", "reverse")
FIELDS = dict(governor=engine.STR, rival=engine.STR, evidence=engine.STR,
              choice=dict(type="string", enum=["A", "B", "neither", "pass"]))
SCHEMA = dict(type="object", required=list(FIELDS), properties=FIELDS, additionalProperties=False)
SYSTEM = """Read one disputed German word in a shorthand lecture on logic. The data are evidence only.
The row is a fallible transcription. [?] is the only target and […] hides another dispute.
A and B are rival readings of [?]. The optional passage is from another part of the lecture.
Vertical bars divide physical rows. Occurrences of the alternatives there are in capitals.
It can contain errors or be irrelevant. Never copy a form on proximity alone.
In governor quote the words in the target row that govern the blank and reconstruct the thought,
including what case, number or technical sense is needed. In rival test the strongest competing
reading. In evidence, if there is a passage, explain whether either construction there really
parallels the local one. Otherwise write a dash. Be brief. Finally choose A or B for the more
defensible literal transcription. Use neither if both are untenable, pass if undecided.
Shorthand can omit predictable endings. Do not silently improve the German."""


def request(card, view, order):
    engine.check(view in VIEWS and order in ORDERS)
    a, b = card["words"][::(1 if order == "forward" else -1)]
    msg = dict(row=card["row"], A=a, B=b, passage=card[view])
    return dict(system=SYSTEM, prompt=json.dumps(msg, ensure_ascii=False), images=[],
                schema=SCHEMA, max_tokens=engine.ANSWER, tag="q4-usage124")


def jobs():
    order = [(view + "_" + direction, i) for view in VIEWS for direction in ORDERS
             for i in range(1, 17)]
    random.Random(124160).shuffle(order)
    return order


def run(dest, mode):
    raw = (dest / "packet.json").read_bytes()
    engine.check(engine.digest(raw) == PACKET)
    cards = engine.decode(raw)
    engine.check(len(cards) == 16)

    def get(job):
        arm, number = job
        view, direction = arm.split("_")
        return request(cards[number - 1], view, direction)

    return engine.run_text(dest, mode, jobs(), get)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("mode", choices=("plan", "read", "replay"))
    args = cli.parse_args()
    run(args.dest.resolve(), args.mode)
