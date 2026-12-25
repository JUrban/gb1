"""The notes builder counts a reference word that the reading leaves out (found by the second worker, advice/adviser/20-notes)."""
import contextlib, io, json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "scripts", "ms1927"), os.path.join(ROOT, "scripts")]


def test_omitted_words_are_counted():
    import notes_sheet
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/C/readings")
        json.dump(["katze", "hund"], open(f"{d}/lexicon.json", "w"))
        json.dump([{"page": 1, "text": "hier steht eine katze und dort eine katze auch und ein hund und noch ein hund"}], open(f"{d}/reference.json", "w"))
        first = "hier steht eine und dort eine auch und ein hand und noch ein hand"
        json.dump({"lines": [{"lm_text": first, "greedy": first}]}, open(f"{d}/C/readings/x.json", "w"))
        old = (notes_sheet.P, notes_sheet.BP, sys.argv)
        notes_sheet.P, notes_sheet.BP, sys.argv = d, {1: ["x"]}, ["notes_sheet.py", "C", f"{d}/out.md", "--lexicon", d]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                notes_sheet.main()
        finally:
            notes_sheet.P, notes_sheet.BP, sys.argv = old
        out = open(f"{d}/out.md", encoding="utf-8").read()
    s1, s3 = out.split("## 1.")[1].split("## 2.")[0], out.split("## 3.")[1]
    assert "**hand**: right 0 times, wrong 2 times: hund (2)" in s1, s1
    assert "**katze** (2 / 2)" in s3 and "**hund** (2 / 2): wrote hand (2)" in s3, s3
