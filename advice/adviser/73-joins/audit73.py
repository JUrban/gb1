"""Independent check of the preregistered H61 rule. Counts only, no export."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


def require(condition, why):
    if not condition:
        raise ValueError(why)


def distinct(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "duplicate entry")
        out[k] = v
    return out


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct)


def fields(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            yield [x.strip() for x in line.split("\t")]


def truth(path, places):
    rows = []
    for row in fields(path):
        require(len(row) >= 2 and row[0] in places, "unknown calibration place")
        rule = {} if row[1] == "list" else distinct(x.split("=") for x in row[1].split(";"))
        matches = [i for i, o in enumerate(places[row[0]]["orders"]) if o["rulings"] == rule]
        require(len(matches) == 1, "calibration order missing or duplicated")
        rows.append((row[0], matches[0]))
    return distinct(rows)


def answers(path, key):
    rows = []
    for row in fields(path):
        if row[0] == "place":
            continue
        require(len(row) >= 3 and row[0] in key, "unknown or malformed answer")
        pid, choice, confidence = row[:3]
        letters = key[pid]["letters"]
        choice = choice.upper()
        require(choice == "?" or choice in letters, "invalid answer letter")
        require(re.fullmatch(r"[0-9]{1,3}", confidence) and int(confidence) <= 100,
                "certainty must be an integer from 0 to 100")
        rows.append((pid, (letters.get(choice), int(confidence))))
    out = distinct(rows)
    require(out.keys() == key.keys(), "answer sheet incomplete")
    return out


def qualify(votes, known, need=8):
    wrong = [votes[p][1] for p, gold in known.items() if votes[p][0] not in (None, gold)]
    decided = sum(votes[p][0] is not None for p in known)
    high = sum(c >= 80 for c in wrong)
    return dict(decided=decided, wrong=len(wrong), wrong80=high,
                qualified=decided >= need and len(wrong) <= 1 and high == 0)


def classify(votes, known, need=8):
    require(len(votes) == 2 and set(votes[0]) == set(votes[1]) and known.keys() <= votes[0].keys(),
            "need two complete answer sheets")
    results = [qualify(v, known, need) for v in votes]
    qualified = all(r["qualified"] for r in results)
    counts, decisions = Counter(), {}
    for pid, (x, cx) in votes[0].items():
        y, cy = votes[1][pid]
        agreed = x is not None and x == y and min(cx, cy) >= 70
        if pid in known:
            counts["known"] += 1
            if agreed and x != known[pid] and qualified:
                counts["report_contradiction"] += 1
        elif not (qualified and agreed):
            counts["open"] += 1
        elif x == 0:
            counts["settled_list"] += 1
        else:
            counts["proposed"] += 1
            decisions[pid] = x
    return dict(readers=results, counts=dict(counts)), decisions


def audit(keyfile, placefiles, knownfile, answerfiles, *, ms1934=False):
    size, calibration, list_count, need = (9,5,4,4) if ms1934 else (19,10,7,8)
    key = load(keyfile)
    places = distinct((p["id"], p) for f in placefiles for p in load(f))
    require(len(key) == len(places) == size and {k["place"] for k in key.values()} == places.keys(),
            "expected one entry for each registered H61 place")
    for p in key.values():
        orders = places[p["place"]]["orders"]
        n = len(orders)
        require(n in (2, 3) and set(p["letters"]) == set("ABC"[:n]) and
                sorted(p["letters"].values()) == list(range(n)) and orders[0]["rulings"] == {},
                "bad permutation or list order")
    gold = truth(knownfile, places)
    require(len(gold) == calibration and list(gold.values()).count(0) == list_count,
            "unexpected calibration split")
    known = {pid: gold[k["place"]] for pid, k in key.items() if k["place"] in gold}
    result, proposals = classify([answers(f, key) for f in answerfiles], known, need)
    touched = set()
    for pid, i in proposals.items():
        p = places[key[pid]["place"]]
        for src in p["orders"][i]["rulings"]:
            require((p["run"], src) not in touched, "two proposals affect one edit, review together")
            touched.add((p["run"], src))
    result["proposed_lines"] = len(touched)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("key", type=Path)
    cli.add_argument("known", type=Path)
    cli.add_argument("answers", nargs=2, type=Path)
    cli.add_argument("--places", nargs="+", required=True, type=Path)
    cli.add_argument("--ms1934", action="store_true", help="use the 9-place private registration")
    args = cli.parse_args()
    print(json.dumps(audit(args.key, args.places, args.known, args.answers, ms1934=args.ms1934),
                     indent=2, sort_keys=True))
