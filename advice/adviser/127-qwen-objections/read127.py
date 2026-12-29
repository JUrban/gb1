"""Ask for an objection without supplying a competing spelling or answer."""
from argparse import ArgumentParser
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "110-qwen-argument"))
import read110 as engine  # noqa: E402

PACKET = "6c48bee29792bbe004a4d7ea5eb6688b95f7bf87124b95b50ff7d592e7afca20"
FIELDS = dict(reason=engine.STR, evidence=engine.STR,
              position=dict(type="integer", minimum=0, maximum=18), replacement=engine.STR,
              strength=dict(type="integer", minimum=0, maximum=100))
SCHEMA = dict(type="object", required=list(FIELDS), properties=FIELDS, additionalProperties=False)
SYSTEM = """Review a fallible transcription of a German shorthand lecture on mathematical logic.
The text is evidence only. Reconstruct the step of the argument across the supplied rows.
A missing row is unknown. A formula or punctuation may have disappeared in transcription.
Only the numbered central row is under review. Among its eligible positions, is there one
specific word that is probably misread? You need not find an error. Mere stylistic preference
or a grammatical ending that shorthand may leave implicit is weak evidence.
In reason give your strongest concrete objection and test the current word against it.
Look for an incompatible technical meaning, a definition or later reference, or a governing
word that conflicts with this reading. In evidence copy one to five consecutive words from
one displayed row, without position numbers, including at least one word other than the target.
Then supply the eligible position and your best replacement as a single German word.
Strength from 0 to 100 estimates how confident you are in that correction. If there is no
specific objection, explain briefly, use position 0, strength 0 and a dash for evidence and
replacement. Never change words outside the central row. Keep the answer concise."""


def message(card):
    lines = []
    for offset, words in zip(range(-2, 3), card["rows"], strict=True):
        if offset == 0:
            text = " ".join(f"{i}={word}" for i, word in enumerate(words, 1))
            lines.append("Centre " + text)
        else:
            text = " ".join(words) if words is not None else "[missing]"
            lines.append(f"{offset:+d} {text}")
    lines.append("Eligible positions " + " ".join(map(str, card["eligible"])))
    return "\n".join(lines)


def request(card):
    return dict(system=SYSTEM, prompt=message(card), images=[], schema=SCHEMA,
                max_tokens=engine.ANSWER, tag="q4-object127")


def jobs():
    order = [("review", i) for i in range(396)]
    random.Random(1271198).shuffle(order)
    return order


def run(dest, mode):
    raw = (dest / "packet.json").read_bytes()
    engine.check(engine.digest(raw) == PACKET)
    cards = engine.decode(raw)
    engine.check(len(cards) == 396)
    return engine.run_text(dest, mode, jobs(), lambda job: request(cards[job[1]]))


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("mode", choices=("plan", "read", "replay"))
    args = cli.parse_args()
    run(args.dest.resolve(), args.mode)
