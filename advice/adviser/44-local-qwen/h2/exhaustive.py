"""Small independent check of in-order formula matches, conservation and symbol errors."""
from itertools import combinations, product
import editdistance

from symbols import compare


def subsequences(values):
    return {s for n in range(len(values) + 1) for s in combinations(values, n)}


def run():
    examples = [s for n in range(5) for s in product(("A", "B", "AB"), repeat=n)]
    subsets = {s: subsequences(s) for s in examples}
    for ref, hyp in product(examples, repeat=2):
        c = compare(ref, hyp)
        assert c["exact"] == max(map(len, subsets[ref] & subsets[hyp]))
        assert c["edits"] == editdistance.eval("".join(ref), "".join(hyp))
        assert c["exact"] + c["replaced"] + c["missing"] == len(ref)
        assert c["exact"] + c["replaced"] + c["extra"] == len(hyp)
    print(f"{len(examples)**2} synthetic pairs passed")


if __name__ == "__main__":
    run()
