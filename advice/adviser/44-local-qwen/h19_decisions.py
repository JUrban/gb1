"""Aggregate shuffled H19 labels. Supply only after the decision seals have been exchanged."""
from collections import Counter
from itertools import product

LABELS = ("A", "B")
OTHER = ("other", "?")
FAILURES = ("missing", "invalid", "length")
ARMS = ("gallery", "target")
ORDERS = ("forward", "reverse")
CELLS = ("primary", "secondary", "other", "unresolved")


def orient(value, reverse=False):
    if value not in LABELS+OTHER+FAILURES:
        raise ValueError("Invalid response category")
    if value in LABELS:
        return LABELS[LABELS.index(value) ^ int(reverse)]
    return "other" if value == "other" else "unresolved"


def agree(forward, reverse):
    a, b = orient(forward), orient(reverse, True)
    return a if a == b else "unresolved"


def cell(decision, primary):
    if primary not in LABELS:
        raise ValueError("Invalid key")
    if decision in LABELS:
        return "primary" if decision == primary else "secondary"
    if decision not in CELLS[2:]:
        raise ValueError("Invalid decision")
    return decision


def changes(pairs, controls):
    """Row = no target, column = with target. Neither/unsure stay in total yield."""
    counts = Counter(pairs)
    if not counts or not counts.keys() <= set(product(CELLS, repeat=2)):
        raise ValueError("Empty group or unknown category")
    matrix = [[counts[a, b] for b in CELLS] for a in CELLS]
    common = sum(sum(row[:2]) for row in matrix[:2])
    net = matrix[1][0]-matrix[0][1]
    overall = sum(row[0] for row in matrix)-sum(matrix[0])
    result = dict(n=counts.total(), matrix=matrix, common=common, common_net=net, overall_net=overall)
    if controls:
        result["advance"] = overall >= 3 and net >= 2 and 4*sum(row[0] for row in matrix) >= 3*counts.total()
    return result


def group(labels, decisions, *, controls):
    """Call separately per subset. Primary is correct on controls and chain on disputes."""
    if set(labels) != set(decisions) or type(controls) is not bool:
        raise ValueError("Missing or unexpected item or group")
    pairs, forward, failures, flips = [], [], Counter(), Counter()
    for key, primary in labels.items():
        answers = decisions[key]
        if set(answers) != set(ARMS):
            raise ValueError("Incomplete conditions")
        merged, raw = [], []
        for arm in ARMS:
            unit = answers[arm]
            if set(unit) != set(ORDERS):
                raise ValueError("Incomplete orders")
            for v in unit.values():
                if v in FAILURES:
                    failures[arm+"/"+v] += 1
            left, right = unit["forward"], unit["reverse"]
            merged.append(cell(agree(left, right), primary))
            raw.append(cell(orient(left), primary))
            flips[arm] += int(left in LABELS and right == left)
        pairs.append(tuple(merged))
        forward.append(tuple(raw))
    return dict(order=CELLS, both=changes(pairs, controls), forward=changes(forward, False),
                failures=dict(failures), opposite_word=dict(flips))
