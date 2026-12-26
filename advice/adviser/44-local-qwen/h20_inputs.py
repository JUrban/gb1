"""Reproduce the two ordered galleries and no-target heading baseline on development set B."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from PIL import Image

from h19_gallery import cue, headings
from h19_images import check
from h20_packet import digest, order, read, require, resources


def prepare(out):
    items = resources()
    out.mkdir(mode=0o700)
    folder = out/"packet"
    folder.mkdir(mode=0o700)
    def store(raw):
        key = digest(raw)
        path = folder/(key+".png")
        if not path.exists():
            path.write_bytes(raw)
        require(path.read_bytes() == raw, "Image differs")
        return key
    packet, table = {}, {}
    for n, path in enumerate(order(items), 1):
        full, target, gallery = (read(path.replace("/items/", "/"+part+"/"))
                                 for part in ("items", "target", "gallery"))
        reverse = check(full, target, gallery)
        with Image.open(BytesIO(gallery)) as im:
            left, right = headings(im, items[path])
        table[path] = dict(A=left[0], B=right[0], pick=cue(left[0], right[0]), gallery=digest(gallery))
        packet[f"{n:03}"] = dict(words=list(items[path]), target=store(target),
                                  forward=store(gallery), reverse=store(reverse))
    for path, obj in ((folder/"questions.json", packet), (out/"headings.json", table)):
        payload = (json.dumps(obj, sort_keys=True, ensure_ascii=False)+"\n").encode()
        path.write_bytes(payload)
        print(path.name, len(obj), digest(payload))
    print("Distinct images", len(list(folder.glob("*.png"))))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    prepare(p.parse_args().out)
