#!/usr/bin/env python3
"""Centres placed by hand, as a truth file for `letter_locate.py score --truth`.

    python scripts/letter_locate_truth.py OUT.json

Source: the other worker's `advice/adviser/81-cuts/positions81.py` (page 122: 25 centres; page 123: 14), read as data
(the literals are parsed, the file is not run).  MAP says which blank of my skeleton each of their names is.
"""
import ast, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = {
    ("p122", 11): {"Y1a": 1, "Y1b": 2, "Y2a": 3, "Y2b": 4},
    ("p122", 13): {"E1": 1, "U1": 2, "E2": 3, "V1": 4, "V2": 7},
    ("p122", 14): {"Ex": 1, "Ey": 2, "Ya": 3, "Yb": 4, "a": 5, "b": 6, "c": 7, "d": 8},
    ("p122", 15): {"Ex": 1, "Ey": 2, "Ya": 3, "Yb": 4, "a": 5, "b": 6, "c": 7, "d": 8},
    ("p123", 9): {"binder": 1, "A": 2, "B": 3},
    ("p123", 10): {"binder1": 1, "binder2": 2, "Aa": 3, "Ab": 4, "Ba": 5, "Bb": 6},
    ("p123", 11): {"binder1": 1, "binder2": 2, "Ba": 3, "Bb": 4, "A": 5},
}
ORIGIN123 = (124, 980)      # their comment at TRANSFER


def main():
    tree = ast.parse(open(os.path.join(HERE, "advice/adviser/81-cuts/positions81.py"), encoding="utf-8").read()); val = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            val[node.targets[0].id] = ast.literal_eval(node.value)
    out = []
    for page, cen, org in (("p122", val["CENTERS"], val["ORIGIN"]), ("p123", val["TRANSFER"], ORIGIN123)):
        for (row, role), (u, v, _) in cen.items():
            out.append(dict(page=page, row=row, blank=MAP[(page, row)][role], x=org[0] + u, y=org[1] + v, role=role))
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(f"centres: {len(out)}; by page: " + ", ".join(f"{p} {sum(t['page'] == p for t in out)}" for p in ("p122", "p123")))


if __name__ == "__main__":
    main()
