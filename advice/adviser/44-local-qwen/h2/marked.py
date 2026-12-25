"""One independently marked row per request, in two conditions. No reader access to a key."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import re
import time

from read import ALIAS, PORT, SYSTEM, Ask, Reader, Truncated, decode, restore, save_new
from qwen_local import encoded, VerifyCache

ROOT = Path(__file__).resolve().parents[4]
PACKET = "7c89a7f432abe0ddbf8446451e5016bdf5550131895ede71b3d1377574a865f7"
ARMS = ("brief", "sheet")
COUNTS = {65: (11, 25), 23: (7, 8), 30: (8, 12), 41: (9, 12), 63: (6, 9), 17: (5, 10)}


def instructions(name):
    text = (ROOT / "config/h6" / name).read_text(encoding="utf-8")
    if "@" in text:
        raise ValueError("Ambiguous command transport")
    return text.replace(chr(92), "@")


BRIEF = instructions("brief.md").split("Rules:", 1)[1].split("* If you", 1)[0].strip()
ADVICE = instructions("brief_sheet.md").strip()


def schema(n):
    if type(n) is not int or n < 1:
        raise ValueError("Invalid number of marks")
    return {"type": "object", "additionalProperties": False, "required": ["expressions"],
            "properties": {"expressions": {"type": "array", "items": {"type": "string"},
                                           "minItems": n, "maxItems": n}}}


def guide():
    path = ROOT / "config/notation"
    text = (path / "notation.md").read_text(encoding="utf-8")
    if "@" in text:
        raise ValueError("Ambiguous transport in examples")
    return text.replace(chr(92), "@"), [(path / f"notation_{i}.png").read_bytes() for i in [1, 2]]


def present(q, target, arm, examples):
    if arm not in ARMS:
        raise ValueError("Unknown condition")
    n, words = q["n"], q["words"]
    if re.findall(r"¤(\d+)", words) != list(map(str, range(1, n+1))):
        raise ValueError("Mismatched positions")
    prompt = ("Read formulas in the central row only. Ignore neighbouring rows. "
              "The prose is German shorthand and is supplied below. "
              "Use TeX without dollar signs and replace EVERY command backslash with @.\n"
              + BRIEF)
    images = []
    if arm == "sheet":
        text, samples = examples
        prompt += ("\nThe first two images are notation_1.png and notation_2.png.\n"
                   + ADVICE + "\nHere is notation.md\n" + text)
        images.extend(samples)
    if len(target) == 1:
        prompt += "\nOnly the LAST image is the target."
    elif len(target) == 2:
        prompt += ("\nThe LAST TWO images are the left and right halves of ONE target row. "
                   "They overlap. Read the central row once, without repeating the overlap.")
    else:
        raise ValueError("Invalid target image count")
    prompt += (f"\nTarget row with {n} marks\n{words}\nReturn exactly {n} strings in "
               "the expressions array, one per numbered ¤ in order. Use ? for an unreadable "
               "formula. Do not include the mark, surrounding words, or commentary.")
    return prompt, images + target


def parse(answer, n):
    if not isinstance(answer, dict) or set(answer) != {"expressions"}:
        raise ValueError("Unexpected fields")
    expr = answer["expressions"]
    if not isinstance(expr, list) or len(expr) != n or not all(isinstance(s, str) for s in expr):
        raise ValueError("Misaligned response")
    return restore(expr, "at")


def cases(packet):
    raw = (packet / "packet.json").read_bytes()
    if sha256(raw).hexdigest() != PACKET:
        raise ValueError("Packet changed")
    rows = decode(raw)
    if {q["page"] for q in rows} != set(COUNTS) or len({(q["page"], q["row"]) for q in rows}) != 46:
        raise ValueError("Unexpected rows")
    examples = guide()
    jobs = []
    for p, counts in COUNTS.items():
        subset = [q for q in rows if q["page"] == p]
        if (len(subset), sum(q["n"] for q in subset)) != counts:
            raise ValueError("Unexpected page size")
        for q in subset:
            i = q["row"]
            target = [(packet / f"p{p:03d}.{i:02d}_{part}.png").read_bytes()
                      for part in "ab"[:len(q["sha256"])]]
            if [sha256(raw).hexdigest() for raw in target] != q["sha256"]:
                raise ValueError("Changed image")
            for arm in ARMS:
                prompt, images = present(q, target, arm, examples)
                record = dict(page=p, row=i, arm=arm, n=q["n"], digest=q["sha256"])
                jobs.append((record, prompt, images))
    return sorted(jobs, key=lambda x: sha256(encoded(x[0])).digest())


def one(base, client, job):
    record, prompt, images = job
    n = record["n"]
    tag = "marked/{arm}/{page:03d}/{row:02d}".format(**record)
    identity = [record, SYSTEM, prompt, schema(n), client.reasoning_budget,
                [sha256(raw).hexdigest() for raw in images]]
    key = sha256(encoded(identity)).hexdigest()
    marker, failure = (base / name / (key+".json") for name in ("retries", "failures"))
    if marker.is_file() and decode(marker.read_bytes()) != {"retry": key}:
        raise ValueError("Invalid retry")
    if not failure.exists():
        ask = Ask(client, base / "requests")
        for ceiling in (1024, 2048):
            if ceiling == 1024 and marker.exists():
                continue
            try:
                reply = ask(system=SYSTEM, prompt=prompt, images=images,
                            schema=schema(n), max_tokens=ceiling, tag=tag)
            except Truncated:
                if isinstance(client, VerifyCache):
                    raise
                if ceiling == 1024:
                    save_new(marker, {"retry": key})
                else:
                    save_new(failure, {"failed": key})
                continue
            return dict(record, key=key, call=ask.calls[0], ceiling=ceiling, expressions=parse(reply, n))
    if not marker.is_file() or decode(failure.read_bytes()) != {"failed": key}:
        raise ValueError("Unverified failure")
    return dict(record, key=key, call=None, expressions=["?"]*n, failure="truncated_twice")


def study(packet, out, mode):
    start = time.monotonic()
    jobs = cases(packet)
    if mode == "prepare":
        print("Requests", len(jobs), "positions", sum(job[0]["n"] for job in jobs))
        return
    client = (VerifyCache if mode == "replay" else Reader)(PORT, ALIAS, reasoning_budget=512)
    client.check()
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(lambda job: one(out, client, job), jobs))
    path = out / "frozen.json"
    if mode == "read" and not path.exists():
        save_new(path, rows)
    if decode(path.read_bytes()) != rows:
        raise ValueError("Replay mismatch")
    print(f"Verified {len(rows)} responses in {time.monotonic()-start:.1f} s")
    return rows


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=("prepare", "read", "replay"))
    ap.add_argument("--packet", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    study(args.packet, args.out, args.step)
