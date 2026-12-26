"""Identify the supplied row pictures from the 1927 development geometry, without words."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path

from PIL import Image,ImageOps

from items import check, digest, encode, pictures

MANIFEST = "d6ff21e56e1ab462dc8034016fbb78679e31a0e79e7922621836d7399ffa8b03"
# Mapping and mapping_all agree on physical positions 1 through 11.
# H39 uses blocks 1 through 10, with next block starting at page 12.
PAGES = tuple(f"A{i:03d}" for i in range(1,12))


def verified(file,pin):
    check(not file.is_symlink())
    raw = file.read_bytes()
    check(digest(raw)==pin,"source changed")
    return raw


def crop(page,bbox):
    """Repeat the two overlapping views in ms1927/collate.py. Compare pixels after decoding."""
    a,b,c,d = bbox
    w = c-a
    views = [(a,c)] if w<700 else [(a,a+int(w*.55)),(a+int(w*.45),c)]
    for u,v in views:
        im = page.crop((max(0,u-12),max(0,b-14),min(page.width,v+12),min(page.height,d+14)))
        scale = min(2.4,1450/im.width)
        resized = im.resize((int(im.width*scale),int(im.height*scale)),Image.Resampling.LANCZOS)
        yield ImageOps.autocontrast(resized,cutoff=1)


def fingerprint(images):
    return digest(encode([[im.width,im.height,digest(im.tobytes())] for im in images]))


@dataclass(frozen=True)
class Strip:
    page: str
    line: int
    path: Path
    pin: str

    def pixels(self):
        im = pictures(verified(self.path,self.pin))
        check(im.height==96)
        return im


def index(base):
    src = base/"transfer-input"
    manifest = json.loads(verified(src/"pages.json",MANIFEST))
    result = {}
    for key in PAGES:
        rec = manifest[key]
        path = base/"astra-reader"/"inbox"/key
        image = pictures(verified(path/"image.png",rec["image_sha256"]))
        boxes = json.loads(verified(path/"geometry.json",rec["geometry_sha256"]))
        check(len(boxes)==rec["rows"])
        for row,part in zip(boxes,rec["lines"],strict=True):
            i = row["line"]
            check(i==part["line"])
            file = src/key/f"l{i:02d}.png"
            strip = Strip(key,i,file,part["sha256"])
            check(strip.pixels().width==part["w"])
            fid = fingerprint(crop(image,row["bbox"]))
            check(fid not in result,"nonunique row photograph")
            result[fid] = strip
    return result


def locate(items,idx):
    placed = {}
    for uid,it in items.items():
        key = fingerprint(map(pictures,it.strips))
        if key in idx:
            placed[uid] = idx[key]
    return placed


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base",type=Path)
    opt = cli.parse_args()
    idx = index(opt.base)
    print("Physical roster",len(idx),digest(encode([(k,s.page,s.line,s.pin) for k,s in idx.items()])))
