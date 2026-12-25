"""Verify the separable sheets and swap the labelled example blocks for local Qwen."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from PIL import Image

from h19_packet import REV, SHEETS, digest, git, order, require, resources


def flip(gallery):
    """The generator puts A and B at x=6, examples start at x=20. Keep A above B."""
    require(gallery.mode == "L", "Expected grayscale")
    w, h = gallery.size
    margin = gallery.crop((0, 0, 20, h)).tobytes()
    active = [y for y in range(h) if min(margin[20*y:20*y+20]) < 255]
    a = 12
    require(active and a <= active[0] < a+14, "No first label")
    second = [y for y in active if y >= a+34]
    require(second, "No second label")
    b = second[0]-(active[0]-a)
    end = h-20
    require(min(b-a, end-b) >= 72 and second[-1] < b+34, "Bad label positions")
    old_a = gallery.crop((0, a, w, b))
    old_b = gallery.crop((0, b, w, end))
    # Swap the complete panels, then restore their A: and B: labels.
    label = (0, 0, 29, 34)
    new = gallery.copy()
    new.paste(old_b, (0, a))
    new.paste(old_a, (0, a+old_b.height))
    new.paste(old_a.crop(label), (0, a))
    new.paste(old_b.crop(label), (0, a+old_b.height))
    return new


def check(full, target, gallery):
    images = [Image.open(BytesIO(b)) for b in (full, target, gallery)]
    whole, ink, refs = images
    require(all(i.mode == "L" and i.width == whole.width for i in images)
            and ink.height+refs.height == whole.height, "Unexpected split")
    require(ink.tobytes()+refs.tobytes() == whole.tobytes(), "Inexact split")
    reverse = flip(refs)
    require(flip(reverse).tobytes() == refs.tobytes() and reverse.tobytes() != refs.tobytes(),
            "Invalid swap")
    result = BytesIO()
    reverse.save(result, format="PNG")
    return result.getvalue()


def prepare(out):
    rows = resources()
    out.mkdir(mode=0o700)
    def store(raw):
        key = digest(raw)
        path = out/(key+".png")
        if not path.exists():
            path.write_bytes(raw)
        require(path.read_bytes() == raw, "Image differs")
        return key
    packet = {}
    for n, path in enumerate(order(rows), 1):
        def read(name):
            return git("show", REV+":"+SHEETS+"/"+path.replace("/items/", "/"+name+"/"))
        full, target, gallery = map(read, ("items", "target", "gallery"))
        reverse = check(full, target, gallery)
        packet[f"{n:03}"] = dict(words=list(rows[path]), target=store(target),
                                  forward=store(gallery), reverse=store(reverse))
    raw = (json.dumps(packet, sort_keys=True, ensure_ascii=False)+"\n").encode()
    (out/"questions.json").write_bytes(raw)
    print("Items", len(packet), "unique images", len(list(out.glob("*.png"))), "packet digest", digest(raw))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    prepare(p.parse_args().out)
