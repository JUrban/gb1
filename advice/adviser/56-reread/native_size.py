"""Audit the local second pass and construct matched native-resolution requests."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import median

from PIL import Image

from roster import check, digest, decode, FIRST, roster
from local_pass import Client, Ask, identity, ink, look
from reader_ledger import receipt, verify

ARMS = ("repeat","native","guided")
GUIDE = """Read the middle of each strip. Ink from adjacent lines may enter the top
and bottom margins. Each gallery crop is a machine cut from another page,
rescaled to fit. Compare proportions and shape, check whether a sign is clipped,
and do not treat lack of an example as evidence against a word.
Raw is the recognizer's noisy letter reading. First is its dictionary choice.
Alt lists competing optical readings. Now is the text reader's starting wording.
Guess is a conjecture from sense alone. Changed lists a proposed change to first.
Use your knowledge of German and mathematical logic to follow the argument.
For each doubtful phrase, ask what visible difference its rival would require
and check that against the strip. A second occurrence on the page can clarify
the wording but cannot supply an outline absent in the target row.
Confirmed means ink supports now. Corrected means a different reading.
Reverted means first was right. Unsure leaves now unchanged. In a check, 'word'
names the disputed span and 'to' gives the replacement if any. Confidence is
the probability that the final wording is right. Preserve every ¤ mark."""


def views(folder,p,targets,req):
    raw,areas = [],[]
    for row in targets:
        file = look._prepared_file(folder,Path(f"rows/p{p:03d}/r{row.key}.jpg"))
        check(file is not None)
        body = file.read_bytes()
        check(body.startswith(b"\xff\xd8\xff"))
        raw.append(body)
        with Image.open(file) as im:
            w,h = im.size
        reduced = look._thumbnail(file,look.ROW_SIZE)
        check(look._jpeg(reduced)==req["images"][len(raw)-1])
        a,b = reduced.size
        areas.append([w,h,a,b])
    check(len(raw)==len(targets) and len(req["images"])-len(raw) in (0,1))
    native = dict(req,images=raw+req["images"][len(raw):])
    guided = dict(native,system=native["system"]+"\n\n"+GUIDE)
    return dict(repeat=req,native=native,guided=guided),areas


def panel(root,base,ledger):
    run = "q4-r56-pilot-look"
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    receipt_data = decode(raw)
    work = base/"qwen/pilot"
    f = work/"look-log/plan.json"
    check(receipt_data["outputs"][f.relative_to(root).as_posix()]==digest(f.read_bytes()))
    parent = decode(f.read_bytes())
    client = Client(replay=True)
    for p in FIRST:
        folder = work/f"look/f{roster()[1][p]}"
        for (targets,req),pins in zip(ink(folder,p),parent["requests"][str(p)],strict=True):
            check(identity(client,req)==pins)
            bodies,areas = views(folder,p,targets,req)
            for row,body in zip(targets,bodies["native"]["images"][:len(targets)],strict=True):
                name = (folder/f"rows/p{p:03d}/r{row.key}.jpg").relative_to(root).as_posix()
                check(receipt_data["inputs"][name]==digest(body))
            yield p,targets,bodies,areas


def area_summary(areas):
    fractions = [100*a*b/(w*h) for w,h,a,b in areas]
    return dict(rows=len(areas),reduced=sum(v<100 for v in fractions),minimum_pct=round(min(fractions),2),
                median_pct=round(median(fractions),2),original_pixels=sum(w*h for w,h,_,_ in areas),
                sent_pixels=sum(a*b for _,_,a,b in areas))


class Sizing(Client):
    def request(self,route,body=None):
        check(route in ("/props","/v1/chat/completions/input_tokens"))
        return super().request(route,body)


def measure(root,base,ledger):
    client = Sizing(timeout=900)
    ask = Ask(client,None)
    ctx = client.request("/props")["default_generation_settings"]["n_ctx"]
    stats = {arm:Counter() for arm in ARMS}
    areas = []
    calls = []
    for p,targets,bodies,sizes in panel(root,base,ledger):
        areas.extend(sizes)
        details = {}
        for arm,body in bodies.items():
            pins = identity(client,body)
            key,n,limit = ask.image_size(**dict(body,max_tokens=4096))
            check(key==pins[1])
            stats[arm].update(requests=1,prompt=n,overflow=int(n+limit>ctx))
            stats[arm]["peak"] = max(stats[arm]["peak"],n+limit)
            details[arm] = dict(pins=pins,prompt=n,limit=limit)
        calls.append(dict(page=p,rows=[r.key for r in targets],sizes=sizes,details=details))
    check(len(calls)==73 and len(areas)==212)
    stored = decode((base/"qwen/pilot/look-log/sizes.json").read_bytes())
    check(all(stored[key]==stats["repeat"][key] for key in ("requests","prompt","peak")))
    return dict(context=ctx,stats=stats,areas=area_summary(areas),calls=calls)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(measure(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
