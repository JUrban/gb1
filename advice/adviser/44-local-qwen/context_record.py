"""Private Astra contextual edits. No generation. Only a supplied page and its declared neighbours."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import tempfile

MODEL = "gpt-6.3-astra"
PIPELINE = "astra-independent-v1"
FIELDS = {"text","note","conjecture","confidence","role"}
LEVELS = {"low","medium","high"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate key")
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def nonempty(s):
    return isinstance(s,str) and bool(s.strip())


def validate_fields(patch):
    for name,value in patch.items():
        require(name in FIELDS and (nonempty(value) or
                (value is None and name in ("conjecture","note"))), "Bad field")
        if name == "confidence":
            require(value in LEVELS, "Unknown confidence")
        if name == "text":
            require(value.count("$") % 2 == 0 and
                    all(value.count(a) == value.count(b) for a,b in ("{}","[]","⟦⟧","⟨⟩")),
                    "Mismatched delimiters")


def apply(first, review):
    """Preserve parent region IDs and geometry. Supplemental regions have explicit insertion points."""
    require(set(review) == {"review","focus","context","changes","supplements"} and
            nonempty(review["review"]), "Supply an assessment, focus, context, changes and supplements")
    regions = [dict(r) for r in first["lines"]]
    n = len(regions)
    require([r["id"] for r in regions] == list(range(1,n+1)), "Unexpected parent IDs")
    for field in ("focus","changes","context","supplements"):
        require(isinstance(review[field],list), "Expected a list")
    focus = review["focus"]
    require(focus and len(focus) == len(set(focus)) and
            all(type(i) is int and 1 <= i <= n for i in focus), "Invalid focus IDs")
    seen = set()
    for change in review["changes"]:
        i = change["id"]
        require(type(i) is int and i in focus and i not in seen and nonempty(change["reason"]),
                "Each changed region needs a unique focus ID and a reason")
        seen.add(i)
        patch = {k:v for k,v in change.items() if k not in ("id","reason")}
        validate_fields(patch)
        r = regions[i-1]
        require(patch and any(r.get(k) != v for k,v in patch.items()), "No change")
        for field,v in patch.items():
            if v is None:
                r.pop(field,None)
            else:
                r[field] = v
    w,h = first["image_size"]
    for add in review["supplements"]:
        require(set(add) == {"after","bbox","text","role","confidence","reason"} and
                type(add["after"]) is int and 0 <= add["after"] <= n and nonempty(add["reason"]),
                "Invalid supplemental region")
        a,b,c,d = add["bbox"]
        require(all(type(i) is int for i in (a,b,c,d)) and 0 <= a < c <= w and 0 <= b < d <= h,
                "Invalid supplement bounds")
        validate_fields({k:v for k,v in add.items() if k in FIELDS})
    return regions


def assemble(root, page, review, now):
    plan = decode((root/"assignment.json").read_bytes())
    require(re.fullmatch("[AB][0-9]{3}",page) and page in plan["pages"], "Outside assignment")
    require(now.tzinfo == timezone.utc and now < datetime.fromisoformat(plan["end_utc"]), "Past cutoff")
    context = review["context"]
    require(type(context) is list and len(set(context)) == len(context) and
            all(k in plan["first"] and k != page and k[0] == page[0] for k in context),
            "Wrong contextual source")
    hashes = {}
    for k in [page]+context:
        require(re.fullmatch("[AB][0-9]{3}", k), "Invalid page ID")
        src = root/"first"/(k+".json")
        hashes[k] = digest(src)
        require(hashes[k] == plan["first"][k], "Changed first reading")
    first = decode((root/"first"/(page+".json")).read_bytes())
    require((first["model"],first["pipeline"],first["stage"],first["page"]) ==
            (MODEL,PIPELINE,"diplomatic",page), "Wrong parent")
    folder = root/"inbox"/page
    require(first["image_sha256"] == digest(folder/"image.png") and
            first["geometry_sha256"] == digest(folder/"geometry.json"), "Wrong images")
    lines = apply(first,review)
    return dict(page=page, model=MODEL, pipeline=PIPELINE, stage="contextual",
                created_utc=now.isoformat(), reader_team=plan["reader_team"],
                image_sha256=first["image_sha256"], geometry_sha256=first["geometry_sha256"],
                parent_sha256=hashes.pop(page), context_sha256=hashes,
                assignment_sha256=digest(root/"assignment.json"), tool_sha256=digest(Path(__file__)),
                lines=lines, **review)


def freeze(path, obj):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            json.dump(obj,f,ensure_ascii=False,indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.chmod(name,0o400)
        os.link(name,path)
    finally:
        os.unlink(name)


def audit(root, page):
    obj = decode((root/"revisions"/(page+".json")).read_bytes())
    review = {k:obj[k] for k in ("review","focus","context","changes","supplements")}
    stamp = datetime.fromisoformat(obj["created_utc"])
    require(obj == assemble(root,page,review,stamp), "Revision replay mismatch")


if __name__ == "__main__":
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("page",nargs="?")
    key = cli.parse_args().page
    root = Path.cwd()
    pages = decode((root/"assignment.json").read_bytes())["pages"]
    if key:
        result = assemble(root,key,decode(sys.stdin.read()),datetime.now(timezone.utc))
        freeze(root/"revisions"/(key+".json"),result)
        audit(root,key)
        print("Verified",key)
    else:
        done = [p for p in pages if (root/"revisions"/(p+".json")).exists()]
        for p in done:
            audit(root,p)
        print("Verified",len(done),"of",len(pages),"remaining",[p for p in pages if p not in done])
