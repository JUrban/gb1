"""Diagnostic with supplied candidate sets and reference neighbours. Never a WER estimate."""

import json
import math
from collections import Counter


from probe import aligned, tokenize
from lm.ngram import KN

# Pairs motivated by review.md and by the frequent-word sheets.
# Treat related inflections and visually confusable groups separately.
GROUPS = [
    "formel formeln",
    "identisch identische identischen",
    "variable variablen",
    "satz sätze",
    "das dass",
    "wir wird werden",
    "von vom",
    "in im",
    "dann denn",
    "des es",
    "würde würden",
    "für nicht",
    "ist in",
]


# in repeats. The last two pairs are seen on the first outline sheet, so
# report per group as a diagnostic only, never pool overlapping groups.
def run(lines, early):
    out = {}
    for s in GROUPS:
        out[s] = Counter()
    for pg in lines:
        training = [
            tokenize(t) for p in lines if p != pg for i, k, t in lines[p] if k != "F"
        ] + early
        freq = Counter(w for row in training for w in row)
        lm = KN(3).train(training)
        for lid, k, t in lines[pg]:
            if k != "clean":
                continue
            tok = tokenize(t)
            for i, target in enumerate(tok):
                for s in GROUPS:
                    c = s.split()
                    if target not in c:
                        continue
                    ctxt = (["<s>", "<s>"] + tok[:i])[-2:]
                    right = tok[i + 1 : i + 3]

                    def score(w, look, ctxt=ctxt, right=right, lm=lm):
                        local = ctxt + [w] + right[:look]
                        return sum(
                            math.log(lm.p(local[j], local[j - 2 : j])) for j in range(2, len(local))
                        )

                    out[s]["n"] += 1
                    out[s]["majority"] += target == max(c, key=lambda w: freq[w])
                    out[s]["left"] += target == max(c, key=lambda w: score(w, 0))
                    out[s]["both"] += target == max(c, key=lambda w: score(w, 2))
    return out


if __name__ == "__main__":
    print(json.dumps(run(*aligned()), indent=2, ensure_ascii=False))
