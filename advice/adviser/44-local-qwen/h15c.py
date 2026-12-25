"""H15c on target strips with no typed targets. Check each stratum's full prompt."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from h15 import ORDERS, PLANS, digest, execute, decode, encoded

BLIND = "29f4b6ffb6cdd7fef7af3ca1eeae404dd5216bbb53fdb335b6d696c3a7fc07ee"
ARMS = ("bare", "guide")


def stratum(number, row):
    return number, row["places"], len(row["images"])


def present(q, i, arm, order):
    if arm not in ARMS or order not in ORDERS:
        raise ValueError("Invalid arm or order")
    r = q["rows"][i]
    if set(r) != {"places", "images"} or len(r["images"]) not in (1, 2):
        raise ValueError("Unexpected target information")
    lines = ["Find the letter in the formulas of the target row. Look at the ink.",
             f"One of A or B occurs {r['places']} time(s). The other is absent.",
             r"Distinguish Latin letters, German \mathfrak, script \mathcal and Greek.",
             "Return only JSON. Choose A or B, other if neither is written, or ? if unsure."]
    seq = [0, 1] if order == "forward" else [1, 0]
    for label, pos in zip("AB", seq):
        lines.append(f"{label} = {q['candidates'][pos]}")
    shown = []
    if arm == "guide":
        lines.append("The first images show examples from other pages. The named sign is marked ⟦ ⟧.")
        for name, pos in zip("AB", seq):
            examples = q["examples"][pos]
            if not examples:
                lines.append(f"No example for {name}.")
            for ex in examples:
                shown.append(ex["image"])
                lines.append(f"Image {len(shown)} for {name}  {ex['text']}")
    lines.append("The last image is the target row." if len(r["images"]) == 1 else
                 "The last two images show overlapping left and right halves of the target row.")
    return "\n".join(lines), shown + r["images"]


def cases(packet):
    raw = (packet / "questions.json").read_bytes()
    if digest(raw) != BLIND:
        raise ValueError("Unexpected packet")
    plans = decode(raw)
    if set(plans) != set(PLANS):
        raise ValueError("Plans")
    jobs, images, contexts = [], {}, {}
    for plan, qs in plans.items():
        counts = Counter()
        for number, q in enumerate(qs, 1):
            for i, row in enumerate(q["rows"]):
                group = stratum(number, row)
                counts[group] += 1
                for arm in ARMS:
                    for order in ORDERS:
                        prompt, shown = present(q, i, arm, order)
                        if shown[-group[-1]:] != row["images"]:
                            raise ValueError("Misplaced target")
                        fixed = prompt, shown[:-group[-1]]
                        if contexts.setdefault((plan, arm, order, group), fixed) != fixed:
                            raise ValueError("Context differs within group")
                        for h in shown:
                            if h not in images:
                                path = packet / (h+".png")
                                if path.is_symlink() or digest(data := path.read_bytes()) != h:
                                    raise ValueError("Image binding")
                                images[h] = data
                        address = (plan, arm, order, number, i+1)
                        jobs.append((address, prompt, [images[k] for k in shown]))
        sizes = [v for v in counts.values() if v > 1]
        if (counts.total(), len(sizes), sum(sizes)) != {"original": (46, 11, 33), "single": (20, 8, 17)}[plan]:
            raise ValueError("Unexpected groups")
    return sorted(jobs, key=lambda x: digest(encoded(x[0])))


def study(packet, out, mode):
    return execute(cases(packet), BLIND, out, mode)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("prepare", "read", "replay"))
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    study(**vars(p.parse_args()))
