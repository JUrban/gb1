"""Verify the frozen H34 roster and the preannounced return bytes before scoring."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import tarfile

from map_places import build, FROZEN, PAGES, require, encode, decode, sha
from compare_rows import LAYERS

MAP = "3f0ee013af1fc6b5514019bd1ef3be0d96be32f8ecf4e019e3a918871d3fe69d"
ROWS = "b7b15dd70d4c5bfe2038c3c5affc58504fa0ff44bf7432f15ff5191bf28e7f70"
LIST = "14cf3eabcff0fddc2c819ac34a29c2fa9d770f55235e4ad5f86bb728550d7981"
CANDIDATES = "60f2d3dd106a8f3b358ac1187ca6700983340824f047e126555eaa06ba174dfd"
MEMBERS = {"INDEX.json","SHA256SUMS"} | {f"rows/{p}.json" for p in PAGES}


def verified(path,pin):
    require(not path.is_symlink() and path.is_file(),"missing or linked input")
    data = path.read_bytes()
    require(sha(data)==pin,"exchange checksum mismatch")
    return data


def pinned_map(folder,path):
    raw = verified(path,MAP)
    require(encode(build(folder))==raw,"cannot reproduce committed mapping")
    return decode(raw)


def unpack(data):
    files = {}
    with tarfile.open(fileobj=BytesIO(data),mode="r:") as stream:
        for entry in stream:
            name = Path(entry.name)
            require(not name.is_absolute() and ".." not in name.parts,"invalid path")
            if name.parts[:1]==("rows_v1",):
                name = Path(*name.parts[1:])
            if entry.isdir() and name.as_posix() in (".","rows"):
                continue
            key = name.as_posix()
            require(entry.isfile() and key in MEMBERS and key not in files,"unexpected tar member")
            files[key] = stream.extractfile(entry).read()
    require(set(files)==MEMBERS,"missing tar members")
    return files


def validate(files,dip,mapping):
    require(sha(files["SHA256SUMS"])==LIST,"unexpected rows inventory")
    records = "".join(f"{sha(files[k])}  {k}\n" for k in sorted(MEMBERS-{"SHA256SUMS"}))
    require(records.encode()==files["SHA256SUMS"],"changed page files")
    index = decode(files["INDEX.json"])
    require(index["schema"]=="gb1-rows-v1" and index["frozen_list_sha256"]==FROZEN and
            index["frozen_files"]==131 and [r["page"] for r in index["pages"]]==list(PAGES),"wrong frozen run")
    counts = [0,0]
    for i,rec in enumerate(index["pages"],1):
        p = rec["page"]
        doc = decode(files[f"rows/{p}.json"])
        a = decode(verified(dip/(p+".json"),mapping["files"][p]))
        full = i not in (24,42)
        require(doc["schema"]==index["schema"] and doc["position"]==i and doc["page"]==a["page"]==p
                and doc["image_size"]==a["image_size"] and doc["geometry_sha256"]==a["geometry_sha256"]
                and doc["name"]==rec["name"] and doc["rows"]==rec["rows"]==len(doc["lines"])
                and doc["layers"]==rec["layers"]==(list(LAYERS) if full else ["first"]),"mismatched rows")
        geometry = [dict(line=r["line"],bbox=r["bbox"]) for r in doc["lines"]]
        require(sha(json.dumps(geometry).encode())==doc["geometry_sha256"],"wrong row geometry")
        counts[0] += len(geometry)
        counts[1] += full*len(geometry)
    require(counts==[2263,2204],"wrong total rows")
    return counts


def receive(dip,path,archive,dest):
    mapping = pinned_map(dip,path)
    files = unpack(verified(archive,ROWS))
    counts = validate(files,dip,mapping)
    dest.mkdir(mode=0o700)
    (dest/"rows").mkdir(mode=0o700)
    for name,data in files.items():
        with (dest/name).open("xb") as f:
            f.write(data)
    validate({name:(dest/name).read_bytes() for name in MEMBERS},dip,mapping)
    print("Verified",len(files)-1,"files",counts,"rows")


if __name__=="__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("dip","mapping","archive","destination"):
        ap.add_argument(key,type=Path)
    args = ap.parse_args()
    receive(args.dip,args.mapping,args.archive,args.destination)
