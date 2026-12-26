"""Paired local Qwen context packets built only from a sealed blind fold projection."""
from argparse import ArgumentParser
import os
from pathlib import Path
import re

from fold_images import check_ids, targets, COUNTS
from fold_read import IMAGES, MODELS, DECODER_HASH, FREQ_HASH
from project_fold import CODE, require, write
from correct import page_file, row_block
from qwen_local import Ask, ALIAS, decode, encoded
from qwen_text import page_rows, text_groups
from selective1_full import Client
from transfer import sha

INSTRUCTIONS = "cbc23ba238bee3c41249723ff9a2a5c27898573b82463530db90d66235c9969d"
ARMS = ("full", "first")


def validated(page, record):
    require(set(record) == {"page","lines"} and record["page"] == f"p{page:03d}", "Unexpected page")
    check_ids(record["lines"])
    for row in record["lines"]:
        require(set(row) == {"line","lm_text","greedy","nbest"} and type(row["nbest"]) is list and
                len(row["nbest"]) <= 20 and all(set(b) == {"text"} for b in row["nbest"]), "Unexpected row")
        beam = [b["text"] for b in row["nbest"]]
        require(row["lm_text"] == (beam[0] if beam else "") and
                all(type(s) is str and s.isprintable() for s in [row["greedy"], row["lm_text"], *beam]),
                "Unexpected optical reading")
    return record["lines"]


def questions(page, record, instructions):
    rows = validated(page, record)
    full, _, count = page_file(dict(blind=True, lines=rows), page, known=False, n_alts=8)
    blocks = page_rows(full, page)
    require(not count and len(blocks) == len(rows), "Unexpected page context")
    minimal = {f'{r["line"]:02d}': "\n".join(row_block(r,fields=("first",))[0]).strip() for r in rows}
    require(list(blocks) == list(minimal), "Wrong addresses")
    pairs = []
    for i, (target, req) in enumerate(text_groups(full, instructions, page)):
        shown = {k:b if k in target else minimal[k] for k,b in blocks.items()}
        compact = f"PAGE {page:03d}\n\n"+"\n\n".join(shown.values())
        require(page_rows(compact,page) == shown, "Moved row")
        groups = list(text_groups(compact, instructions, page))
        other, brief = groups[i]
        require(other == target and dict(brief,prompt=req["prompt"]) == req and
                not req["images"], "Changed task")
        pairs.append((target,{ARMS[0]:req, ARMS[1]:brief}))
    return pairs


def request_digests(req, ask):
    return [sha(ask.body(**dict(req,max_tokens=n))) for n in (req["max_tokens"],4096)]


def packet(k, source, pin):
    sealed = (source/"sealed.json").read_bytes()
    require(sha(sealed) == pin, "Wrong optical seal")
    bindings = decode(sealed)
    config = (source/"inputs.json").read_bytes()
    require(sha(config) == bindings["inputs"], "Changed optical settings")
    opts = decode(config)
    require((opts["fold"], opts["nbest"], opts["images"], opts["language"], opts["decoder"], opts["frequency"]) ==
            (k, 20, IMAGES[k], MODELS[k], DECODER_HASH, FREQ_HASH), "Wrong fit or sources")
    require(all(re.fullmatch("[0-9a-f]{64}",opts[name]) for name in ("training","last")), "Missing model hash")
    prompts = (CODE/"config/corrector.md").read_bytes()
    require(sha(prompts) == INSTRUCTIONS, "Changed prompt")
    picked = targets(k)
    require(set(bindings["pages"]) == {f"p{p:03d}.json" for p in picked}, "Different page roster")
    jobs, manifest, hashes = {}, [], {a:set() for a in ARMS}
    ask = Ask(Client(True),None)
    rows = 0
    for i, p in enumerate(picked):
        name = f"p{p:03d}.json"
        raw = (source/"readings"/name).read_bytes()
        require(sha(raw) == bindings["pages"][name]["reading"], "Changed projection")
        record = decode(raw)
        pairs = questions(p,record,prompts.decode())
        rows += len(record["lines"])
        for arm in ARMS[::1 if i%2 == 0 else -1]:
            work = [(t,requests[arm]) for t,requests in pairs]
            jobs[p,arm] = work
            calls = []
            for t,req in work:
                bodies = request_digests(req,ask)
                require(len(set(bodies)) == 2 and not hashes[arm].intersection(bodies), "Duplicate call in arm")
                hashes[arm].update(bodies)
                calls.append(dict(targets=list(t),bodies=bodies))
            manifest.append(dict(page=p,arm=arm,source=sha(raw),calls=calls))
    require(rows == COUNTS[k] and hashes["full"] and len(hashes["full"]) == len(hashes["first"]), "Row count")
    return dict(fold=k,reader=ALIAS,seal=pin,weights=opts["last"],training=opts["training"],
                instructions=INSTRUCTIONS,rows=rows,orders=manifest), jobs


def summary(plan):
    whole = [c for m in plan["orders"] if m["arm"] == "full" for c in m["calls"]]
    brief = [c for m in plan["orders"] if m["arm"] == "first" for c in m["calls"]]
    require([c["targets"] for c in whole] == [c["targets"] for c in brief], "Different targets")
    return dict(fold=plan["fold"],pages=len(plan["orders"])//2,rows=plan["rows"],
                groups=len(whole),targets=sum(len(c["targets"]) for c in whole),
                identical=sum(x==y for x,y in zip(whole,brief,strict=True)),digest=sha(encoded(plan)))


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("fold",type=int,choices=(3,4))
    cli.add_argument("--source",type=Path,required=True)
    cli.add_argument("--pin",required=True)
    cli.add_argument("--plan",type=Path,required=True)
    cli.add_argument("--verify",action="store_true")
    args = cli.parse_args()
    plan, _ = packet(args.fold,args.source,args.pin)
    if not args.verify:
        write(args.plan,plan)
    require(decode(args.plan.read_bytes()) == plan, "Saved plan differs")
    print(summary(plan))
