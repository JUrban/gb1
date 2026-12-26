"""Reproduce the difference between reference coverage and precision on agreed emissions."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"scripts"))
import gaps2930
import alignfmt
import collate
from formulas import fnorm


def fixture(formulas):
    tokens = [dict(row=7, struck=False, text="ist")]
    for expr in formulas:
        word = "$"+expr+"$"
        tokens.append(dict(row=7,struck=False,text=word,second=dict(same=True,text=word)))
    return dict(collated=True,tokens=tokens)


def original(formulas):
    """Call the actual score command against one synthetic control. No manuscript file needed."""
    with TemporaryDirectory() as d:
        folder = Path(d)
        (folder/"PB-MathLog27-30.tex").write_text("",encoding="utf-8")
        control = dict(page=14,name="p014",row=7,kind="synthetic",given="ist ¤")
        (folder/"controls.json").write_text(json.dumps([control]),encoding="utf-8")
        (folder/"p014.json").write_text(json.dumps(fixture(formulas)),encoding="utf-8")
        transcript = [dict(k="w",t="ist"),dict(k="m",t="A=B+C")]
        log = io.StringIO()
        with patch.object(gaps2930,"HERE",d), patch.object(alignfmt,"load",return_value={7:dict(spec=[0,1])}), \
                patch.object(alignfmt,"block_of",return_value=dict(tokens=transcript)),redirect_stdout(log):
            gaps2930.cmd_score(SimpleNamespace(out=d,applied=d))
        return log.getvalue()


def agreed(ref, hyp):
    """All normalized formulas of length >= 4 here have two matching reads."""
    def entries(seq):
        return [("m",tuple(fnorm(x))) for x in seq]
    a,b = entries(ref),entries(hyp)
    pairs = collate.align_mixed(a,b)
    extra = exact = different = missing = 0
    for i,j in pairs:
        if i is None:
            extra += 1
        elif j is None:
            missing += 1
        elif a[i] == b[j]:
            exact += 1
        else:
            different += 1
    assert len(a) == exact+different+missing and len(b) == exact+different+extra
    return dict(exact=exact, different=different, extra=extra, missing=missing,
                reference=len(a), emitted=len(b))


if __name__ == "__main__":
    for seq in (["A=B+C"],["A=B+C","D=E+F"]):
        print(original(seq).strip())
        print(agreed(["A=B+C"],seq))
