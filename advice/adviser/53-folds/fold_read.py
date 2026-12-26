"""Blind CPU reading, restricted to completed full fits and image-only manifests."""
from argparse import ArgumentParser
import json
import math
import os
from pathlib import Path
import sys
import time

from project_fold import CODE, RESERVED, digest, require, write
from fold_images import images, targets, verify
sys.path.insert(0,str(CODE/"advice/adviser/44-local-qwen"))
from transfer import DECODER_HASH, FREQ, FREQ_HASH, project

IMAGES = {3:"9a7752217fa50b2e669f3adc6d7a868f3e55b1b5992a2ff281affe610e4e60e5",
          4:"8b87a035df2234cc7c7d13a0d4f743550426afe2a5e6ce34c457d8de3273c867"}
PROJECTIONS = {3:"76b7764c62f7465f36168a8ffcd0cff3c22ecc42309b5b160829d2b431e035c4",
               4:"a97cbd894e573a9a713a7b76a627021b24daded4ad7f1aac71f73cd0986c7025"}
MODELS = {3:"cc6fc812e362690f67f66e1b34be45b74b18df84b82fa13b247b8e25689a2a63",
          4:"18c72cf2d8f17abb265e04812d1e11a74f9e2365c06c2be0f643d1f9c0a8af4d"}
INITIAL = "fa11253f23038259734135c1b4edd889fc9703eab3b710cc3abbf6e0b4b075ac"


def load(path):
    return json.loads(path.read_bytes())


def heldout(k):
    return sorted(set(targets(k)) | RESERVED)


def language(k, lm):
    require(digest(lm/"receipt.json") == MODELS[k], "Changed LM receipt")
    receipt = load(lm/"receipt.json")
    require((receipt["fold"],receipt["projection"],receipt["heldout"]) ==
            (k,PROJECTIONS[k],heldout(k)), "Language model training mismatch")
    require(set(receipt["files"]) == {"lm.pkl","lexicon.json","info.json","decoder.json"} and
            all(digest(lm/name) == h for name,h in receipt["files"].items()), "Changed language files")
    require(digest(lm/"decoder.json") == DECODER_HASH and digest(FREQ) == FREQ_HASH, "Changed decoder inputs")
    info = load(lm/"info.json")
    require(info["heldout"] == heldout(k) and info["with_1927"] is False and
            not info["part_1927"], "Unexpected sources")


def training(k, model, pin):
    require(digest(model/"receipt.json") == pin, "Wrong fit receipt")
    r = load(model/"receipt.json")
    require((r["kind"],r["fold"],r["epochs"]) == ("full",k,100), "Full training required")
    require(r["init"] == INITIAL and r["projection"] == PROJECTIONS[k] and
            r["trainer"] == digest(CODE/"src/htr/train.py"), "Training source mismatch")
    for field,name in (("args","args.json"),("last","last.pt"),("log","log.jsonl")):
        require(digest(model/name) == r[field], "Changed training artifacts")
    args = load(model/"args.json")
    expected = dict(epochs=100, steps_per_epoch=100, device="cuda", seed=1, bs=24, lr=.0004,
                    warmup=.02, ema=.999, synth_no_1927=True, synth=.35, all_pages=True,
                    heldout=",".join(map(str,heldout(k))))
    require(all(args[key] == v for key,v in expected.items()), "Wrong training schedule")
    logs = [json.loads(line) for line in (model/"log.jsonl").read_text().splitlines()]
    require([e["ep"] for e in logs] == list(range(1,101)) and
            [e["t"] for e in logs] == r["training_clock"] and all(math.isfinite(e["loss"]) for e in logs),
            "Incomplete run or invalid losses")
    import torch
    ck = torch.load(model/"last.pt",map_location="cpu",weights_only=True)
    require(ck["ep"] == 100 and ck["heldout"] == heldout(k) and ck["args"] == args
            and "raw" in ck and "model" in ck, "Unexpected checkpoint")
    return r["last"]


def clean(k, page, record, draft, model, lm):
    key = f"p{page:03d}"
    require(page in targets(k) and record["page"] == page, "Page outside fold")
    require((draft["model"],draft["heldout"],draft["lm"]) ==
            (str(model/"last.pt"),heldout(k),str(lm)), "Wrong model or split")
    require(all(r.get("align") is None and not r.get("evidence") for r in draft["lines"]),
            "Unexpected reference metadata")
    return project(key,record["lines"],draft)


def run(k, folder, lm, model, pin, out, workers):
    from htr.read_pages import read
    import torch
    require(not torch.cuda.is_available() and 1 <= workers <= 8, "CPU reading only")
    torch.set_num_threads(3)
    language(k,lm)
    model_hash = training(k,model,pin)
    records = verify(folder,k,IMAGES[k])
    out.mkdir(mode=0o700)
    (out/"readings").mkdir()
    write(out/"inputs.json",dict(images=IMAGES[k],language=MODELS[k],training=pin,
          last=model_hash,frequency=FREQ_HASH,decoder=DECODER_HASH,torch=str(torch.__version__),
          fold=k,workers=workers,threads=3,nbest=20))
    start = time.monotonic()
    read(list(records), lambda _:str(model/"last.pt"), str(lm), {}, str(out/"drafts"),
         nbest=20, workers=workers, with_evidence=False, blind=True,
         lines_of=lambda p:images(folder,records[p]))
    hashes = {}
    for p,item in records.items():
        name = f"p{p:03d}.json"
        draft = out/"drafts"/name
        dest = out/"readings"/name
        write(dest,clean(k,p,item,load(draft),model,lm))
        hashes[name] = dict(draft=digest(draft),reading=digest(dest))
    language(k,lm)
    require(verify(folder,k,IMAGES[k]) == records and training(k,model,pin) == model_hash, "Inputs changed")
    write(out/"sealed.json",dict(inputs=digest(out/"inputs.json"),pages=hashes))
    print("Completed",k,len(hashes),"pages in",round(time.monotonic()-start,1),"seconds")


if __name__ == "__main__":
    os.umask(0o077)
    os.environ.update(GB_NO_1927="1", ROCR_VISIBLE_DEVICES="", HIP_VISIBLE_DEVICES="",
                      CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    os.environ.pop("GB_1927_PART",None)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("fold",type=int,choices=(3,4))
    for arg in ("folder","lm","model","out"):
        cli.add_argument("--"+arg,type=Path,required=True)
    cli.add_argument("--pin",required=True,help="SHA-256 of fit receipt")
    cli.add_argument("--workers",type=int,default=5)
    a = cli.parse_args()
    run(a.fold,a.folder.resolve(),a.lm.resolve(),a.model.resolve(),a.pin,a.out.resolve(),a.workers)
