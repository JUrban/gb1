"""Aligned Faulhaber lines -> training and check files.

    python src/fh_export.py --tag r0 [--cost 4.0 --margin 0.3 --longhand 0.4]

Scans whose number is divisible by 8 are never trained on (check set, same in every round).
A pair is kept when its text line is clean (nothing struck out, added above, unreadable), not
mostly longhand, and the alignment is unambiguous: cost below --cost and both margins above --margin.
"""
import argparse, json, os, re, sys

ROOT = "/project"


def is_dev(scan):
    """scan: path under scans/ without extension, e.g. 10003/00008 or 05754/BB_05754_0019s/BB_05754_0020s (supplement)."""
    d = re.sub(r"\D", "", scan.split("/")[-1])
    return int(d[-5:] or 1) % 8 == 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="r0")
    ap.add_argument("--cost", type=float, default=4.0)
    ap.add_argument("--margin", type=float, default=0.3)
    ap.add_argument("--longhand", type=float, default=0.4)
    ap.add_argument("--post", type=float, default=0.0, help="select by pair posterior >= this instead of the margins")
    ap.add_argument("--out-tag", default=None, help="name of the files written (default: the alignment's tag)")
    ap.add_argument("--sub", default=None, help="write the pairs with the line images of another cut of the same rows "
                                                "(data/fh/SUB, e.g. lines_z made with fh_pages.py --zoom): same row numbers, other size")
    ap.add_argument("--stored-share", action="store_true", help="use the longhand share stored in the alignment file (as before 24 Dec 2026)")
    a = ap.parse_args()
    R = [json.loads(l) for l in open(f"{ROOT}/data/fh/align_{a.tag}.jsonl", encoding="utf-8")]
    if not a.stored_share:      # the share of longhand comes from the current parse of the edition, not from the alignment file
        cur = {}
        for e in json.load(open(f"{ROOT}/data/fh/entries.json", encoding="utf-8")):
            for s, p in zip(e["scans"], e["pages"]):
                for i, l in enumerate(p):
                    cur[(s[len("scans/"):-4], e["id"], i)] = l
        n = 0
        for r in R:
            l = cur.get((r["scan"], r["entry"], r["k"]))
            if l is not None and l["text"] == r["text"] and "lh" in l:
                r["longhand"] = l["lh"]; n += 1
            else:
                r["longhand"] = 9.0                      # text line no longer in the edition as it was aligned: not exported
        print(f"longhand share refreshed for {n} of {len(R)} pairs")
    if a.post:      # sure by the alignment as a whole (fh_align posteriors), with a loose cap on the pair's own cost
        keep = [r for r in R if r["clean"] and r["longhand"] < a.longhand and r.get("post", 0) >= a.post and r["cost"] <= a.cost and len(r["text"]) >= 3]
    else:
        keep = [r for r in R if r["clean"] and r["longhand"] < a.longhand and r["cost"] <= a.cost and min(r["m_img"], r["m_txt"]) >= a.margin
                and len(r["text"]) >= 3]
    if a.sub:
        idx, miss = {}, 0
        for r in keep:
            if r["scan"] not in idx:
                f = f"{ROOT}/data/fh/{a.sub}/{r['scan']}/index.json"
                idx[r["scan"]] = {l["line"]: l for l in json.load(open(f))["lines"]} if os.path.exists(f) else {}
            l = idx[r["scan"]].get(r["line"])
            if l is None:
                r["img"] = None; miss += 1
            else:
                r["img"], r["w"] = l["img"], l["w"]
        keep = [r for r in keep if r["img"]]
        print(f"line images taken from {a.sub}: {len(keep)} pairs ({miss} without an image there)")
    tr = [r for r in keep if not is_dev(r["scan"])]
    dv = [r for r in keep if is_dev(r["scan"])]
    for name, rows in (("train", tr), ("dev", dv)):
        with open(f"{ROOT}/data/fh/{name}_{a.out_tag or a.tag}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(dict(img=r["img"], text=r["text"], w=r["w"]), ensure_ascii=False) + "\n")
    w = lambda rows: sum(len(r["text"].split()) for r in rows)
    print(f"{len(R)} pairs -> train {len(tr)} lines / {w(tr)} words from {len({r['scan'] for r in tr})} scans; "
          f"check {len(dv)} lines / {w(dv)} words from {len({r['scan'] for r in dv})} scans")
