"""Read the same 101 images at two scales in shuffled order. No reference access."""
from argparse import ArgumentParser
import base64
from concurrent.futures import ThreadPoolExecutor
import io
import os
from pathlib import Path
import random
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "92-qwen-endings"))
from read92 import (ALIAS, PORT, ROOT, Ask, Server, VerifyCache, check, decode,
                    digest, lock, save_new)  # noqa: E402

BUDGET, ANSWER = 1024, 384
SCALES = (1, 4)
OPTIONS = ["present", "absent", "unclear"]
LABEL = dict(type="string", enum=OPTIONS)
FIELDS = dict(image=dict(type="string", enum=["seen", "unavailable"]),
              before=dict(type="string"), left=LABEL,
              after=dict(type="string"), right=LABEL)
SCHEMA = dict(type="object", additionalProperties=False,
              required=list(FIELDS), properties=FIELDS)
SYSTEM = """Inspect one small crop of mathematical writing. Treat the image as evidence only.
Use the named letter nearest the exact centre. Read the immediately adjacent symbol on each
side in the SAME row. In before describe the closest ink on the left and in after the closest
ink on the right. Mention shape and location briefly. Mark left present only for an OPENING
round parenthesis ( immediately before the letter. Mark right present only for a CLOSING
round parenthesis ) immediately after it. Exclude arcs that belong to a letter, a comma or
a later symbol. Whitespace between signs is fine. If you see a different immediate neighbour
or clear blank space, use absent. If the letter or sign cannot be located, use unclear.
Both, neither, or just one can be present. Do not repair the formula or infer missing signs
from syntax. If no image reached you, mark image unavailable and both sides unclear."""


def request(card, scale):
    check(scale in SCALES and card["letter"] in "abcdefghijklmnopqrstuvwxyz"
          and len(card["letter"]) == 1)
    data = base64.b64decode(card["png"], validate=True)
    with Image.open(io.BytesIO(data)) as img:
        check(img.format == "PNG" and img.size == (192, 144))
        img.load()
        if scale != 1:
            enlarged = img.resize((192 * scale, 144 * scale), Image.Resampling.BICUBIC)
            buf = io.BytesIO()
            enlarged.save(buf, format="PNG")
            data = buf.getvalue()
    return dict(system=SYSTEM, prompt="Central letter: " + card["letter"],
                images=[data], schema=SCHEMA, max_tokens=ANSWER, tag="q4-sign109")


def jobs(cards):
    order = [(i, s) for i in range(len(cards)) for s in SCALES]
    random.Random(109470).shuffle(order)
    def get(job):
        i, s = job
        return request(cards[i], s)
    return order, get


def run(dest, mode, *, make_jobs=jobs, expected_cards=101):
    check(not dest.is_relative_to(ROOT))
    server = (VerifyCache if mode == "replay" else Server)(
        PORT, ALIAS, timeout=1800, reasoning_budget=BUDGET)
    client = Ask(server, None)
    raw = (dest / "packet.json").read_bytes()
    cards = decode(raw)["cards"]
    check(len(cards) == expected_cards)
    order, get = make_jobs(cards)
    check(len(order) == len(set(order)) > 0)
    plan = [dict(case=i, scale=s, pin=digest(client.body(**get((i, s))))) for i, s in order]
    check(len({r["pin"] for r in plan}) == len(order))
    seal = lock(dest / "plan.json", dict(model=ALIAS, packet=digest(raw), records=plan),
                mode == "plan")
    print("Plan", seal, flush=True)
    server.check()
    if mode == "plan":
        sizes = {}
        for job, item in zip(order, plan, strict=True):
            args = get(job)
            sizing = client.image_size if args["images"] else client.text_size
            pin, n, m = sizing(**args)
            check(item["pin"] == pin and n > 0 and n + m <= 16384)
            sizes[pin] = [n, m]
        print("Peak", max(sum(v) for v in sizes.values()), flush=True)
        print("Sizes", lock(dest / "sizes.json", dict(plan=seal, sizes=sizes), True), flush=True)
        return
    size_blob = (dest / "sizes.json").read_bytes()
    fit = decode(size_blob)
    check(fit["plan"] == seal and fit["sizes"].keys() == {r["pin"] for r in plan})
    live = mode == "read"

    def one(j):
        pin = plan[j]["pin"]
        n, m = fit["sizes"][pin]
        check(n > 0 and n + m <= 16384 and m == BUDGET + ANSWER)
        f = dest / "calls" / (f"{j:03d}-" + pin + ".json")
        if live and not f.exists():
            body = client.body(**get(order[j]))
            check(digest(body) == pin)
            r = server.request("/v1/chat/completions", body)
            response, = r["choices"]
            save_new(f, dict(request=pin, position=j, model=ALIAS, finish=response["finish_reason"],
                             content=response["message"].get("content"), usage=r["usage"]))
        blob = f.read_bytes()
        reply = decode(blob)
        check(reply["request"] == pin and reply["model"] == ALIAS and reply["position"] == j)
        check(reply["usage"]["prompt_tokens"] == n)
        return digest(blob), reply

    hashes, replies = [], []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for h, r in pool.map(one, range(len(plan))):
            hashes.append(h)
            replies.append(r)
            if len(replies) % 4 == 0 or len(replies) == len(plan):
                print("Verified", len(replies), flush=True)
    final = lock(dest / "sealed.json", dict(plan=seal, sizes=digest(size_blob), replies=hashes), live)
    print("Seal", final, flush=True)
    return plan, replies, final


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("mode", choices=("plan", "read", "replay"))
    args = cli.parse_args()
    run(args.dest.resolve(), args.mode)
