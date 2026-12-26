"""Join the four committed H39 tar files and reproduce the sender's JPEG pixel checks."""
from io import BytesIO
from pathlib import Path
import argparse
import json
import re
import tarfile

from items import check, digest, pictures, image_bytes, prepare
from physical import crop, fingerprint, verified, index, locate, MANIFEST

PINS = ("6ee780f6438e0d68c0e6cbb760a18eeae6ac9812f6e0f0cca4f4adece62bc5c2",
        "390cd1c23c9f012f742cf524dc16b39e760f60b8162de59f0e89138435290716",
        "15a4e4bda0a6239c065d52b11801c7e58f2bb6965dd43001aa43a4dafd8e9170",
        "9a62f71bac94f65eec282f5a96495df5cc3beb698f0ecff2c224822ce6aedc4b")


def jpeg(im):
    stream = BytesIO()
    im.convert("L").save(stream,format="JPEG",quality=95)
    return stream.getvalue()


def read(folder):
    files,places = {},{}
    for i,pin in enumerate(PINS,1):
        packet = f"d{i:02d}"
        raw = verified(folder/("h39_dev_"+packet+".tar"),pin)
        with tarfile.open(fileobj=BytesIO(raw),mode="r:") as t:
            for entry in t:
                name = entry.name
                check(entry.isfile() and name not in files and re.fullmatch(
                    packet+r"/(?:items\.tsv|locations\.tsv|items/i\d{4}(?:_[ab])?\.jpg)",name))
                files[name] = t.extractfile(entry).read()
        rows = files[packet+"/items.tsv"].decode().splitlines()
        loc = files[packet+"/locations.tsv"].decode().splitlines()[1:]
        check(len(rows)==len(loc))
        for r,l in zip(rows,loc,strict=True):
            uid,name,p,q,w,d = l.split("\t")
            check(d==packet and uid==r.split("\t")[0] and uid not in places)
            check(re.fullmatch(r"r\d+",q) and 1<=int(p)<=10 and int(w)>0)
            places[uid] = (d,name,int(p),int(q[1:]),int(w))
    check(len(files)==407 and len(places)==135)
    return files,places


def rebuild(base,data,places):
    manifest = json.loads(verified(base/"transfer-input/pages.json",MANIFEST))
    roster = json.loads((data/"ms1927/P_all/pages.json").read_bytes())
    original = {}
    for p in sorted({v[2] for v in places.values()}):
        key = f"A{p:03d}"
        path = base/"astra-reader"/"inbox"/key
        pg = pictures(verified(path/"image.png",manifest[key]["image_sha256"]))
        rows = json.loads(verified(path/"geometry.json",manifest[key]["geometry_sha256"]))
        boxes = {r["line"]:r["bbox"] for r in rows}
        for d,name,page,q,w in places.values():
            if page==p and (p,q) not in original:
                check(name==roster[p-1]["name"] and q in boxes)
                original[p,q] = list(crop(pg,boxes[q]))
    return original


def build(base,data,source,out):
    files,places = read(source)
    parts = rebuild(base,data,places)
    merged = {n:b for n,b in files.items() if n.endswith("/items.tsv")}
    matched = 0
    for uid,(d,_,p,q,w) in places.items():
        name = f"{d}/items/{uid}"
        for i,im in enumerate(parts[p,q]):
            stub = name+"_"+"ab"[i]
            sent = pictures(files[stub+".jpg"])
            check(fingerprint([sent])==fingerprint([pictures(jpeg(im))]),"strip mismatch")
            merged[stub+".png"] = image_bytes(im)
            matched += 1
        # Keep the sheet exactly as delivered, wrapped in a lossless image.
        merged[name+".png"] = image_bytes(pictures(files[name+".jpg"]))
    check(matched==264)
    print("Verified",matched,"strip pixels",len(parts),"distinct rows",flush=True)
    with tarfile.open(out,mode="x",format=tarfile.USTAR_FORMAT) as tar:
        for name,raw in sorted(merged.items()):
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            tar.addfile(info,BytesIO(raw))
    pin = digest(out.read_bytes())
    records,masks,counts = prepare(out,pin)
    locs = locate(records,index(base))
    check(len(locs)==135)
    for k,s in locs.items():
        check(s.page==f"A{places[k][2]:03d}" and s.line==places[k][3])
    print("Ready",pin,dict(counts),flush=True)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("base","data","source","out"):
        cli.add_argument(key,type=Path)
    opt = cli.parse_args()
    build(**vars(opt))
