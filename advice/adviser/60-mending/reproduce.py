"""Two synthetic H50 submissions. The aggregate row counts match, the answered marks differ."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from audit import audit


def submission(base,other):
    name = "fixture"
    mend = base/"mend"
    after = base/"after"
    marks = ["s1","s2"]
    for folder in (mend,after):
        d = folder/"readers"/name
        d.mkdir(parents=True)
        (d/"done.txt").write_text("synthetic\n")
        entry = dict(reader=name,marks=marks,marks_before=marks,planted=False)
        (d.parent/"index.json").write_text(json.dumps([entry]))
    d = mend/"readers"/name
    (d/"answer_v2.md").write_text("example\n")
    (d/"mend.tsv").write_text("".join(
        f"{k}\tmended\tadded citation\tyes\t-\n" for k in ("s1",other)))
    d = after/"readers"/name
    (d/"steps.tsv").write_text("s1\tyes\tpremise\tyes\ns3\tyes\ts1\tyes\n")
    (d/"referee.tsv").write_text("stands\t90\t-\tyes\t0\t0\texample\n")
    return mend,after


def run():
    script = Path(__file__).resolve().parents[3]/"scripts/scholar_loop.py"
    previous = None
    for other in ("s2","s3"):
        with tempfile.TemporaryDirectory() as t:
            mend,after = submission(Path(t),other)
            subprocess.run([sys.executable,"-B",str(script),"mendscore",str(mend),"--after",str(after)],
                           check=True,stdout=subprocess.DEVNULL)
            score = json.loads((mend/"mendscore.json").read_bytes())
            detail = audit(mend,after)["ordinary"]
            print(other,"rows",score.get("as handed in: lines of mend.tsv: mended"),
                  "answered by label",detail["answer_mended"],"extra",detail["extra_rows"],
                  "unanswered",detail["answer_unanswered"],"unlisted on recheck",detail["recheck_unlisted"])
            if previous is not None:
                print("Identical mendscore.json counts",previous==score)
            previous = score


if __name__=="__main__":
    run()
