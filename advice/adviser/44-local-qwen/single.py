"""Private same-word diagnostic, one exemplar per decision."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageOps

from abstain import GROUPS, groups, match
from qwen_local import encoded

PROMPT = """Compare the two handwritten signs. Are they occurrences of the same word?
Consider stroke shapes, direction, turns, relative lengths, and the placement of small marks.
Allow natural variations in the same writer's hand. Answer same or different."""
SCHEMA = deepcopy(match.SCHEMA)
SCHEMA["properties"]["match"]["enum"] = ["same", "different"]


def design(triples):
    trials = []
    for group, items in enumerate(triples):
        for i, (_, query) in enumerate(items):
            for j in range(3):
                example = items[(i + j) % 3][0]
                for swap in (False, True):
                    trials.append(dict(group=group, query=query, example=example, offset=j, swap=swap))
    return sorted(trials, key=lambda x: sha256(encoded(x)).digest())


def render(gallery, trial):
    images = [match.crop(gallery, trial[k]) for k in ("query", "example")]
    if trial["swap"]:
        images.reverse()
    scale = min(3., 440 / max(im.width for im in images))
    h = round(96 * scale)
    canvas = Image.new("L", (480, 2 * h + 96), 255)
    for im, y in zip(images, (24, h + 72)):
        shown = ImageOps.invert(im).resize((round(im.width * scale), h), Image.Resampling.BICUBIC)
        canvas.paste(shown, (240 - shown.width // 2, y))
    out = BytesIO()
    canvas.save(out, format="PNG")
    return out.getvalue()


def prepare(gallery, dest):
    cases = design(groups(gallery))
    folder = dest / "sheets"
    folder.mkdir(parents=True)
    for i, case in enumerate(cases):
        data = render(gallery, case)
        (folder / f"{i:04d}.png").write_bytes(data)
        case["digest"] = sha256(data).hexdigest()
    if len({c["digest"] for c in cases}) != len(cases):
        raise ValueError("Identical rendered comparisons")
    match.save_new(dest / "private-key.json", cases)
    print(f"Prepared {len(cases)} distinct comparisons")


def classify(cases, decisions):
    positions, probes = defaultdict(Counter), defaultdict(dict)
    for case, decision in zip(cases, decisions, strict=True):
        if decision not in ("same", "different"):
            raise ValueError("Unexpected decision")
        condition = "query_bottom" if case["swap"] else "query_top"
        truth = "same" if case["offset"] == 0 else "different"
        positions[condition][truth + "_called_" + decision] += 1
        key = case["offset"], case["swap"]
        record = probes[case["query"]]
        if key in record:
            raise ValueError("Repeated choice")
        record[key] = decision == "same"
    totals = {}
    for mode, options in (("present", (0, 1)), ("absent", (2, 1))):
        counts = Counter(correct=0, wrong=0, neither=0, competing=0)
        for record in probes.values():
            if len(record) != 6:
                raise ValueError("Incomplete probe")
            selected = [k for k in options if record[k, False] and record[k, True]]
            if len(selected) != 1:
                counts["competing" if selected else "neither"] += 1
            else:
                counts["correct" if selected == [0] else "wrong"] += 1
        totals[mode] = counts
    return dict(totals, positions=positions)


def score(gallery, dest):
    answers = match.decode((dest / "frozen.json").read_bytes())
    cases = match.decode((dest / "private-key.json").read_bytes())
    if len(answers) != GROUPS * 18 or len({a["call"]["sha256"] for a in answers}) != len(answers):
        raise ValueError("Incomplete or repeated decisions")
    for case, answer, expected in zip(cases, answers, design(groups(gallery)), strict=True):
        if case != dict(expected, digest=answer["digest"]):
            raise ValueError("Key mismatch")
        if case["digest"] != sha256(render(gallery, case)).hexdigest():
            raise ValueError("Image mismatch")
    result = classify(cases, [a["choice"] for a in answers])
    result["qualified"] = (result["present"]["correct"] >= 100 and result["present"]["wrong"] <= 7
                           and result["absent"]["wrong"] <= 7)
    result["tokens"] = sum(a["call"]["usage"]["completion_tokens"] for a in answers)
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "read", "score"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    folder = args.out / "single"
    if args.step == "prepare":
        prepare(args.out / "gallery", folder)
    elif args.step == "read":
        match.read_sheets(folder, match.Server(match.PORT, match.ALIAS), GROUPS * 18, PROMPT, SCHEMA)
    else:
        print(json.dumps(score(args.out / "gallery", folder), indent=2))
