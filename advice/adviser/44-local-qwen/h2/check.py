"""Cross-check concatenated symbol distance independently of the expression alignment."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import editdistance

from evaluate import ROOT, references, tokens, verify


def check(data, run):
    rows = verify(data, run)
    refs = references(ROOT / "annotations/formulas")
    result = Counter()
    for row in rows:
        key = row["page"], row["row"]
        if key not in refs:
            continue
        ref = refs[key][2]
        out = row["expressions"]
        a = [value for expr in ref for value in tokens(expr)]
        b = [value for expr in out for value in tokens(expr) or ("[invalid]",)]
        result.update(reference_rows=bool(ref), same_symbols=bool(ref) and a == b,
                      exact_lists=bool(ref) and list(map(tokens, ref)) == list(map(tokens, out)),
                      edits=editdistance.eval(a, b), rows_excess=len(out) > len(ref))
    return dict(result)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(check(args.data, args.out))
