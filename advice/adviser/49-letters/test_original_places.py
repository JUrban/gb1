"""Artificial tokens only."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest import TestCase

from original_places import expected, audit, fnorm

FIRST, SECOND = "$A+B=C$", "$B+C=C$"
LOOKS = [dict(collator=u, second=v, places=[0], judged="second") for u, v in ("AB", "BC")]


class Checks(TestCase):
    def test_batch(self):
        for looks in (LOOKS, LOOKS[::-1]):
            self.assertEqual(expected(FIRST, looks), fnorm(SECOND))
            t = dict(text="$C+B=C$", third=dict(was=FIRST, looks=looks, settles=True))
            self.assertEqual(audit([t])["settled_difference"], 1)
            t["text"] = SECOND
            self.assertEqual(audit([t])["printed_difference"], 0)

    def test_invalid(self):
        for looks in (LOOKS*2, [dict(LOOKS[0], places=[-1])], [dict(LOOKS[0], places=[1])]):
            with self.assertRaises(ValueError):
                expected(FIRST, looks)

    def test_repeated(self):
        a = dict(LOOKS[0], places=[0])
        b = dict(LOOKS[0], second="D", places=[1])
        self.assertEqual(expected("A+A", [a, b]), fnorm("B+D"))
        self.assertEqual(expected("A+A", [a, dict(b, judged=None)]), fnorm("B+A"))


def exercise():
    """End to end through the worker's own packet and apply functions. No checked-in inputs."""
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
    import letters
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for sub in ("lists", "pages", "lines"):
            (base / sub).mkdir()
        for name, first, second in (("T", FIRST, SECOND), ("R", FIRST, FIRST)):
            tokens = [dict(text=first, row=i, struck=False, second=dict(text=second, same=first == second))
                      for i in range(3)]
            lines = [dict(line=i, bbox=[10, 10+i*80, 300, 70+i*80]) for i in range(3)]
            (base / "lists" / (name+".json")).write_text(json.dumps(dict(tokens=tokens)))
            (base / "lines" / (name+".json")).write_text(json.dumps(dict(lines=lines)))
            Image.new("L", (320, 260), 255).save(base / "pages" / (name+".png"))
        key, out = str(base / "key.json"), str(base / "out")
        with redirect_stdout(io.StringIO()):
            letters.cmd_packet([out, key, f"{base}:{base}/lists"])
            questions = json.loads(Path(key).read_bytes())
            assert len(questions) == 2 and all(len(q["rows"]) == 3 for q in questions)
            with (base / "out/j1/answers.tsv").open("x") as f:
                for q in questions:
                    winner, = [l for l, name in q["label"].items() if name == "second"]
                    for row in q["rows"]:
                        print(q["q"], row["row"], winner, 99, "synthetic", sep="\t", file=f)
            letters.cmd_apply([key, out, str(base / "lists"), "--by", "synthetic"])
        data = json.loads((base / "lists/T.json").read_bytes())
        tokens = data["tokens"]
        print("Original", FIRST, "second", SECOND, "printed", tokens[0]["text"])
        print(json.dumps(audit(tokens), sort_keys=True))


if __name__ == "__main__":
    exercise()
