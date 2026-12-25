"""Public proxy for the stock of labelled comparison outlines. No images or reader input."""

import csv
import json
import runpy
import sys
from pathlib import Path


def inventory(root):
    sys.path.insert(0, str(root / "scripts"))
    from look_again import gallery_choice

    proof = set(
        runpy.run_path(
            str(Path(__file__).resolve().parents[1] / "07-hertz/packets.py")
        )["PACKS"]["proof"]
    )
    test = set(
        json.loads((root / "config/folds.json").read_text())["test_pages_excluded"]
    )
    assert not proof & test and 108 not in test | proof
    with (root / "transcription/occurrences.tsv").open() as f:
        rows = [
            {
                "page": int(r["page"]),
                "tok": r["written"],
                "id": r["crop"],
                "logp_char": float(r["logp"]),
            }
            for r in csv.DictReader(f, delimiter="\t")
            if int(r["page"]) not in test and r["alignment"] == "hand"
        ]
    for name, pages in [
        ("development pages", test),
        ("minus proof packet", test | proof),
        ("also remove p108", test | proof | {108}),
    ]:
        selected = gallery_choice(rows, pages)
        print(name)
        for word in ("ding", "menge", "dinge", "mengen"):
            print(
                f"  {word}", " ".join(r["id"].split("_", 1)[1] for r in selected[word])
            )
        if proof <= pages:
            assert {r["page"] for r in selected["ding"]} == {68}
            assert {r["page"] for r in selected["menge"]} == {92, 112}
    controls = [
        (r["id"], r["tok"])
        for r in rows
        if r["id"].startswith("Hs973-212_p108_l12_")
        and r["tok"] in ("dinge.", "mengen,")
    ]
    assert [r[0][-3:] for r in controls] == ["w04", "w06", "w09"]
    print("Within-row plural controls", controls)


if __name__ == "__main__":
    inventory(Path(sys.argv[1]).resolve())
