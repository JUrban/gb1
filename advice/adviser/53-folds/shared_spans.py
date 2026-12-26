"""Combine two frozen strict results at unambiguous optical words, without any references."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

import neighbour_eval as primary
from neighbours import ARMS, decode, require, sha
from qwen_local import save_new
from shared_words import unique_pairs


def anchors(optical,full,first):
    a,b = unique_pairs(optical,full),unique_pairs(optical,first)
    return [(i,a[i],b[i]) for i in sorted(a.keys() & b.keys())
            if optical[i]==full[a[i]]==first[b[i]]]


def combine(optical,full,first,whole=False):
    """The row control uses no internal anchors. No span can cross a real anchor."""
    tokens = [s.split() for s in (optical,full,first)]
    cuts = [] if whole else anchors(*tokens)
    previous = (0,0,0)
    result = []
    counts = Counter(anchors=len(cuts),accepted=0,disputed=0,protected=0)
    for stop in [*cuts,tuple(map(len,tokens))]:
        require(all(start<=end for start,end in zip(previous,stop)), "Nonmonotone span")
        base,a,b = [x[l:r] for x,l,r in zip(tokens,previous,stop,strict=True)]
        take = base
        if a!=b:
            counts["disputed"] += 1
        elif a!=base:
            if any("¤" in t for t in base+a):
                counts["protected"] += 1
            else:
                counts["accepted"] += 1
                take = a
        result.extend(take)
        if stop[0]<len(tokens[0]):
            result.append(tokens[0][stop[0]])
        previous = tuple(i+1 for i in stop)
    text = " ".join(result)
    require(text.count("¤")==optical.count("¤"), "Changed formula count")
    return text,counts


def request_overlap(records):
    """Require the same sequence of submitted bodies to call two requests identical."""
    entries = {arm:{} for arm in ARMS}
    for page in records:
        table = entries[page["arm"]]
        for group in page["calls"]:
            bodies = tuple(a["sha256"] for a in group["attempts"])
            require(len(bodies) in (1,2), "Missing body hash")
            for i in group["targets"]:
                k = page["page"],int(i)
                require(k not in table,"Duplicate target")
                table[k] = bodies
    a,b = (entries[arm] for arm in ARMS)
    require(a.keys()==b.keys(),"Missing paired request")
    return {k:a[k]==b[k] for k in a}


def derive(strings,overlap):
    optical = strings["optical"]
    require(all(v.keys()==optical.keys() for v in strings.values()) and overlap.keys()<=optical.keys(),
            "Changed roster")
    records = []
    for p,i in sorted(optical):
        k = p,i
        src = [strings[arm][k] for arm in ("optical",*ARMS)]
        require(k in overlap or src[0]==src[1]==src[2], "Untargeted change")
        spans,detail = combine(*src)
        row,_ = combine(*src,whole=True)
        records.append(dict(page=p,line=i,spans=spans,row=row,same_request=overlap.get(k),detail=detail))
    return records


def assemble(folds):
    inputs,answers,pins = {},[],{}
    for k in (3,4):
        files = folds[k]
        pin = [primary.seal(f) for f in (files[0],files[3])]
        rows,records,_ = primary.blind(k,files)
        require(not rows.keys() & inputs.keys(),"Fold overlap")
        inputs.update(rows)
        answers.extend(records)
        require(pin == [primary.seal(f) for f in (files[0],files[3])], "Sources changed")
        pins[str(k)] = pin
    require(set(inputs)==primary.panels()["all"],"Missing pages")
    strings,targets,_ = primary.collect(inputs,answers)
    overlap = request_overlap(answers)
    require(targets==overlap.keys(),"Targets changed")
    derived = derive(strings,overlap)
    require(len(derived)==882,"Wrong detector count")
    return dict(pins=pins,records=derived),inputs,strings


def prepare(folds,out,verify=False):
    data,_,_ = assemble(folds)
    if not verify:
        out.mkdir(mode=0o700)
        save_new(out/"readings.json",data)
        save_new(out/"sealed.json",dict(sha256=sha((out/"readings.json").read_bytes())))
    check(out,data)
    return sha((out/"sealed.json").read_bytes())


def check(out,data):
    raw = (out/"readings.json").read_bytes()
    require(decode(raw)==data and decode((out/"sealed.json").read_bytes())=={"sha256":sha(raw)},
            "Changed derived reading")


def args(cli):
    for k in (3,4):
        cli.add_argument("--fold"+str(k),nargs=4,metavar=("BLIND","PLAN","SIZES","OUT"),type=Path,required=True)
    cli.add_argument("--out",type=Path,required=True)
    return cli.parse_args()


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--verify",action="store_true")
    opt = args(cli)
    print(prepare({3:opt.fold3,4:opt.fold4},opt.out,opt.verify))
