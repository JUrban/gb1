"""The rows of notes/transcription_doubts.md that an edition page shows next to the transcription."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "src"), os.path.join(HERE, "scripts"), HERE]
from edition import build as B  # noqa: E402

DOUBTS = """# Doubts

## Checked against the ink by independent readers (a date)

| page | row | transcription | reading supported by the ink | evidence |
|---|---|---|---|---|
| 37 | 13 | Evidente Sätze | abundante Sätze | nine occurrences |

## Some other section

| page | row | transcription | proposal | note |
|---|---|---|---|---|
| 37 | 14 | x | y | not shown on the page |

## Letters cut out and judged blind, at places found by locators who see no letter (a date)

| page | row | transcription | what was found | status |
|---|---|---|---|---|
| 37 | 20 | `A(c)` | both judges read the last argument as **b** | on the list (line "37, 20") |
| 60 | 5 | `(x)(Ex)(x < y)` | both judges read **y** | on the list |

A paragraph, and a row of prose that is no table row.
"""


def test_a_page_shows_the_checked_places_and_the_blind_letter_findings_with_how_they_were_tested():
    root, ink = B.ROOT, B._INK
    try:
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(f"{tmp}/notes"); open(f"{tmp}/notes/transcription_doubts.md", "w", encoding="utf-8").write(DOUBTS)
            B.ROOT, B._INK = tmp, None
            got = B.ink_checks(37)
            assert [r[0] for r in got] == ["13", "20"]                                  # the other section's row is not shown
            assert got[0] == ["13", "Evidente Sätze", "abundante Sätze", "nine occurrences"]
            assert got[1][:3] == ["20", "`A(c)`", "both judges read the last argument as **b**"]
            assert got[1][3] == B.LETTER_TEST and "no formula" in B.LETTER_TEST           # how a single sign was tested, not where else it is listed
            assert B.ink_checks(60)[0][0] == "5" and B.ink_checks(61) == []
    finally:
        B.ROOT, B._INK = root, ink
