"""Remove every typed target from the existing H15 packet, keeping its exact references."""
from argparse import ArgumentParser
from pathlib import Path
from h15 import PACKET, decode, digest, save_new


def project(plans):
    result = {}
    for plan, questions in plans.items():
        result[plan] = []
        for q in questions:
            examples = [[dict(text=r["text"], image=r["image"]) for r in group] for group in q["examples"]]
            rows = [dict(places=r["places"], images=r["images"]) for r in q["rows"]]
            result[plan].append(dict(candidates=q["candidates"], examples=examples, rows=rows))
    return result


def build(packet, out):
    raw = (packet / "questions.json").read_bytes()
    if digest(raw) != PACKET:
        raise ValueError("Wrong packet")
    blind = project(decode(raw))
    images = set()
    for qs in blind.values():
        for q in qs:
            images.update(h for r in q["rows"] for h in r["images"])
            images.update(r["image"] for g in q["examples"] for r in g)
    if len(images) != 157:
        raise ValueError("Image coverage")
    out.mkdir()
    for h in sorted(images):
        path = packet / (h+".png")
        if path.is_symlink() or digest(data := path.read_bytes()) != h:
            raise ValueError("Image binding")
        with (out / path.name).open("xb") as f:
            f.write(data)
    save_new(out / "questions.json", blind)
    print("Blind packet", digest((out / "questions.json").read_bytes()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    build(**vars(p.parse_args()))
