"""Upper bounds from one recurring letter pair at already supplied H6 formula addresses."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unicodedata

from marked import ARMS, study, decode
from marked_packet import projection
from formulas import fnorm

GREEK = set("""alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa varkappa lambda
mu nu xi omicron pi varpi rho varrho sigma varsigma tau upsilon phi varphi chi psi omega
Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega""".split())


def letter(s):
    return (re.fullmatch(r"(?:FR|SC)?[A-Za-z]", s) is not None
            or s.startswith(chr(92)) and s[1:] in GREEK
            or len(s) == 1 and s.isalpha() and unicodedata.name(s, "").startswith("GREEK "))


def proposals(a, b):
    if not a or len(a) != len(b) or "?" in a or "?" in b:
        return None
    diff = {tuple(sorted((x, y))) for x, y in zip(a, b) if x != y}
    if len(diff) != 1:
        return None
    pair, = diff
    if not all(map(letter, pair)):
        return None
    variants = [tuple(x if x == y else symbol for x, y in zip(a, b)) for symbol in pair]
    return pair, variants


def group(rows):
    by_row = {(r["page"], r["row"], r["arm"]): r for r in rows}
    keys = sorted({(p,i) for p,i,_ in by_row})
    if len(rows) != len(by_row) or set(by_row) != {(*k, arm) for k in keys for arm in ARMS}:
        raise ValueError("unpaired predictions")
    questions = defaultdict(list)
    positions = {}
    for p,i in keys:
        left, right = (by_row[p,i,arm] for arm in ARMS)
        if left["digest"] != right["digest"]:
            raise ValueError("image mismatch")
        for j, (a, b) in enumerate(zip(left["expressions"], right["expressions"], strict=True)):
            k = p,i,j
            u, v = tuple(fnorm(a)), tuple(fnorm(b))
            positions[k] = (u, v)
            choices = proposals(u, v)
            if choices:
                pair, variants = choices
                questions[p,pair].append((k, variants))
    return positions, questions


def ceiling(positions, questions, refs, minimum):
    if set(refs) != set(positions) or not all(refs.values()):
        raise ValueError("different formula addresses")
    result = Counter(questions=0, question_rows=0, formulas=0, sheet=0, brief=0, neither=0,
                     either_reading=0, by_formula=0, by_row=0, by_question=0, min_losses=0, max_losses=0)
    pages, rows = set(), set()
    for (p, _), group in questions.items():
        support = {k[1] for k, _ in group}
        if len(support) < minimum:
            continue
        pages.add(p)
        result.update(questions=1, question_rows=len(support), formulas=len(group))
        score = Counter({0: 0, 1: 0})
        losses = Counter()
        by_row = defaultdict(Counter)
        for k, options in group:
            rows.add(k[:2])
            a, b = positions[k]
            ref = refs[k]
            result.update(brief=int(a == ref), sheet=int(b == ref), either_reading=int(ref in (a, b)),
                          neither=int(ref not in options), by_formula=int(ref in options))
            for j,opt in enumerate(options):
                score[j] += opt == ref
                by_row[k[1]][j] += opt == ref
                losses[j] += b == ref and opt != ref
        wins = max(score.values())
        lost = [losses[i] for i,v in score.items() if v == wins]
        result.update(by_row=sum(max(c.values()) for c in by_row.values()), by_question=wins,
                      min_losses=min(lost), max_losses=max(lost))
    gain = result["by_question"]-result["sheet"]
    return dict(result, pages=len(pages), distinct_rows=len(rows), net=gain,
                min_new=gain+result["min_losses"], max_new=gain+result["max_losses"])


def evaluate(packet, out, data):
    raw = (out/"frozen.json").read_bytes()
    if sha256(raw).hexdigest() != (out/"answers.sha256").read_text().split()[0]:
        raise ValueError("changed H6 seal")
    with redirect_stdout(sys.stderr):
        rows = study(packet, out, "replay")
    positions, questions = group(rows)
    inputs, answers = projection(data)
    saved = decode((packet/"packet.json").read_bytes())
    if [{k:v for k,v in q.items() if k != "sha256"} for q in saved] != inputs:
        raise ValueError("changed marked input")
    refs = {(p,i,j):tuple(fnorm(s)) for (p,i),values in answers.items() for j,s in enumerate(values)}
    exact = [sum(refs[k] == options[n] for k,options in positions.items()) for n in (0,1)]
    if (len(rows), len(answers), len(refs), exact) != (92,46,76,[4,18]):
        raise ValueError("changed H6 keys or scoring")
    main = ceiling(positions, questions, refs, 3)
    return dict(main=main, all_supports=ceiling(positions, questions, refs, 1),
                full_exact=18+main["net"], qualified=main["pages"] >= 2 and main["net"] >= 5)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2))
