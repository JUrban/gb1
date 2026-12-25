"""Small H15 counterexamples. A and B label the two offered readings. ? is unresolved."""
from collections import Counter
import json


def audit(rows):
    counts = Counter()
    for truth, answers, two_sided in rows:
        n = len(truth)
        if not n or n != len(answers) or set(truth)-set("AB") or set(answers)-set("AB?"):
            raise ValueError("unmatched test rows")
        decided = sum(x != "?" for x in answers)
        right = sum(a == t for t, a in zip(truth, answers))
        fav = next((v for v in "AB" if 5*answers.count(v) >= 4*n), None)
        counts.update(rows=n, decided=decided, right=right,
                      two_sided_over_one=int(two_sided and decided-right > 1),
                      promoted=int(bool(fav)), covered=n if fav else 0,
                      wrong_if_pooled=n-truth.count(fav) if fav else 0,
                      conflicts=sum(a not in (fav, "?") for a in answers) if fav else 0)
    return dict(counts, passes=bool(counts["decided"] and 100*counts["right"] >= 85*counts["decided"]
                                    and not counts["two_sided_over_one"]))


if __name__ == "__main__":
    sparse = audit([("AABBBA", "A?????", True)]*8)
    mixed = audit([("AAAAAB", "AAAAAB", True)])
    minority = audit([("AAAAAA", "BBBBBB", False)]+[("BBBBBB", "BBBBBB", True)]*7)
    assert sparse["passes"] and not sparse["promoted"]
    assert mixed["passes"] and mixed["conflicts"] == mixed["wrong_if_pooled"] == 1
    assert minority["passes"] and minority["wrong_if_pooled"] == 6
    print(json.dumps(dict(sparse=sparse, mixed=mixed, one_sided=minority), indent=2))
