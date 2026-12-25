"""One digit per vertical comparison, with no gallery access during inference."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import math
from pathlib import Path
import time

from abstain import groups, match
from single import render
from qwen_local import encoded, image_part

N = 1888
PROMPT = """Are these two signs handwritten occurrences of the same word? Consider the stroke shapes,
turns, relative lengths, and placement of small marks. Allow natural variation in the same hand.
Answer with a single digit: 1 for the same word, 0 for different words."""


def design(gallery):
    cases = []
    for part, sets in (("cal", match.pairs(gallery)), ("eval", groups(gallery))):
        for group, items in enumerate(sets):
            for i, (_, query) in enumerate(items):
                for j in range(len(items)):
                    example = items[(i + j) % len(items)][0]
                    for swap in (False, True):
                        cases.append(dict(part=part, group=group, query=query, example=example,
                                          offset=j, swap=swap))
    if len(cases) != N:
        raise ValueError("Unexpected group count")
    return sorted(cases, key=lambda x: sha256(encoded(x)).digest())


def prepare(gallery, dest):
    cases = design(gallery)
    folder = dest / "sheets"
    folder.mkdir(parents=True)
    for i, case in enumerate(cases):
        data = render(gallery, case)
        (folder / f"{i:04d}.png").write_bytes(data)
        case["digest"] = sha256(data).hexdigest()
    if len({c["digest"] for c in cases}) != len(cases):
        raise ValueError("Identical rendered comparisons")
    match.save_new(dest / "private-key.json", cases)
    print(f"Prepared {len(cases)} distinct comparisons")


def body(data):
    return encoded(dict(model=match.ALIAS, temperature=0.0, seed=4441, max_tokens=1, stream=False,
                        cache_prompt=True, chat_template_kwargs={"enable_thinking": False},
                        grammar="root ::= [01]", logprobs=True, top_logprobs=20,
                        messages=[{"role": "system", "content": match.SYS},
                                  {"role": "user", "content": [image_part(data), {"type": "text", "text": PROMPT}]}]))


def preference(result):
    choice, = result["choices"]
    token, = choice["logprobs"]["content"]
    digit = token["token"]
    if (digit not in ("0", "1") or choice["message"]["content"] != digit or
            choice["finish_reason"] not in ("length", "stop")):
        raise ValueError("Missing or unusable digit")
    top = token["top_logprobs"]
    scores = {v["token"]: v["logprob"] for v in top if v["token"] in ("0", "1")}
    if digit not in scores or not all(math.isfinite(v["logprob"]) for v in top):
        raise ValueError("Missing or nonfinite score")
    bound = min(v["logprob"] for v in top)
    return dict(preference=scores.get("1", bound) - scores.get("0", bound), censored=len(scores) < 2)


def read(dest, server):
    paths = sorted((dest / "sheets").glob("*.png"))
    if [p.name for p in paths] != [f"{i:04d}.png" for i in range(N)]:
        raise ValueError("Missing sheet")

    def decide(path):
        image = path.read_bytes()
        request = body(image)
        key = sha256(request).hexdigest()
        digest = sha256(image).hexdigest()
        cache = dest / "requests" / f"{key}.json"
        if not cache.exists():
            start = time.monotonic()
            result = server.request("/v1/chat/completions", request)
            record = dict(sha256=key, digest=digest, seconds=round(time.monotonic()-start, 3),
                          **preference(result))
            match.save_new(cache, record)
        record = match.decode(cache.read_bytes())
        if record["sha256"] != key or record["digest"] != digest:
            raise ValueError("Mismatched cache record")
        print(path.name, record["seconds"], flush=True)
        return record

    server.check()
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(decide, paths))
    match.save_new(dest / "frozen.json", results)
    print(f"Froze {len(results)} decisions in {time.monotonic()-start:.1f} s")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "read"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    folder = args.out / "preference"
    if args.step == "prepare":
        prepare(args.out / "gallery", folder)
    else:
        read(folder, match.Server(match.PORT, match.ALIAS))
