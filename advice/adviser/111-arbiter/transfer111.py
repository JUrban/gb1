"""Transfer the frozen H92 copy and nearest rules to the published H93 display."""

import csv
import json
import re
from hashlib import sha256

import predict111 as p
import score111 as s

H93 = p.ROOT / "annotations/gaps2930/arbiter_h93"
PAGE_HASH = "dd418f13bce95289447f97e551a6beabc2c85b9f57ba328bc4a66e429cfd6f26"
TEST = {25, 45, 64, 85, 91, 113}


def adapt(text):
    """Keep gaps of adjacent pages hidden. Score a number only on its own page."""
    fields = re.split(r"^## Page (\d+)$", text, flags=re.M)[1:]
    pages = []
    for page, body in zip(fields[::2], fields[1::2], strict=True):
        if int(page) in TEST or any(
            int(x) in TEST
            for x in re.findall(r"rows of page (\d+), for the context", body)
        ):
            raise ValueError("reserved page")
        rows, options = body.split("Candidates:")
        ids = set(re.findall(r"^\* ⟦(\d+)⟧", options, re.M))
        rows = re.sub(r"⟦(\d+)⟧", lambda m, ids=ids: m[0] if m[1] in ids else "◌", rows)
        rows = re.sub(r"^    [mr](\d+):", r"    l\1:", rows, flags=re.M)
        options = options.replace("* ⟦", "    ⟦").replace(chr(96), "")
        pages.append(
            p.section(
                int(page), (rows + f"Candidates on page {page}:" + options).splitlines()
            )
        )
    return pages


def predictions():
    source = (H93 / "pages.md").read_bytes()
    if sha256(source).hexdigest() != PAGE_HASH:
        raise ValueError("different H93 packet")
    pages = adapt(source.decode())
    votes = list(p.predict(1, pages))
    if len(pages) != 29 or sorted(v["number"] for v in votes) != list(range(1, 61)):
        raise ValueError("incomplete H93 packet")
    return {v["number"]: v for v in votes}


def audit():
    votes = predictions()
    hashes = json.loads((H93 / "PROVENANCE.json").read_text())["files"]
    data = (H93 / "places.tsv").read_bytes()
    if sha256(data).hexdigest() != hashes["places.tsv"]:
        raise ValueError("changed scoring table")
    rows = []
    for row in csv.DictReader(data.decode().splitlines(), delimiter="\t"):
        group = row["group"]
        if group not in ("made", "readers"):
            continue
        pred = votes.pop(int(row["place"]))
        if int(row["page"]) != pred["page"]:
            raise ValueError("page mismatch")
        tr = row["the transcription's is"]
        other = {"A": "B", "B": "A"}[tr]
        key = tr if group == "made" else other
        took = row["the reader took"]
        ans = {
            "transcription": tr,
            "reader": other,
            "either": "either",
        }[took]
        check = "no choice" if ans == "either" else "right" if ans == key else "wrong"
        if check != row["result"]:
            raise ValueError("archived judgement mismatch")
        rows.append(dict(pred, group=group, key=key, reader=ans))
    result = {
        g: s.panel(
            [row for row in rows if g == "all" or row["group"] == g], "key", True
        )
        for g in ("all", "made", "readers")
    }
    for group, panel in result.items():
        matrix = [[0] * 3 for _ in range(3)]
        for t in rows:
            if group not in ("all", t["group"]):
                continue
            i = s.outcome(t["both"][1], t["key"])
            j = s.outcome("-" if t["reader"] == "either" else t["reader"], t["key"])
            matrix[i][j] += 1
        panel["nearest_by_opus"] = matrix
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
