"""Report whether the reference and the faster blind searches can be interchanged."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from roster import check, digest, decode
from reader_ledger import receipt, verify


def compare(original,accelerated):
    for field in ("weights","parents","torch","cv2"):
        check(original[field]==accelerated[field])
    counts = Counter()
    seen = set()
    for a,b in zip(original["queries"],accelerated["queries"],strict=True):
        check({k:v for k,v in a.items() if k!="rows"}=={k:v for k,v in b.items() if k!="rows"})
        counts["requests"] += 1
        for x,y in zip(a["rows"],b["rows"],strict=True):
            check(all(x[k]==y[k] for k in ("row","image","text")))
            key = a["page"],x["row"]
            check(key not in seen)
            seen.add(key)
            counts["lines"] += 1
            counts["identical_frames"] += int(x["frames"]==y["frames"])
            counts["identical_rankings"] += int(x["ranked"]==y["ranked"])
            counts["identical_records"] += int(x==y)
            xx,yy = x["ranked"],y["ranked"]
            counts["reference_words"] += len(xx)
            counts["accelerated_words"] += len(yy)
            counts["identical_lists"] += int([v["word"] for v in xx]==[v["word"] for v in yy])
            for o,n in zip(xx,yy):
                same = o["word"]==n["word"]
                counts["identical_word"] += int(same)
                counts["identical_location"] += int(same and o["span"]==n["span"])
                counts["identical_score"] += int(same and o["score"]==n["score"])
    counts["equal"] = int(original["queries"]==accelerated["queries"])
    return dict(counts)


def evaluate(root,base,ledger):
    sources = []
    pins = {}
    for run,name,mode in [("ink-search12","search","a1-gallery-search-v1"),
                          ("ink-search12-fast","splice","a1-gallery-splice-v1")]:
        verify(root,ledger,run,"batch")
        raw = (ledger/receipt(run,"batch")).read_bytes()
        pins[run] = digest(raw)
        a,b = [base/f"{name}-{i}.json" for i in "ab"]
        body = a.read_bytes()
        check(decode(raw)["outputs"][a.relative_to(root).as_posix()]==digest(body))
        check(body==b.read_bytes())
        payload = decode(body)
        check(payload["pipeline"]==mode)
        sources.append(payload)
    counts = compare(*sources)
    check(counts["requests"]==73 and counts["lines"]==212)
    return dict(counts=counts,receipts=pins)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.root.resolve(),args.base.resolve(),args.ledger.resolve()),
                     sort_keys=True,indent=2))
