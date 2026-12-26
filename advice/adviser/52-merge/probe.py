"""Reproduce the two-readings classification issues on invented text only."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import two_readings as t


def classify(a, b):
    return t.classify(*[[dict(core=t.core(w)) for w in t.split_text(s)] for s in (a, b)])


if __name__ == "__main__":
    for a, b in [("haus tür", "haustür rot"), ("haustür rot", "haus tür"),
                 ("haus tür", "haustür rot blau grün"), ("vor haus tür endet", "nach haustür beginnt"),
                 ("ab", "aber"), ("ist", "isst"), ("¤", "¤"), ("¤", "$x$")]:
        print(a, "|", b, "=>", classify(a, b))
