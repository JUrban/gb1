"""Copy only detector images, widths, addresses and digests for a blind fold."""
from argparse import ArgumentParser
import hashlib
import json
import os
from pathlib import Path
import struct

from project_fold import CODE, RESERVED, digest, require, sets, write

CONFIG = "6234ee4b47ae042331e08dc5c92ed075591171ac0299cad5765087bcffe94d6c"
COUNTS = {3:560, 4:322}


def targets(k):
    path = CODE/"config/folds.json"
    require(digest(path) == CONFIG, "Changed folds")
    return sorted(sets(json.loads(path.read_bytes()), k)[1])


def crop(path, w):
    require(type(w) is int and w > 0 and not path.is_symlink() and not path.parent.is_symlink(),
            "Invalid width or redirected image")
    raw = path.read_bytes()
    require(raw[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" and
            raw[16:24] == struct.pack(">II", w, 96), "Line geometry mismatch")
    return raw, hashlib.sha256(raw).hexdigest()


def check_ids(rows):
    require(rows and all(type(r["line"]) is int for r in rows) and
            [r["line"] for r in rows] == list(range(len(rows))), "Wrong row addresses")


def stage_page(root, dest, page, allow):
    require(page in allow and not RESERVED & set(allow), "Unexpected page")
    stem = f"p{page:03d}"
    src = root/"data/lines"
    meta = src/(stem+".json")
    require(not meta.is_symlink(), "Redirected metadata")
    info = json.loads(meta.read_bytes())
    require(info["page"] == page, "Page mismatch")
    check_ids(info["lines"])
    (dest/stem).mkdir(mode=0o700)
    lines = []
    for r in info["lines"]:
        name = f"l{r['line']:02d}.png"
        raw, value = crop(src/stem/name, r["w"])
        with (dest/stem/name).open("xb") as f:
            f.write(raw)
        lines.append(dict(line=r["line"], w=r["w"], sha256=value))
    return dict(page=page, lines=lines)


def images(folder, item):
    page, rows = item["page"], item["lines"]
    require(set(item) == {"page","lines"} and page not in RESERVED, "Extra page data")
    check_ids(rows)
    out = []
    for r in rows:
        path = folder/f"p{page:03d}/l{r['line']:02d}.png"
        require(set(r) == {"line","w","sha256"} and crop(path, r["w"])[1] == r["sha256"],
                "Unexpected data or changed image")
        out.append(dict(line=r["line"], w=r["w"], img=str(path)))
    return out


def verify(folder, k, pin):
    path = folder/"images.json"
    require(not path.is_symlink() and digest(path) == pin, "Changed manifest")
    manifest = json.loads(path.read_bytes())
    allow = targets(k)
    require(manifest["fold"] == k and set(manifest) == {"fold","pages"} and
            [r["page"] for r in manifest["pages"]] == allow, "Wrong fold or pages")
    pages = {r["page"]:r for r in manifest["pages"]}
    require(sum(len(images(folder,r)) for r in pages.values()) == COUNTS[k], "Wrong total")
    return pages


def stage(root, folder, k):
    allow = targets(k)
    folder.mkdir(mode=0o700)
    records = [stage_page(root, folder, p, allow) for p in allow]
    write(folder/"images.json", dict(fold=k, pages=records))
    pin = digest(folder/"images.json")
    pages = verify(folder,k,pin)
    print("Fold", k, len(pages), "pages", COUNTS[k], "rows", pin)


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("fold", type=int, choices=(3,4))
    cli.add_argument("--root", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    stage(args.root, args.out, args.fold)
