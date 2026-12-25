"""Run CLI on invented data with the recorded row counts. No external files required."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from reconstruct import mapping

HERE = Path(__file__).resolve().parent


def smoke():
    geo = json.loads((HERE / "results.json").read_text())
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        (d / "readings").mkdir()
        for p, name in mapping().items():
            lines = [
                {
                    "line": i,
                    "lm_text": "blaues papier"
                    if i in (0, 1)
                    else "eins zwei drei später",
                }
                for i in range(geo[str(p)]["rows"])
            ]
            (d / "readings" / (name + ".json")).write_text(
                json.dumps({"page": name, "lines": lines})
            )
        key = d / "test.json"
        sizes = {
            1: 230,
            2: 198,
            3: 248,
            4: 431,
            6: 168,
            7: 224,
            8: 156,
            9: 294,
            10: 260,
            13: 144,
            20: 203,
            21: 126,
            90: 102,
        }
        key.write_text(
            json.dumps([{"page": p, "text": "eins " * n} for p, n in sizes.items()])
        )
        for g in ["early", "four"]:
            for tool in ("echoes", "replay"):
                args = [
                    sys.executable,
                    "-B",
                    str(HERE / (tool + ".py")),
                    str(d),
                    "--group",
                    g,
                ]
                if tool == "replay":
                    args.append(str(key))
                z = json.loads(subprocess.check_output(args))
                print(g, tool, len(z), "records")
                if tool == "replay" and not all(
                    s["bounds"]["in_order"] == s["scores"]["original"][1:]
                    for s in z.values()
                ):
                    raise ValueError("bad baseline")


if __name__ == "__main__":
    smoke()
