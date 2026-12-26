"""Plan separate Astra image repeats using page IDs and prior assignments only."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from context_sources import MAPS, TEAMS, groups
from transfer import order, require, sha

FIRST = dict(r1="A102 A108 A109",r2="A110 A111 A112",r3="A113 A114 A115",r4="A116 A117")
REVIEW = dict(zip(groups(), ("r"+n for n in "4214232324133111"), strict=True))
SHEETS = ("B022 B024 B026", "B023 B027", "B046 B050", "B047 B051")
PANEL = dict(r1="A005 B021 A036 A052",r2="A036 A005",r3="B038 B062",r4="B062 A052 B021 B038")


def rank(value):
    return sha(("astra-repeat-v1/"+value).encode())


def excluded():
    seen = {team:set(FIRST[team].split()) | MAPS.get(team,set()) for team in TEAMS}
    for group, (_,visible) in groups().items():
        seen[REVIEW[group]].update(visible)
    for ids in seen.values():
        for sheet in SHEETS:
            if ids.intersection(sheet.split()):
                ids.update(sheet.split())
    return seen


def check_issued(base):
    """Check all four first queues and all visible IDs, including unreviewed groups."""
    for team in TEAMS:
        queue = base/"astra-reader"/"teams"/team/"queue.txt"
        require(queue.read_text().split() == FIRST[team].split(), "Unexpected first assignment")
    for group,(pages,visible) in groups().items():
        path = base/"astra-private"/f"issued-{group}.json"
        copy = base/"astra-reader"/"review"/group/"assignment.json"
        d = json.loads(path.read_bytes())
        require(copy.read_bytes() == path.read_bytes() and d["group"] == group
                and d["reader_team"] == REVIEW[group] and d["pages"] == pages
                and sorted(d["first"]) == visible, "Review exposure differs")


def match(pages, allowed, cap=5):
    """Deterministic augmenting paths through eligible reader slots."""
    slots = {}
    def place(p, visited):
        for i in range(cap):
            for team in sorted(allowed[p],key=lambda t:rank(p+"/"+t)):
                slot = i,team
                if slot in visited:
                    continue
                visited.add(slot)
                if slot not in slots or place(slots[slot],visited):
                    slots[slot] = p
                    return True
        return False
    for p in sorted(pages,key=lambda p:(len(allowed[p]),rank(p))):
        require(place(p,set()),"No complete assignment")
    return {p:t for (_,t),p in slots.items()}


def plan():
    seen = excluded()
    allowed = {p:{t for t in TEAMS if p not in seen[t]} for p in order()}
    audit = {t:PANEL[t].split() for t in TEAMS}
    subset = set().union(*MAPS.values())
    require(Counter(p for pages in audit.values() for p in pages) == Counter({p:2 for p in subset})
            and all(allowed[p] == {t for t in TEAMS if p in audit[t]} for p in subset), "Wrong audit panel")
    for sheet in SHEETS:
        for p,t in match(sheet.split(),allowed,cap=1).items():
            allowed[p] = {t}
    a,b = [sorted((p for p in order() if p[0]==v and p not in subset),key=rank) for v in "AB"]
    result = [audit]
    for i in range(9):
        pages = a[i*13:i*13+13]+b[i*7:i*7+7]
        teams = match(pages,allowed)
        result.append({t:sorted((p for p in pages if teams[p]==t),key=rank) for t in TEAMS})
    require(Counter(p for row in result for team in TEAMS for p in row[team]) ==
            Counter(order()) + Counter(subset), "Missing or duplicate pages")
    return result


def digest(schedule):
    return sha(json.dumps(schedule,sort_keys=True,separators=(",",":")).encode())


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--check-issued",type=Path)
    opt = cli.parse_args()
    if opt.check_issued:
        check_issued(opt.check_issued)
    schedule = plan()
    print(digest(schedule))
    print({t:sum(len(row[t]) for row in schedule) for t in TEAMS})
