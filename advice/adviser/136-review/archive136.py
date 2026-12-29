"""Extract only unambiguous two-letter responses in the original gap-row edits."""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

GAPS = Path(__file__).resolve().parents[3] / "annotations/gaps2930"


def parse(tex):
    """Remove one outer inference line, keeping individual term overlines."""
    s = "".join(tex.split())
    s = re.sub(r"\\overline\{([ABMPS])\}", lambda m: m[1].lower(), s)
    frame = re.fullmatch(r"\\overline\{([^{}]+)\}", s)
    if frame:
        s = frame[1]
    if m := re.fullmatch(r"([ABMPSabmps])\\to([ABMPSabmps])", s):
        op, a, b = ">", m[1], m[2]
    elif m := re.fullmatch(r"([+-])\(([ABMPSabmps])\\&([ABMPSabmps])\)", s):
        op, a, b = m.groups()
    else:
        return None
    key = a + op + b if op == ">" else op + a + b
    return key.upper(), (int(a.islower()), int(b.islower()))


def sites_by_row(keys, skeleton):
    sites = [(int(k[:2]), int(k[3:5]), skeleton[k]) for k in keys]
    if {p for p, _, _ in sites} != {49, 50, 51}:
        raise ValueError("expected the three development pages")
    return sites


def gap_numbers(p):
    return {int(k) for k in json.loads((GAPS / f"p{p:03}.json").read_text())["rows"]}


def eligible(keys, skeleton):
    sites = sites_by_row(keys, skeleton)
    counts = Counter(sites)
    pages = {p: gap_numbers(p) for p in (49, 50, 51)}
    return {
        i
        for i, site in enumerate(sites)
        if counts[site] == 1 and site[1] in pages[site[0]]
    }


def responses(keys, skeleton, reader):
    if reader not in ("c", "f"):
        raise ValueError(reader)
    sites = sites_by_row(keys, skeleton)
    answers = defaultdict(list)
    for p in (49, 50, 51):
        gap_rows = gap_numbers(p)
        want = {r for page, r, _ in sites if page == p} & gap_rows
        src = GAPS / f"answers/wave1/{reader}05/page{p:03}.edits.tsv"
        for line in src.read_text().splitlines():
            cols = line.split("\t")
            m = re.fullmatch(r"r(\d+)", cols[0])
            if not m or int(m[1]) not in want:
                continue
            if cols[1].lower() not in ("formula", "insert", "replace"):
                continue
            for tex in re.findall(r"\$([^$]+)\$", cols[3]):
                if item := parse(tex):
                    form, bits = item
                    answers[p, int(m[1]), form].append(bits)
    counts = Counter(sites)
    return {
        i: answers[site][0]
        for i, site in enumerate(sites)
        if counts[site] == 1 and len(answers[site]) == 1
    }
