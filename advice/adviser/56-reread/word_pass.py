"""Adapt the H27 protocol to each reader's own second pass. No transcription inputs."""
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import re
import shutil
import sys

from proof_pass import current, window
from material import tree
from roster import check, digest, decode, put, save_new, roster, FIRST, projection, ROOT
sys.path.insert(0,str(ROOT/"scripts"))
import scholar_words as sw

PAIRS = {"r4":[8,9],"r2":[41,42]}


def prompt():
    orig = (ROOT/"config/scholar_words.md").read_text()
    start = orig.index("  About one word")
    stop = orig.index("  That is your task.")
    msg = ("  Look for mistaken words, wrong endings and missing or extra words. "
           "Read the passage as a whole, consider what it argues and go back to the ink with that in mind.")
    orig = orig[:start]+msg+orig[stop:]
    start = orig.index("`Wort?`")
    stop = orig.index("`first:`",start)
    return orig[:start]+"no calibrated doubt marks are supplied here. "+orig[stop:]


def draft(data,base,name,p):
    readings,pins = current(data,base,name,p)
    rows = []
    optical,source = projection(data,p)
    check(source==pins[0])
    for r in optical:
        key = f'{r["line"]:02d}'
        words = sw.clean(readings[key]).split()
        rows.append(dict(row=r["line"],toks=words,ps=[1.0]*len(words),
                         first=(r.get("lm_text") or "").split(),
                         crop=(data/f"linecrops/p{p:03d}/l{key}.jpg").is_file()))
    return rows,pins


@contextmanager
def optical_only(data,rows):
    """Use only the formatting, never the default reference-bearing H27 loader."""
    def blocked(*args,**kwargs):
        raise ValueError("Unexpected call to historical loader")
    with patch.object(sw,"HERE",str(data.parent)), patch.object(sw,"page_reading",rows.__getitem__), \
         patch.object(sw,"_answers",blocked), patch.object(sw,"_scored",blocked), \
         patch.object(sw,"neighbour_text",blocked):
        yield


def start(data,base,name,team,out):
    group = PAIRS[team]
    rd = out/"readers"/team
    check(not out.exists() and name in ("astra","qwen"))
    rd.mkdir(parents=True)
    put(rd/"TASK.md",prompt().encode())
    fold, = {roster()[1][p] for p in group}
    parents = {}
    for p in group:
        d = rd/f"page{p:03d}"
        d.mkdir()
        rows,pins = draft(data,base,name,p)
        parents[str(p)] = pins
        with optical_only(data,{p:rows}):
            text = sw.page_text(p)
        text = text[:text.index("`Wort?`")]+text[text.index("Under some rows"):]
        put(d/"text.md",text.encode())
        for q in window(p,roster()[1]):
            if abs(q-p)!=1 or q in group:
                continue
            lines,parents[str(q)] = draft(data,base,name,q)
            label = "before.md" if q<p else "after.md"
            kind = "ink pass" if q in FIRST else "optical draft"
            body = [f"# Page {q} for context ({kind})",""]
            body.extend(" ".join(row["toks"]) for row in lines if row["toks"])
            put(d/label,("\n".join(body)+"\n").encode())
    save_new(out/"readers/index.json",[dict(reader=team,fold=fold,pages=group)])
    return dict(model=name,reader=team,parents=parents,inputs=tree(out))


def spots(path,rows,phase,prior=None):
    """Check all positions in the original numbering. No silently skipped TSV lines."""
    predict = phase=="forecasts"
    check(predict or phase=="decisions")
    lines = (path/(phase+".tsv")).read_text().splitlines()
    fields = [line.split("\t") for line in lines if line.strip()]
    read = sw.forecasts(path) if predict else sw.decisions(path)
    check(len(read)==len(fields) and (not predict or len(read)<=30))
    by_key = {r["row"]:r["toks"] for r in rows}
    keys = set()
    for item,line in zip(read,fields,strict=True):
        check(len(line)==(6 if predict else 7))
        i,k,ins = addr = (item["row"],item["k"],item["ins"])
        check(addr not in keys and i in by_key and int(not ins)<=k<=len(by_key[i]))
        keys.add(addr)
        if predict:
            check(item["current"]==("" if ins else by_key[i][k-1]))
            check(1<=len(item["cands"])<=3 and item["reason"])
        else:
            check(re.fullmatch(r"[0-9]{1,3}%?",line[4].strip()) and item["cert"]<=100
                  and item["ink"] and item["argument"])
            verdict = item["verdict"]
            check(verdict in {"keep","change","open"} and (addr in prior or verdict=="change"))
            if verdict=="change":
                check(item["new"]=="-" and not ins or sw.clean(item["new"]))
    if not predict:
        check(prior<=keys)
    return keys


def pin_files(root,pins):
    for path,pin in pins.items():
        check(digest((root/path).read_bytes())==pin)


def seal(data,base,out,meta,ink=None,*,allow_later=False):
    team = meta["reader"]
    group = PAIRS[team]
    rd = out/"readers"/team
    marker = rd/("done.txt" if ink else "step1_done.txt")
    check(marker.read_text().strip()=="DONE")
    pin_files(out,meta["inputs"])
    if ink:
        pin_files(out,ink)
    files = [marker]
    count = {}
    for p in group:
        path = rd/f"page{p:03d}"
        rows,pins = draft(data,base,meta["model"],p)
        check(meta["parents"][str(p)]==pins)
        prior = spots(path,rows,"forecasts")
        if ink:
            count[str(p)] = len(spots(path,rows,"decisions",prior))
            files.append(path/"decisions.tsv")
        else:
            check(allow_later or not (path/"decisions.tsv").exists())
            check((path/"argument.md").read_text().strip())
            count[str(p)] = len(prior)
            files.extend([path/"argument.md",path/"forecasts.tsv"])
    for f in files:
        f.chmod(0o400)
    return dict(counts=count,outputs={str(f.relative_to(out)):digest(f.read_bytes()) for f in files})


def image_step(data,base,gallery,out,meta,prior):
    """Call the original H27 sheet builder on a sealed pair and the already restricted gallery."""
    team = meta["reader"]
    group = PAIRS[team]
    k, = {roster()[1][p] for p in group}
    check(seal(data,base,out,meta)==prior)
    gal = out/f"gallery_f{k}"
    source = gallery/f"f{k}"
    check((source/"index.json").is_file())
    shutil.copytree(source,gal)
    rows = {p:draft(data,base,meta["model"],p)[0] for p in group}
    with optical_only(data,rows):
        sw.cmd_ink(SimpleNamespace(out=out))
    rd = out/"readers"/team
    check(tree(source)==tree(rd/"gallery")==tree(gal))
    pin_files(out,prior["outputs"])
    return tree(out)
