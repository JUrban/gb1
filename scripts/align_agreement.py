#!/usr/bin/env python
"""Agreement between the working line alignment (annotations/align) and an
independent second pass (annotations/align2): per page, the share of
transcribed tokens that both passes put on the same line, and how the two
passes classify the lines (tokens / U / F / X)."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from alignfmt import load, block_of, ROOT


def tok_line(al):
    return {i: lid for lid, a in al.items() if isinstance(a["spec"], list) for i in a["spec"]}


def kind(a):
    return "T" if isinstance(a["spec"], list) else a["spec"]


def main(sub="align2"):
    pages = sorted(int(f[1:4]) for f in os.listdir(f"{ROOT}/annotations/{sub}") if re.fullmatch(r"p\d{3}\.txt", f))
    tot = dict(both=0, same=0, only1=0, only2=0, lines=0, kind_same=0, w_both=0, w_same=0)
    print("page  tokens-in-both  same-line  share   words-same   only-1st  only-2nd   line-kinds-agree")
    for p in pages:
        a1, a2 = load(p, "align"), load(p, sub)
        if a1 is None or a2 is None:
            continue
        b = block_of(p)
        t1, t2 = tok_line(a1), tok_line(a2)
        both = [i for i in t1 if i in t2]
        same = [i for i in both if t1[i] == t2[i]]
        wb = [i for i in both if b["tokens"][i]["k"] == "w"]
        ws = [i for i in wb if t1[i] == t2[i]]
        o1, o2 = len(t1) - len(both), len(t2) - len(both)
        ks = sum(1 for lid in a1 if lid in a2 and kind(a1[lid]) == kind(a2[lid]))
        print(f"p{p:03d}  {len(both):6d}  {len(same):9d}  {len(same)/max(1,len(both)):6.3f}  {len(ws):4d}/{len(wb):<4d}  {o1:8d}  {o2:8d}   {ks}/{len(a1)}")
        diff = sorted(set(both) - set(same))
        if diff:
            print("      differ:", ", ".join(f"{i}:{b['tokens'][i]['t'][:12]}(l{t1[i]}|l{t2[i]})" for i in diff[:12]) + (" …" if len(diff) > 12 else ""))
        for k, v in (("both", len(both)), ("same", len(same)), ("only1", o1), ("only2", o2), ("lines", len(a1)), ("kind_same", ks), ("w_both", len(wb)), ("w_same", len(ws))):
            tot[k] += v
    if tot["both"]:
        print(f"all   tokens on the same line: {tot['same']}/{tot['both']} = {tot['same']/tot['both']:.3f};  words: {tot['w_same']}/{tot['w_both']} = {tot['w_same']/max(1,tot['w_both']):.3f};"
              f"  assigned by one pass only: {tot['only1']} (1st), {tot['only2']} (2nd);  line kinds agree: {tot['kind_same']}/{tot['lines']}")


if __name__ == "__main__":
    main(*sys.argv[1:])
