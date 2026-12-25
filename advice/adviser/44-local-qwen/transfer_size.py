"""Count exact prompts on a local llama-server, without generation or response caching."""
from argparse import ArgumentParser
import json
from pathlib import Path

from transfer import require, sha, decode, order
from transfer_qwen import Client, groups
from qwen_local import Ask
from qwen_text import text_groups


def calibrate(reader, folder):
    prompt = (folder / "INSTRUCTIONS.md").read_text(encoding="utf-8")
    n = 0
    for p in (30, 53, 89, 118):
        page = (folder / f"pages/p{p:03d}.txt").read_text(encoding="utf-8")
        for _, req in text_groups(page, prompt, p):
            digest, count, _ = reader.text_size(**req)
            info = decode((folder / "local/requests" / (digest + ".json")).read_bytes())
            require(info["sha256"] == digest and info["usage"]["prompt_tokens"] == count,
                    "historical prompt length mismatch")
            n += 1
    require(n == 17, "incomplete calibration")
    return n


def measure(reader, folder, digest):
    raw = (folder / "sealed.json").read_bytes()
    require(sha(raw) == digest, "changed optical seal")
    seal = decode(raw)
    require(list(seal) == order(), "changed page set")
    ctx = reader.server.request("/props")["default_generation_settings"]["n_ctx"]
    require(type(ctx) is int and ctx > 0, "missing context size")
    stats = {}
    for volume in ("A", "B"):
        lengths, limits, retries = [], [], []
        pages = 0
        for key in order():
            if key[0] != volume:
                continue
            raw = (folder / "readings" / (key + ".json")).read_bytes()
            require(sha(raw) == seal[key], "changed optical input")
            for _, req in groups(key, decode(raw)):
                _, count, ceiling = reader.text_size(**req)
                lengths.append(count)
                limits.append(count+ceiling)
                retries.append(count+ceiling+4096-req["max_tokens"])
            pages += 1
        stats[volume] = dict(pages=pages, calls=len(lengths), total_tokens=sum(lengths),
                             longest=max(lengths), max_context=ctx, min_spare=ctx-max(limits),
                             oversize=sum(n>ctx for n in limits), retry_min_spare=ctx-max(retries),
                             retry_oversize=sum(n>ctx for n in retries))
    return stats


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path, required=True)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--digest")
    a = parser.parse_args()
    client = Client()
    client.check()
    reader = Ask(client, None)
    print("Calibrated", calibrate(reader, a.pilot / "b2048/passes/text"), "calls", flush=True)
    if a.source:
        print(json.dumps(measure(reader, a.source, a.digest), indent=2))
