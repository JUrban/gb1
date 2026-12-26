"""Verify Astra repeat queue prefixes and allow scoring only after closure and primary replay."""
from datetime import datetime, timezone
from pathlib import Path

from astra_repeat import TEAMS, check_issued, digest, plan
from context_sources import STOP, utc
from reader_ledger import checked, receipt, verify
from transfer import require, sha, decode

SCHEDULE = "a2fb51befba39d9c9d01cd3c5a88097e62de2daf0153077a017946fca696f9a9"
REVISION = "0fc52978badfa36011c87867a9f950c3f22a847e"
PIPELINE = "astra-image-repeat-v1"
MODEL = "gpt-6.3-astra"


def queues(schedule):
    return {t:[(g,p) for g,group in enumerate(schedule) for p in group[t]] for t in TEAMS}


def closed(schedule, recorded, stamp):
    """Use completed prefixes only and keep the fixed audit separate."""
    work = queues(schedule)
    require(set(recorded)==set(work), "Missing session")
    counts = {}
    for team,jobs in work.items():
        n = len(recorded[team])
        require(set(jobs[:n]) == recorded[team], "Gap or foreign page")
        counts[team] = n
    total = sum(counts.values())
    require(total == sum(map(len,work.values())) or stamp >= utc(STOP), "Queue still open")
    complete = []
    for group,assign in enumerate(schedule):
        complete.append(all((group,p) in recorded[t] for t,pages in assign.items() for p in pages))
    prefix = 0
    for done in complete[1:]:
        if not done:
            break
        prefix += 1
    selected = {(t,g,p) for t,jobs in work.items() for g,p in jobs
                if (g==0 and complete[0]) or 1<=g<=prefix}
    stats = dict(completed=counts, remaining={t:len(work[t])-n for t,n in counts.items()},
                 audit_complete=complete[0], expansion_groups=prefix,
                 unpooled=total-len(selected))
    return selected,stats


def roster(root, base, ledger):
    """Read only assignment and receipt metadata. Require the exact closed output population."""
    check_issued(checked(root,base))
    schedule = plan()
    require(digest(schedule)==SCHEDULE,"Wrong repeat plan")
    recorded = {t:set() for t in TEAMS}
    locations = {}
    for t,jobs in queues(schedule).items():
        by_page = {p:g for g,p in jobs}
        run = f"repeat-{t}-astra"
        registered = decode(checked(ledger,Path(run)/"reader.json").read_bytes())["identity"]
        require((registered["run"],registered["reader"],registered["model"],registered["pipeline"],
                 registered["revision"]) == (run,"astra",MODEL,"astra_repeat.py",REVISION), "Session changed")
        for path in checked(ledger,Path(run)/"units").glob("*.json"):
            p = path.stem
            require(p in by_page, "Foreign receipt")
            g = by_page[p]
            recorded[t].add((g,p))
            folder = base/"astra-reader"/"repeat"/f"g{g:02d}-{t}"
            loc = folder/"readings"/(p+".json")
            data = decode(checked(ledger,receipt(run,p)).read_bytes())
            require((data["run"],data["unit"])==(run,p) and set(data["outputs"])=={str(loc)}
                    and set(data["parents"])=={"packet-prep/batch"}, "Misbound receipt")
            locations[t,g,p] = loc,data["outputs"][str(loc)],sha(path.read_bytes())
    selected,stats = closed(schedule,recorded,datetime.now(timezone.utc))
    archive = checked(root,base/"astra-reader"/"repeat")
    files = {f.relative_to(root) for f in archive.glob("*/readings/*.json")}
    require(files == {f for f,_,_ in locations.values()}, "Unregistered output")
    return schedule,locations,selected,stats


def validate(root, base, ledger, schedule, locations, bindings):
    """Check all submitted records including incomplete groups, without pooling partial data."""
    for (team,g,page), (path,expected,commitment) in locations.items():
        run = f"repeat-{team}-astra"
        require(verify(root,ledger,run,page)==1,"Wrong output count")
        raw = checked(ledger,receipt(run,page)).read_bytes()
        require(sha(raw)==commitment,"Changed receipt")
        unit = decode(raw)
        assignment = path.parent.parent/"assignment.json"
        copy = base/"astra-private"/f"repeat-g{g:02d}-{team}.json"
        data = checked(root,assignment).read_bytes()
        require(sha(data)==unit["inputs"][str(assignment)] and data==checked(root,copy).read_bytes(),
                "Changed assignment")
        meta = decode(data)
        require((meta["plan_sha256"],meta["pages"],meta["group"],meta["team"],meta["end_utc"],
                 meta["model"],meta["pipeline"])==(SCHEDULE,schedule[g][team],g,team,STOP,MODEL,PIPELINE),
                "Unplanned session")
        files,binding = bindings[page]
        for field in ("image","geometry"):
            require(unit["inputs"][str(files[field])]==getattr(binding,field),"Different originals")
        tools = {"assignment.json":sha(data)}
        for name,h in meta["checksums"].items():
            f = (base/"astra-reader" if name=="training/index.json" else assignment.parent)/name
            require(unit["inputs"][str(f)]==h,"Tool or instructions changed")
            if name not in ("inputs.json","queue.txt"):
                tools[name]=h
        item = checked(root,path).read_bytes()
        require(sha(item)==expected,"Uncommitted reading")
        d = decode(item)
        require((d["page"],d["stage"],d["reader_team"],d["repeat_group"],d["model"],d["pipeline"])==
                (page,"diplomatic",team,g,MODEL,PIPELINE),"Wrong repeat record")
        require(utc(meta["created"])<=utc(d["created_utc"])<utc(STOP) and d["tools_sha256"]==tools,
                "Invalid submission time or tools")
        require(d["image_sha256"]==binding.image and d["geometry_sha256"]==binding.geometry,
                "Wrong image binding")
