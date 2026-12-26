"""Reconstruct the archived Opus text packets from blind A1 fields only."""
from hashlib import sha256
from pathlib import Path
import sys
import re

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/"scripts"),str(ROOT/"src")]
from correct import row_block
from qwen_local import decode, save_new

TEXT = {"r1":[8,9,10],"r2":[29,87,90,94],"r3":[18,41,42],"r4":[82,123]}
LOOK = {"r1":"r2","r2":"r1","r3":"r4","r4":"r3"}
FIRST = sorted(p for group in TEXT.values() for p in group)
RESERVED = {25,45,64,85,91,113}


def check(condition):
    if not condition:
        raise ValueError("Unexpected reader inputs")


def digest(raw):
    return sha256(raw).hexdigest()


def roster():
    cfg = decode((ROOT/"config/folds.json").read_bytes())
    check(set(cfg["test_pages_excluded"])==RESERVED)
    groups = {r["fold"]:r["pages"] for r in cfg["folds"][:3]}
    pages = {p:k for k,group in groups.items() for p in group}
    check(len(pages)==sum(map(len,groups.values()))==75 and not RESERVED.intersection(pages)
          and sorted(groups)==[0,1,2] and set(FIRST)<=pages.keys())
    return groups,pages


def projection(data,p):
    groups,pages = roster()
    k = pages[p]
    folder = data/"cv/a1_lmb"
    meta = decode((folder/f"fold_{k}.json").read_bytes())
    check(meta["fold"]==k and meta["pages"]==groups[k] and meta["blind"] is True
          and meta["model"].endswith(f"/cv/a1_f{k}/last.pt") and meta["lm"].endswith(f"/cv/lmb_f{k}"))
    raw = (folder/f"p{p:03d}.json").read_bytes()
    item = decode(raw)
    check(item["blind"] is True and item["page"]==f"p{p:03d}" and item["model"]==meta["model"]
          and set(item["heldout"])==set(groups[k])|RESERVED)
    rows = []
    for r in item["lines"]:
        s = {field:r[field] for field in ("line","lm_text","greedy") if field in r}
        s["nbest"] = [{"text":v["text"]} for v in (r.get("nbest") or [])]
        check(type(s["line"]) is int and s["line"]>=0 and (not rows or s["line"]>rows[-1]["line"]))
        rows.append(s)
    check(rows)
    return rows,digest(raw)


def text(p,rows):
    lines = [f"PAGE {p:03d}",""]
    for row in rows:
        lines.extend(row_block(row)[0])
    return "\n".join(lines).encode()


def put(dest,body):
    with dest.open("xb") as f:
        f.write(body)
    dest.chmod(0o400)
    return digest(body)


def packet(data,out,pages):
    check(set(pages)<=roster()[1].keys() and pages==sorted(set(pages)))
    prepared = {}
    for p in pages:
        rows,src = projection(data,p)
        prepared[p] = src,text(p,rows)
    out.mkdir(parents=True)
    (out/"pages").mkdir()
    (out/"answers").mkdir()
    plan = dict(instructions=put(out/"INSTRUCTIONS.md",(ROOT/"config/corrector.md").read_bytes()),pages={})
    for p,(source,body) in prepared.items():
        plan["pages"][str(p)] = dict(source=source,packet=put(out/f"pages/p{p:03d}.txt",body))
    save_new(out/"sources.json",plan)
    return plan
