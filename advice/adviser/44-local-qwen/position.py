"""Descending labels with unchanged physical list and ascending JSON enums."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import choice
from choice import require, decode, save_new
from selective1 import check_transport

PARENTS = {"top": "forward", "bottom": "reverse"}


def renumber(job, arm):
    """Match the entire original list in its row. No numeric changes elsewhere."""
    first, options, original = job
    require(arm in PARENTS and original["tag"].startswith("choice/"+PARENTS[arm]+"/"), "Wrong order")
    schema = original["schema"]["properties"]
    require(list(first) == list(options) == list(schema), "Wrong keys")
    prompt = original["prompt"]
    new = {}
    for key, items in options.items():
        labels = list(items)
        require(1 <= len(labels) <= 9 and labels == [str(i+1) for i in range(len(labels))]
                and schema[key]["enum"] == labels and first[key] in items.values(), "Wrong labels")
        new[key] = dict(zip(reversed(labels), items.values()))
        def lines(pairs):
            return "\n".join(f"  {n}{' first' if text == first[key] else ''} : {text}"
                             for n, text in pairs.items())
        marker = f"\n\nrow {key}\n  raw   : "
        require(prompt.count(marker) == 1, "Missing or ambiguous target")
        start = prompt.index("\n", prompt.index(marker)+len(marker))+1
        end = prompt.index("\n\n", start)
        require(prompt[start:end] == lines(items), "Unexpected option text")
        prompt = prompt[:start] + lines(new[key]) + prompt[end:]
    tag = original["tag"].replace("choice/"+PARENTS[arm]+"/", "position/"+arm+"/")
    return first, new, dict(original, prompt=prompt, tag=tag)


def jobs(packet):
    for i, p in enumerate([*choice.PILOT, *choice.TARGETS]):
        arms = tuple(PARENTS)
        for arm in (arms if i % 2 == 0 else arms[::-1]):
            job = choice.design(packet, p, PARENTS[arm])
            yield p, arm, renumber(job, arm)


def run(packet, out, server, *, size=False):
    require(server.model == choice.MODEL and server.port == 18766 and server.reasoning_budget == 0,
            "Unexpected CPU configuration")
    if not server.replay:
        server.check()
    transport = choice.Ask(server, None)
    digests, sizes, pages = {}, [], {}
    for p, arm, job in jobs(packet):
        for limit in (768, 1536):
            body = transport.body(**dict(job[2], max_tokens=limit))
            digests[f"{arm}/{p}/{limit}"] = sha256(body).hexdigest()
        if size:
            key, n, limit = transport.text_size(**dict(job[2], max_tokens=1536))
            require(key == digests[f"{arm}/{p}/1536"] and limit == 1536 and n+limit <= 16384, "Context overflow")
            sizes.append(n)
            continue
        rec = choice.send(job, out, p, arm, server)
        check_transport(job, rec, out/arm, server)
        if rec["calls"]:
            limit = (768, 1536)[len(rec["failures"])]
            require(rec["calls"][0]["sha256"] == digests[f"{arm}/{p}/{limit}"], "Different call")
        path = out/arm/f"pages/p{p:03d}.json"
        if not path.exists() and not server.replay:
            save_new(path, rec)
        require(decode(path.read_bytes()) == rec, "Changed selection")
        pages[p, arm] = rec
    require(len(set(digests.values())) == len(digests) == 80, "Duplicate or missing request")
    if size:
        print("Validated", len(sizes), "calls,", sum(sizes), "prompt tokens, maximum", max(sizes))
        return
    require(len(pages) == 40 and sum(len(r["selection"]) for r in pages.values()) == 578, "Wrong targets")
    files = {f.relative_to(out).as_posix(): sha256(f.read_bytes()).hexdigest()
             for arm in PARENTS for f in sorted((out/arm).rglob("*.json"))}
    require(len(files) == sum(1+len(r["calls"])+len(r["failures"]) for r in pages.values()),
            "Extra or missing files")
    frozen = out/"frozen.json"
    seal = dict(files=files, bodies=digests)
    if not frozen.exists() and not server.replay:
        save_new(frozen, seal)
    require(decode(frozen.read_bytes()) == seal, "Changed cache or request")
    print("Verified", len(pages), "pages")
    return pages


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("size", "read", "replay"))
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    run(a.packet, a.out, choice.Client(a.step == "replay"), size=a.step == "size")
