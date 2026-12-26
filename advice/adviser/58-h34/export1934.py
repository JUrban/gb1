"""Export just the first 63 diplomatic readings in the agreed exchange schema."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import struct
import sys
import tarfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D = HERE.parent/"44-local-qwen"
sys.path[:0] = [str(D),str(REPO/"scripts")]
from paired_adapter import decode, box, ROLE_MAP
from paired_regions import require, Region, link
from reader_ledger import receipt, verify, checked
from geometry_roster import summarize

RUN = "astra-1934-v1"
PAGES = tuple(f"B{i:03d}" for i in range(1,64))
KEYS = ("id","rows","bbox","role","text","confidence")
TOP = ("page","stage","image_size","geometry_sha256")


def sha(data):
    return sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+"\n").encode()


def inventory(root,ledger):
    hashes = {p:sha(checked(ledger,receipt(RUN,p)).read_bytes()) for p in PAGES}
    body = "".join(f"{h}  {RUN}/{p}.json\n" for p,h in hashes.items())
    previous = decode((D/"complete-notebooks.json").read_bytes())["runs"][RUN]
    require(previous==dict(receipts=63,sha256=sha(body.encode())), "changed first readings")
    for p in PAGES:
        verify(root,ledger,RUN,p)
    return hashes


def subset(obj):
    return {**{k:obj[k] for k in TOP},"lines":[{k:line[k] for k in KEYS} for line in obj["lines"]]}


def extract(root,ledger,p,h):
    raw = checked(ledger,receipt(RUN,p)).read_bytes()
    require(sha(raw)==h,"changed receipt")
    item = decode(raw)
    require(item["run"]==RUN and item["unit"]==p,"wrong unit")
    def get(group,end):
        file, = [name for name in item[group] if name.endswith("/astra-reader/"+end)]
        body = checked(root,Path(file)).read_bytes()
        require(sha(body)==item[group][file],"changed bytes")
        return body
    img = get("inputs",f"inbox/{p}/image.png")
    geo = get("inputs",f"inbox/{p}/geometry.json")
    doc = decode(get("outputs",f"readings/{p}.json"))
    require(doc["model"]=="gpt-6.3-astra" and doc["pipeline"]=="astra-independent-v1" and
            doc["page"]==p and doc["stage"]=="diplomatic","wrong reading")
    w,h = struct.unpack(">II",img[16:24])
    require(doc["image_size"]==[w,h] and doc["image_sha256"]==sha(img) and
            doc["geometry_sha256"]==sha(geo),"wrong image binding")
    geometry = {}
    for entry in decode(geo):
        i = entry["line"]
        require(type(i) is int and i>=0 and i not in geometry,"bad row")
        geometry[i] = list(box(entry["bbox"],w,h))
    out = subset(doc)
    regions = []
    for i,r in enumerate(out["lines"],1):
        require(r["id"]==i and r["role"] in ROLE_MAP and r["confidence"] in ("low","medium","high")
                and isinstance(r["text"],str),"wrong region")
        regions.append(Region(i,tuple(r["rows"]),box(r["bbox"],w,h)))
    link(list(geometry),regions)
    return out,geometry


def bundle(folder,archive):
    with tarfile.open(archive,mode="x",format=tarfile.USTAR_FORMAT) as stream:
        for p in PAGES:
            body = (folder/f"{p}.json").read_bytes()
            info = tarfile.TarInfo(p+".json")
            info.mode = 0o600
            info.size = len(body)
            stream.addfile(info,BytesIO(body))
    with tarfile.open(archive,mode="r:") as stream:
        require(stream.getnames()==[p+".json" for p in PAGES],"wrong tar roster")
        for entry in stream:
            require(entry.isfile() and stream.extractfile(entry).read()==(folder/entry.name).read_bytes(),
                    "wrong tar bytes")


def export(root,ledger,folder,locations):
    hashes = inventory(root,ledger)
    pages = {}
    for p,h in hashes.items():
        pages[p] = extract(root,ledger,p,h)
    panels = decode((D/"notebook-panels.json").read_bytes())
    for name,skip in (("all",()),("alice_61",(24,42))):
        rows = [[len(geo),int(p[1:]),d["geometry_sha256"]] for p,(d,geo) in pages.items() if int(p[1:]) not in skip]
        require(summarize(rows)==panels[name],"panel changed")
    for row in locations["rows"]:
        doc,geo = pages[row["page"]]
        require(row["page_geometry_sha256"]==doc["geometry_sha256"] and row["image_size"]==doc["image_size"]
                and row["page_rows"]==len(geo) and row["bbox"]==geo[row["row"]],"wrong location")
    require(inventory(root,ledger)==hashes,"unstable inputs")
    folder.mkdir(mode=0o700)
    for p,(doc,_) in pages.items():
        with (folder/f"{p}.json").open("xb") as f:
            f.write(encode(doc))
    archive = folder/"first1934.tar"
    bundle(folder,archive)
    print("Pages",len(pages),"regions",sum(len(d["lines"]) for d,_ in pages.values()),
          "rows checked",len(locations["rows"]),"tar",sha(archive.read_bytes()))


if __name__=="__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root",type=Path)
    ap.add_argument("ledger",type=Path)
    ap.add_argument("destination",type=Path)
    args = ap.parse_args()
    raw = (REPO/"annotations/ms1934/exchange/h15d_locations.json").read_bytes()
    require(sha(raw)=="3144c4edf29ed3e31ad08fe8688e35fcd14843400223e7e960024b1d8eb252a4","changed locations")
    export(args.root.resolve(),args.ledger.resolve(),args.destination,decode(raw))
