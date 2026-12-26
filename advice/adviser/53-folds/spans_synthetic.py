"""Both folds, synthetic line data only. Disable model calls and corrupt the last derived record."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import neighbour_eval as primary
import neighbour_read as reader
import neighbours
from qwen_local import Server
import shared_spans as spans
import shared_spans_eval as secondary
from test_neighbour_read import Measure, Stub
from test_neighbours import fake_fold


def fabricate(root,k):
    folder = root/str(k)
    src,plan,sizes,out = [folder/p for p in ("blind","plan.json","sizes.json","out")]
    src.mkdir(parents=True)
    pin = fake_fold(src,k)
    (src/"answers.sha256").write_text(pin+"\n")
    spec,jobs = neighbours.packet(k,src,pin)
    neighbours.write(plan,spec)
    neighbours.write(sizes,reader.sizing(spec,jobs,Measure(21)))
    fake = Stub("read")
    with redirect_stdout(StringIO()), patch.object(reader,"Client",return_value=fake):
        reader.run(k,src,pin,plan,sizes,out,mode="read")
    (out/"answers.sha256").write_text(reader.digest(out/"sealed.json")+"\n")
    for page in neighbours.targets(k):
        name = f"p{page:03d}.json"
        page_record = neighbours.decode((src/"readings"/name).read_bytes())
        for row in page_record["lines"]:
            row.update(spec="T",align="hand",approx=False,text="neu")
        neighbours.write(root/"readings_a1c"/name,page_record)
    print("Synthetic fold",k,"attempts",len(fake.calls))
    return src,plan,sizes,out


def exercise(root):
    (root/"readings_a1c").mkdir()
    folds = {k:fabricate(root,k) for k in (3,4)}
    totals = primary.evaluate(root,folds[3],folds[4])
    a = totals["panels"]["all"]
    assert a["rows"]==a["scored"]==a["words"]==882 and a["targets"]==806
    assert a["errors"]==dict(optical=882,full=76,first=76) and not totals["qualified"]
    pred,prev = root/"derived",root/"previous.json"
    prev.write_text(json.dumps(totals))
    with patch.object(primary,"references",side_effect=AssertionError):
        h = spans.prepare(folds,pred)
        assert spans.prepare(folds,pred,True)==h
    (pred/"answers.sha256").write_text(h+"\n")
    metrics = secondary.evaluate(folds,pred,root,prev)
    result = metrics["panels"]["all"]
    assert result["errors"]==dict(a["errors"],spans=76,row=76)
    assert result["edits"]["accepted"]==806 and not metrics["qualified"]
    print("Synthetic totals",result["errors"])
    answer = pred/"readings.json"
    answer.write_bytes(answer.read_bytes()+b" ")
    with patch.object(primary,"references",side_effect=AssertionError):
        try:
            secondary.evaluate(folds,pred,root,prev)
        except ValueError as exc:
            assert str(exc)=="Changed derived reading"
            print("Rejected changed file before scoring")
        else:
            raise AssertionError("Corruption accepted")


if __name__=="__main__":
    with TemporaryDirectory() as d,patch.object(Server,"request",side_effect=AssertionError):
        exercise(Path(d))
