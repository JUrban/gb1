"""Reassign only row photographs on the four familiar pages, keeping every prompt fixed."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from qwen_local import ALIAS, PORT, Server, Ask, decode, encoded, save_new
from qwen_look import read_page

PAGES = (30, 53, 89, 118)


class Offline:
    model = ALIAS

    def request(self, *args):
        raise ValueError("Missing or changed original request. Never recompute aligned answers here.")


def shuffled(strips):
    n = len(strips)
    if n < 2:
        raise ValueError("Not enough rows")
    k = n // 2
    return strips[k:] + strips[:k]


def keys(kw):
    return kw["schema"]["properties"]["rows"]["required"]


def collect(folder, page):
    """Recreate all original request hashes and the validated answer without inference."""
    stored = folder / "local"
    name = f"p{page:03d}.json"
    record = decode((stored / "pages" / name).read_bytes())
    original = Ask(Offline(), stored / "requests")
    strips = {}

    def record_strips(**kw):
        for k, image in zip(keys(kw), kw["images"][:len(keys(kw))], strict=True):
            if k in strips:
                raise ValueError("Duplicate row")
            strips[k] = image
        return original(**kw)

    answer = read_page(folder, page, record_strips)
    if (original.calls != record["calls"] or answer != decode((folder / "answers" / name).read_bytes())
            or hashlib.sha256(encoded(answer)).hexdigest() != record["answer_sha256"]):
        raise ValueError("Changed original pass")
    return strips


def run_page(run, page, server):
    folder = run / "page/passes/look"
    dest = run / "foil"
    strips = collect(folder, page)
    mapping = dict(zip(strips, shuffled(list(strips)), strict=True))
    ask = Ask(server, dest / "requests")

    def wrong(**kw):
        targets = keys(kw)
        images = kw["images"]
        if images[:len(targets)] != [strips[k] for k in targets]:
            raise ValueError("Unstable input")
        kw["images"] = [strips[mapping[k]] for k in targets] + images[len(targets):]
        kw["tag"] = "foil-" + kw["tag"]
        return ask(**kw)

    answer = read_page(folder, page, wrong)
    different = sum(strips[k] != strips[other] for k, other in mapping.items())
    record = dict(page=page, mapping=mapping, different=different, calls=ask.calls,
                  answer_sha256=hashlib.sha256(encoded(answer)).hexdigest())
    for directory, obj in (("pages", record), ("answers", answer)):
        f = dest / directory / f"p{page:03d}.json"
        if f.exists():
            if decode(f.read_bytes()) != obj:
                raise ValueError(f"{f}: changed foil answer")
        else:
            save_new(f, obj)
    return different


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run = parser.parse_args().out
    server = Server(PORT, ALIAS)
    server.check()
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        changed = list(pool.map(lambda p: run_page(run, p, server), PAGES))
    print(sum(changed), "different images,", round(time.monotonic()-start, 3), "s elapsed")
