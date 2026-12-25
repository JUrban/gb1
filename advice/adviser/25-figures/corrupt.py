"""One hidden slot and exactly one wrong visible letter. Count unflagged mistakes."""

import json

from moods import FIGURES, TABLES, candidates


def experiment(mode):
    count = {"contradiction": 0, "silent_error": 0, "ambiguous": 0}
    for fig, rows in TABLES.items():
        for i, answer in enumerate(rows):
            for hidden in range(3):
                for damaged in range(3):
                    if hidden == damaged:
                        continue
                    for letter in set("AEIO") - {answer[damaged]}:
                        q = list(answer)
                        q[hidden] = "?"
                        q[damaged] = letter
                        others = rows[:i] + rows[i + 1 :] if mode == "table" else []
                        poss = candidates(
                            FIGURES if mode == "isolated" else [fig],
                            q,
                            others,
                            distinct=bool(others),
                        )
                        if not poss:
                            count["contradiction"] += 1
                        elif len(poss) == 1:
                            if next(iter(poss))[hidden] == answer[hidden]:
                                raise AssertionError("unexpected correct completion")
                            count["silent_error"] += 1
                        else:
                            count["ambiguous"] += 1
    return count


if __name__ == "__main__":
    print(
        json.dumps({k: experiment(k) for k in ("isolated", "given", "table")}, indent=2)
    )
