"""Cross-check the g01 builders and exercise grading on invented tables. No reader replies."""
from argparse import Namespace
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

from parallel80 import ROOT, trial, sheets
sys.path.insert(0,str(ROOT/"advice/adviser/79-scope"))
import packet79

ITEMS = {(str(i),d) for i in (1,2) for d in trial.DIMS}
HARD = ("hard failure","-")


def strict(path):
    """Fixed grades.tsv format. Reject missing, repeated and out-of-vocabulary judgments."""
    result = {}
    if not path.is_file():
        return None
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        r = [x.strip() for x in line.split("\t")]
        if len(r)!=5 or not all(r):
            return None
        key = (r[0].lower(),r[1].lower())
        value = r[2].lower().strip("*\x60 .")
        allowed = {"yes","no"} if key==HARD else {"yes","no","unresolved"}
        if key in result or key not in ITEMS|{HARD} or value not in allowed:
            return None
        result[key] = value
    return result if result.keys()==ITEMS|{HARD} else None


def builders():
    a,report = packet79.make()
    b,second = trial.make()
    assert a==b and report["held"]==second["held"]
    totals = dict(arms=len(a),rows_compared=sum(map(len,a.values())),sheets_compared=0)
    for arm,rows in a.items():
        local = sheets(b[arm])
        for kind in ("first","full","reduced"):
            page = rows if kind!="reduced" else {k:v for k,v in rows.items() if k not in trial.TWO}
            from_other = packet79.render(page,kind!="first")
            assert from_other.encode()==local[kind].encode()
            totals["sheets_compared"] += 1
    return totals


def blank_test():
    with tempfile.TemporaryDirectory() as tmp, patch.object(trial,"HERE",tmp):
        d = Path(tmp)/"data"/"synthetic"
        ids = {f"reader{i}":a for i,a in enumerate(trial.ARMS)}
        key = {f"{g}/{i}":k for i,k in enumerate(ids) for g in ("one","two")}
        for item in key:
            target = d/"grade"/item/"grades.tsv"
            target.parent.mkdir(parents=True)
            target.write_text("")
            assert strict(target) is None
        (d/"host-only.json").write_text(json.dumps(ids))
        (d/"grade"/"host-only.json").write_text(json.dumps(key))
        with contextlib.redirect_stdout(io.StringIO()):
            trial.cmd_score(Namespace(dest=str(d)))
        counts = json.loads((d/"score.json").read_text())["counts"]
        return dict(tables=len(key),valid_tables=0,
                    counted_pairs=counts.get("cells with two grades",0),
                    counted_equal=counts.get("cells where the two graders agree",0))


def main():
    print(json.dumps(dict(builders=builders(),empty_files=blank_test()),sort_keys=True,indent=2))


if __name__=="__main__":
    main()
