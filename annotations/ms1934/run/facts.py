"""Provenance facts of the 1934 run from the readers' transcripts: per stage the number of readers and their tokens.
usage: facts.py OUT.json"""
import json, sys, collections
sys.path.insert(0, "/tmp/claude-1001/s/330651796628/scratchpad/n79"); import usage
M = "/tmp/claude-1001/s/330651796628/scratchpad/m34"
stage = lambda k: "layout" if k.startswith("lay_") else "text" if k[0] == "t" else "image" if k.startswith("look_") else "editor" if k.startswith("ed_") else "collation" if k[0] == "c" else "formulas_second" if k[0] == "f" else "other"
T = collections.defaultdict(lambda: [0, 0])
for l in open(M + "/agents.tsv"):
    k, aid = l.split(); t, _ = usage.count(aid); T[stage(k)][0] += 1; T[stage(k)][1] += t or 0
facts = {
 "results": "machine reading of the 1934 manuscript (Logikkalkül): 63 page images, 61 carried through every stage; no transcription exists",
 "source": "photos/PB-Lect34LogKalk (metadata-free copies of the photographs)",
 "date": "25 December 2026 (every stage)",
 "token_counts": "sub-agent tokens as the completion notice counts them (context of the last request plus its output), summed over the readers of a stage",
 "evaluation": "none on this manuscript; the same chain on the 1927 notebook and on eight pages of 1929/30: reports/ms1927.md",
 "runs": {"R1": {"pages": 61, "page_images": 63, "stages": {"first_reading": {"hardware": "CPU", "started": "20:46"},
          **{s: {"readers": n, "tokens": t} for s, (n, t) in T.items()}}}},
 "last_stage": {"IMG_1244_L": {"stage": "layout", "why": "second photograph of the sheet at position 22 (its right edge cut off); position 24"},
                "IMG_1253_L": {"stage": "layout", "why": "blank back of a sheet (show-through only); position 42"}},
 "repeated_photographs": {"22": [24, 26], "23": [27], "46": [50], "47": [51]},
 "notes": ["Positions 26/27 show the sheets of 22/23 again with a loose slip over them; 50/51 show the opening of 46/47 again. Both were carried through every stage (H14 in notes/NOTEBOOK.md uses 46/50 and 47/51 as a repeat).",
           "Chain frozen before this manuscript was read: no setting changed, nothing of this manuscript used to change one.",
           "The readings stay out of the public repository until the comparison with the other worker's independent reading is frozen."]}
json.dump(facts, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print({s: tuple(v) for s, v in T.items()}, "total", sum(v[1] for v in T.values()))
