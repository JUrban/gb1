"""Counts only. Check planted H15 row decisions against the effect of pooling them."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path
import re


def require(test, why):
    if not test:
        raise ValueError(why)


def parse(text):
    for line in text.splitlines():
        if not line.strip():
            continue
        fields = line.split("\t")
        require(len(fields) == 5, "expected five fields")
        q, row, answer, certainty, note = map(str.strip, fields)
        require(re.fullmatch(r"q?[1-9][0-9]*", q) and re.fullmatch(r"x[0-9]{2}", row), "invalid address")
        require(answer.lower() in ("a", "b", "other", "?") and note, "invalid answer")
        require(re.fullmatch(r"[0-9]{1,3}", certainty) and int(certainty) <= 100, "invalid certainty")
        yield (int(q.lstrip("q")), row), (answer.upper(), int(certainty))


def judge(key, answers):
    refs, labels, groups = {}, {}, defaultdict(list)
    for k in key:
        q, row, truth = k["q"], k["row"], k["truth"]
        require(type(q) is int and q > 0 and re.fullmatch(r"x[0-9]{2}", row)
                and truth in ("A","B") and (q,row) not in labels, "invalid planted address")
        require(type(k["refs_both"]) is bool and refs.setdefault(q,k["refs_both"]) == k["refs_both"],
                "inconsistent reference flags")
        labels[q,row] = (k["judge"], truth)
    seen = set()
    for folder, text in answers:
        for address, item in parse(text):
            require(address in labels and address not in seen, "duplicate or unexpected address")
            seen.add(address)
            owner, truth = labels[address]
            require(folder == owner, "wrong judge")
            groups[address[0]].append((truth, *item))
    require(labels and seen == set(labels), "incomplete answers")
    rows = {}
    total = Counter()
    two_errors = 0
    for q, answers in sorted(groups.items()):
        n = len(answers)
        votes = Counter(v for k,v,c in answers if v in ("A","B") and c >= 60)
        winner = next((v for v in ("A","B") if 5*votes[v] >= 4*n), None)
        c = Counter(rows=n, questions=1, promoted=int(winner is not None))
        for truth, choice, certainty in answers:
            decided = choice in ("A","B")
            correct = choice == truth
            c.update(decided=int(decided), right=int(correct), other=int(choice == "OTHER"),
                     undecided=int(choice == "?"), high=int(decided and certainty >= 60),
                     high_right=int(correct and certainty >= 60))
            if winner:
                c.update(affected=1, pooled_wrong=int(winner != truth),
                         winner_votes=int(choice == winner and certainty >= 60),
                         correct_overruled=int(correct and winner != truth),
                         overruled_high=int(decided and certainty >= 60 and choice != winner),
                         undecided_covered=int(not decided))
        two_errors += int(refs[q] and c["decided"]-c["right"] > 1)
        total.update(c)
        rows[q] = dict(c, two_sided=refs[q])
    gate = total["decided"] > 0 and 100*total["right"] >= 85*total["decided"] and not two_errors
    with_other = total["decided"]+total["other"]
    return dict(by_question=rows, totals=total, gate=gate, two_sided_questions_over_one_wrong=two_errors,
                meets_coverage_prediction=5*total["decided"] >= 4*total["rows"],
                right_among_explicit_including_other=[total["right"], with_other])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("key", type=Path)
    p.add_argument("folders", type=Path, nargs="+")
    a = p.parse_args()
    pairs = [(folder.name,(folder/"answers.tsv").read_text(encoding="utf-8")) for folder in a.folders]
    print(json.dumps(judge(json.loads(a.key.read_bytes()), pairs), indent=2))
