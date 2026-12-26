"""Verify the public H39 counts of 6bec597 against the earlier reader commitments, without the key."""
import argparse
from collections import Counter
import json
from pathlib import Path

from items import check


def reconcile(ref,counts):
    """Rows are H39 and columns are the returning arm, both draft, chain, no side."""
    c = Counter(counts)
    check(all(type(n) is int and n>=0 for n in list(ref.values())+list(c.values())))
    d,h,z = (ref.get(k,0) for k in ("draft","chain","no side"))
    dd = c["draft chosen by both"]
    hd = c["both chose a side: gain"]
    dh = c["both chose a side: loss"]
    hh = c["both chose a side: the same side"]-dd
    zd,zh,zz = (c["where the H39 referee chose no side: "+k] for k in ("draft","chain","no side"))
    m = [[dd,dh,d-dd-dh],[hd,hh,h-hd-hh],[zd,zh,zz]]
    check(min(map(min,m))>=0 and zd+zh+zz==z)
    check(c["items"]==d+h+z and dd+hd+dh+hh==c["both chose a side"])
    check(hd+zd==c["draft chosen here, not by the H39 referee (gain)"])
    check(d-dd==c["draft chosen by the H39 referee, not here (loss)"])
    check(c["vote: a side"]==dd+hd+dh+hh+zd+zh)
    check(sum(v for k,v in c.items() if k.startswith("vote: "))==c["items"])
    check([sum(col) for col in zip(*m)]==[c["towards: "+k] for k in ("draft","chain","no side")])
    return m


def audit(data,pins):
    ref = data["the referee of H39"]
    for k,v in (("all",[27,86,22]),("endings",[14,40,17]),("others",[13,46,5])):
        check([ref[k].get(z,0) for z in ("draft","chain","no side")]==v)
    sums = {}
    for name,pin in pins.items():
        stats = data[name]
        check(set(stats)==set(ref))
        count = {("vote: a side" if k=="choice" else "vote: "+k):n for k,n in pin["counts"].items()}
        check(count=={k:n for k,n in stats["all"].items() if k.startswith("vote: ") and n})
        for part,c in stats.items():
            reconcile(ref[part],c)
        for a,b in (("endings","others"),("alone on its row","shares a row")):
            if a in stats or b in stats:
                check(Counter(stats[a])+Counter(stats[b])==Counter(stats["all"]))
        if "group shared" in stats and "group distinct" in stats:
            check(Counter(stats["group shared"])+Counter(stats["group distinct"])==Counter(stats["endings"]))
        sums[name] = reconcile(ref["all"],stats["all"])
    return sums


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("counts",type=Path)
    cli.add_argument("--pins",type=Path,default=Path(__file__).with_name("early.json"))
    opt = cli.parse_args()
    pins = json.loads(opt.pins.read_bytes())
    summary = audit(json.loads(opt.counts.read_bytes()),pins.get("tsvs",pins))
    print("Verified",len(summary),"arms. Rows H39, columns other reader. Order draft, chain, no side.")
    for name,rows in summary.items():
        print(name,*rows)
