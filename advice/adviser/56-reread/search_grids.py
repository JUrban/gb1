"""Build matched and shifted Qwen galleries from blind, sealed line searches."""
from argparse import ArgumentParser
from itertools import groupby
import os
from pathlib import Path

from ink_search import packets, MODE, WEIGHTS, words
from local_pass import Client, identity, ink, look
from lookup import revise
from reader_ledger import receipt, verify
from roster import check, digest, decode, save_new

METHODS = ("original","matched","shifted")


def replace(original,current,proposals):
    """Use one new label per row, retaining current words in preference to unrelated ones."""
    options = {w for choices in proposals for w in choices}
    free = sorted((i for i,w in enumerate(original) if w not in options),
                  key=lambda i:(original[i] in current,-i))
    result = list(original)
    used = set(result)
    for choices in proposals:
        if not free:
            break
        for word in choices:
            if word not in used:
                result[free.pop(0)] = word
                used.add(word)
                break
    check(len(set(result))==len(original))
    return result


def rotated(queries):
    offset = 0
    for _,group in groupby(queries,key=lambda item:item["page"]):
        items = list(group)
        check(len(items)>=2)
        for i,item in enumerate(items):
            other = items[(i+1)%len(items)]
            count = len(other["rows"])
            yield offset+(i+1)%len(items),[other["rows"][j%count] for j in range(len(item["rows"]))]
        offset += len(items)


def ranked(rows):
    return [[rec["word"] for rec in row["ranked"]] for row in rows]


def generate(path,methods,targets,req,bank):
    """Regenerate actual requests. Alter only the grid cells and their labels."""
    original = look._gallery_examples(path,targets,bank)
    check(methods["original"]==[w for w,_ in original])
    by_label = dict(original)
    for m in METHODS:
        selected = [(w,by_label[w] if w in by_label else look._prepared_file(path,bank[w][0]))
                    for w in methods[m]]
        check(all(f is not None for w,f in selected))
        yield m,revise(req,original,selected)


def check_entries(rows,entries,allowed):
    current = set()
    for row,(j,text,file) in zip(rows,entries,strict=True):
        check(row["row"]==j and row["text"]==digest(text.encode()))
        check(row["image"]==digest(file.read_bytes()))
        current.update(words(text))
        candidates, = ranked([row])
        check(len(set(candidates))==len(candidates)<=30 and set(candidates)<=set(allowed)-words(text))
    return current


def build(root,base,ledger):
    run = "ink-search12"
    verify(root,ledger,run,"batch")
    raw = (ledger/receipt(run,"batch")).read_bytes()
    source = base/"search-a.json"
    frozen = source.read_bytes()
    check(decode(raw)["outputs"][source.relative_to(root).as_posix()]==digest(frozen))
    obj = decode(frozen)
    jobs,pins = packets(root,base,ledger)
    check(obj["pipeline"]==MODE and obj["parents"]==pins and obj["weights"]==list(WEIGHTS))
    queries = obj["queries"]
    client = Client(replay=True)
    records = []
    rotations = list(rotated(queries))
    pos = 0
    for p,items in groupby(jobs,key=lambda job:job[1]):
        group = list(items)
        folder = base/f"qwen/pilot/look/f{group[0][0]}"
        bank = look._gallery_index(folder,p)
        for job,(targets,req) in zip(group,ink(folder,p),strict=True):
            query = queries[pos]
            other,control = rotations[pos]
            k,page,key,original,entries,allowed = job
            check(query["page"]==p==page and query["fold"]==k and query["request"]==key)
            check(query["labels"]==original and query["candidates"]==digest("\n".join(allowed).encode()))
            current = check_entries(query["rows"],entries,allowed)
            matched = ranked(query["rows"])
            shifted = ranked(control)
            labels = dict(original=original,matched=replace(original,current,matched),
                          shifted=replace(original,current,shifted))
            hashes = {m:identity(client,q) for m,q in generate(folder,labels,targets,req,bank)}
            check(hashes["original"][0]==key)
            for m in METHODS:
                check((labels[m]==labels["original"])==(hashes[m]==hashes["original"]))
            records.append(dict(page=p,rows=[r.key for r in targets],labels=labels,requests=hashes,
                                matched=matched,shifted=shifted,control=other))
            pos += 1
    check(len(queries)==len(records)==73)
    return dict(search=digest(raw),requests=records)


if __name__=="__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("base",type=Path)
    cli.add_argument("ledger",type=Path)
    cli.add_argument("destination",type=Path)
    args = cli.parse_args()
    save_new(args.destination,build(args.root.resolve(),args.base.resolve(),args.ledger.resolve()))
    print("Rebuilt",digest(args.destination.read_bytes()))
