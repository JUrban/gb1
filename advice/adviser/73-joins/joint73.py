"""Cross the H61 choices on each page. No key, reader replies or edition changes."""
from collections import Counter
import itertools
import json
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"72-moves"))
import moves72 as m
import passages72 as passages
import joins

SPEC41 = {10: [], 11: [], 12: [12, (11,1,4)], 13: [],
          14: [(14,1,14), 10, (11,5,8), 13, (14,15,16)]}
ACTIVE = ("order", "source")


def table(words, frames, edits):
    def apply(rules):
        ops = [dict(e, place=rules.get(e["src"])) for e in edits]
        out, missed = m.C.apply(words, ops, rows=frames, page="P", moves=ACTIVE)
        assert not missed
        return out

    baseline = apply({})
    ids = Counter(m.signature(baseline))
    default = m.visible(baseline)
    axes = []
    kinds = []
    lines = []
    for kind, choices, entries in joins.find_places(edits, 60):
        seen = [default]
        options = [{}]
        for rule in choices:
            variant = m.visible(apply(rule))
            if variant not in seen:
                options.append(rule)
                seen.append(variant)
        if len(options) > 1:
            kinds.append(kind)
            axes.append(options)
            lines.append({e["src"] for e in entries})
    out = {}
    for pick in itertools.product(*(range(len(a)) for a in axes)):
        chosen = [axis[i] for axis, i in zip(axes, pick)]
        rules = {k:v for r in chosen for k,v in r.items()}
        assert len(rules) == sum(map(len, chosen))
        trial = apply(rules)
        assert Counter(m.signature(trial)) == ids
        out[pick] = trial
    counts = dict(places=len(axes), kinds=kinds, combinations=len(out),
                  readings=len({tuple(m.visible(t)) for t in out.values()}),
                  shared_lines=sum(bool(a & b) for a,b in itertools.combinations(lines, 2)))
    return counts, out


def join41(tokens):
    def pos(r,k):
        i, = [i for i,t in enumerate(tokens) if t["row"]==r and t["k"]==k]
        return i
    added = [i for i,t in enumerate(tokens) if t.get("anchor")== (11,8) and t.get("new")]
    assert len(added)==3 and added==list(range(added[0],added[0]+3))
    if added[0]==pos(11,4)+1:
        assert pos(11,8)+1==pos(13,1)
        return "back_after_4"
    if added[0]==pos(11,8)+1:
        assert added[-1]+1==pos(13,1)
        return "between"
    assert pos(11,8)+1==pos(13,1) and added[0]==pos(13,2)+1
    return "after_move"


def study():
    raw = Counter()
    for path in sorted(m.screen.published()):
        words, frames = m.terms(path)
        tally, _ = table(words, frames, m.edits(path))
        raw.update(packets=1, affected=int(tally["places"]>0),
                   multiple=int(tally["places"]>1), collisions=int(tally["combinations"]>tally["readings"]),
                   shared_pairs=tally["shared_lines"])
        raw.update(tally["kinds"])
    local = {}
    with patch.dict(passages.LAYOUT,{41:SPEC41}):
        for n in (41,75,101):
            base,ops = passages.layout(n)
            counts, results = table(base,set(passages.LAYOUT[n]),ops)
            if n==41:
                assert counts["kinds"]==["meet","edge","edge"]
                counts["position"] = {"".join(map(str,k)):join41(v) for k,v in results.items()}
            if n==75:
                assert counts["kinds"]==["meet","edge","edge"]
                counts["right_pair"] = {"".join(map(str,k)):not passages.evidence(n,v)["failed_valuations_AB"]
                                        for k,v in results.items()}
            local[n] = counts
    cases = passages.passages()
    expansion = {29:cases[29]["stay"]["struck_phrase"],54:cases[54]["stay"]["exclamation_attached"]}
    return dict(raw=raw, layout=local, expanded=expansion)


if __name__=="__main__":
    print(json.dumps(study(), indent=2, sort_keys=True))
