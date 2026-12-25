"""Paired scoring on the frozen 1929/30 development rows."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile


ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from htr.charset import FORMULA, normalize
from correct import pairs


PAGES = {30: 14, 53: 19, 89: 14, 118: 14}
TOKENS = 420
ARCHIVE = ROOT / "reports/correct_a1_blind_v1.tar.gz"
VIEWS = {"text": "score_text_dev.json", "image": "score_look_dev.json"}
ANSWER_DIRS = {"text": "text_v1_opus", "image": "look_v1_opus"}
FIELDS = {"text": ("strict", "best"), "image": ("final",)}
EDITS = ("substitutions", "deletions", "insertions")
FORMULA_CHANGES = ("added", "removed", "moved")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(items):
    obj = {}
    for key, value in items:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def load_json(data, name):
    try:
        obj = json.loads(data, object_pairs_hook=unique_object)
        require(isinstance(obj, dict), "expected a JSON object")
    except ValueError as exc:
        raise ValueError(f"{name}: {exc}") from exc
    return obj, hashlib.sha256(data).hexdigest()


def address(value):
    require(type(value) is int or (isinstance(value, str) and re.fullmatch(r"[0-9]+", value)),
            "expected a numeric address")
    number = int(value)
    require(number >= 0, "expected a nonnegative address")
    return number


def load_page(obj, page, label):
    name = f"p{page:03d}"
    header = obj.get("page")
    require((type(header) is int and header == page)
            or header in (str(page), f"{page:03d}", name),
            f"{label} {name}: mismatched page header")
    return obj


def archive_json(archive, member):
    record = archive.getmember(f"a1_blind/{member}")
    require(record.isfile(), f"{member}: expected a regular archived file")
    with archive.extractfile(record) as source:
        return load_json(source.read(), member)


def snapshot(archive, stage):
    member = VIEWS[stage]
    obj, digest = archive_json(archive, member)
    require(obj.get("tokens") == TOKENS and isinstance(obj.get("rows"), list),
            f"{member}: unexpected development score shape")
    rows = {}
    for row in obj["rows"]:
        page, line = row["key"]
        key = (address(page), address(line))
        require(page in PAGES and key not in rows, f"{member}: invalid row {key}")
        for field in ("ref", "first", "strict", "best"):
            require(isinstance(row.get(field), str) and bool(row[field].strip()),
                    f"{member}: blank or invalid {field} at {key}")
        rows[key] = row
    require(Counter(page for page, _ in rows) == PAGES, f"{member}: wrong row coverage")
    require(sum(len(row["ref"].split()) for row in rows.values()) == TOKENS,
            f"{member}: wrong reference token count")
    return rows, obj["errors"], digest


def archived_scores(archive):
    text, text_errors, text_sha = snapshot(archive, "text")
    image, image_errors, image_sha = snapshot(archive, "image")
    require(text.keys() == image.keys(), "archive: text and image addresses differ")
    for key, row in text.items():
        require(all(row[k] == image[key][k] for k in ("ref", "first")),
                f"archive: image and text evidence differ at {key}")
    return text, image, (text_errors, image_errors), {
        member: digest for member, digest in zip(VIEWS.values(), (text_sha, image_sha), strict=True)
    }


def read_pages(directory, label):
    pages = {}
    for page in PAGES:
        path = directory / f"p{page:03d}.json"
        require(not path.is_symlink(), f"{path}: expected a regular page file")
        obj, digest = load_json(path.read_bytes(), path)
        pages[page] = (load_page(obj, page, label), digest)
    return pages


def read_initial(directory, historical):
    pages = read_pages(directory, "readings")
    lines = {}
    for page, (obj, _) in pages.items():
        require(obj.get("blind") is True and isinstance(obj.get("lines"), list),
                f"p{page:03d}: expected blind readings with a lines list")
        if obj.get("heldout") is not None:
            require(isinstance(obj["heldout"], list) and page in obj["heldout"],
                    f"p{page:03d}: page missing from the reading model's heldout list")
        for row in obj["lines"]:
            key = page, address(row["line"])
            require(key not in lines, f"readings: duplicate row {key}")
            lines[key] = row
    for key, old in historical.items():
        require(key in lines, f"readings: missing reference row {key}")
        require(lines[key].get("lm_text") == old["first"],
                f"readings: first reading differs from the archived A1 input at {key}")
    return lines, {f"p{p:03d}.json": sha for p, (_, sha) in pages.items()}


def parse_answers(pages, stage, lines=None, replay_keys=None):
    answers = {}
    for page, (obj, _) in pages.items():
        rows = obj.get("rows")
        require(isinstance(rows, dict), f"{stage} p{page:03d}: expected a rows object")
        for line, row in rows.items():
            key = page, address(line)
            if replay_keys is not None and key not in replay_keys:
                continue
            require(key not in answers, f"{stage}: duplicate row {key}")
            require(lines is None or key in lines, f"{stage}: row {key} has no initial reading")
            require(isinstance(row, dict), f"{stage}: invalid answer at {key}")
            values = {}
            for field in FIELDS[stage]:
                value = row.get(field)
                require(isinstance(value, str) and bool(normalize(value)),
                        f"{stage}: missing or blank {field} at {key}")
                values[field] = normalize(value)
            metadata = "changes" if stage == "text" else "checks"
            require(isinstance(row.get(metadata), list), f"{stage}: missing {metadata} list at {key}")
            answers[key] = values
    return answers, {f"p{p:03d}.json": sha for p, (_, sha) in pages.items()}


def archive_answers(archive, stage, keys):
    directory = ANSWER_DIRS[stage]
    pages = {}
    for page in PAGES:
        obj, digest = archive_json(archive, f"{directory}/p{page:03d}.json")
        pages[page] = (load_page(obj, page, f"archive {stage}"), digest)
    return parse_answers(pages, stage, replay_keys=keys)[0]


def word_edits(source, target):
    old, new = source.split(), target.split()
    counts = dict.fromkeys(EDITS, 0)
    for i, j in pairs(old, new):
        if i is None:
            counts["insertions"] += 1
        elif j is None:
            counts["deletions"] += 1
        elif old[i] != new[j]:
            counts["substitutions"] += 1
    return {"total": sum(counts.values()), **counts}


def formula_layout(text):
    """Count placeholders in the gaps around non-formula tokens."""
    words, gaps = [], [0]
    for token in text.split():
        for piece in re.findall(rf"{FORMULA}|[^{FORMULA}]+", token):
            if piece == FORMULA:
                gaps[-1] += 1
            else:
                words.append(piece)
                gaps.append(0)
    return words, gaps


def formula_edits(source, target):
    old, old_gaps = formula_layout(source)
    new, new_gaps = formula_layout(target)
    anchors = [(i, j) for i, j in pairs(old, new)
               if i is not None and j is not None and old[i] == new[j]]
    added = removed = old_start = new_start = 0
    for i, j in [*anchors, (len(old), len(new))]:
        diff = sum(new_gaps[new_start:j + 1]) - sum(old_gaps[old_start:i + 1])
        added += max(diff, 0)
        removed += max(-diff, 0)
        old_start, new_start = i + 1, j + 1
    moved = min(added, removed)
    return {"added": added - moved, "removed": removed - moved, "moved": moved}


def reading_view(key, first, text, image):
    strict = text.get(key, {}).get("strict", first)
    best = text.get(key, {}).get("best", first)
    view = {"strict": strict, "best": best}
    if image is not None:
        final = image.get(key, {}).get("final")
        view.update(image_strict=final if final is not None else strict,
                    image_best=final if final is not None else best)
    return view


def check_archive(archive, text, image, expected):
    stage1 = archive_answers(archive, "text", text)
    stage2 = archive_answers(archive, "image", text)
    observed = (Counter(), Counter())
    for key, row in text.items():
        options = reading_view(key, row["first"], stage1, stage2)
        for prefix, historical, counts in (("", row, observed[0]), ("image_", image[key], observed[1])):
            before = row["first"]
            counts["first"] += word_edits(row["ref"], before)["total"]
            for field in FIELDS["text"]:
                hypothesis = options[f"{prefix}{field}"]
                require(hypothesis == historical[field],
                        f"archive: {prefix}{field} answer does not reproduce row {key}")
                counts[field] += word_edits(row["ref"], hypothesis)["total"]
    require(observed == expected, "archive: computed distances differ from saved scores")
    return dict(pages=list(PAGES), rows=len(text), reference_tokens=TOKENS,
                first=observed[0]["first"], prior_strict=observed[0]["strict"],
                prior_best=observed[0]["best"], prior_image_strict=observed[1]["strict"],
                prior_image_best=observed[1]["best"])


def row_report(key, historical, historical_image, text, image):
    page, row = key
    ref, first = historical["ref"], historical["first"]
    new_readings = reading_view(key, first, text, image)
    readings = {
        "first": first,
        "prior_strict": historical["strict"],
        "prior_best": historical["best"],
        "prior_image_strict": historical_image["strict"],
        "prior_image_best": historical_image["best"],
        **new_readings,
    }
    stages = {
        name: {"word_errors": word_edits(ref, value), "formula_errors": formula_edits(ref, value)}
        for name, value in readings.items()
    }
    comparisons = {}
    for name in new_readings:
        baselines = ["first", f"prior_{name}"]
        if name.startswith("image_"):
            baselines.append(name.removeprefix("image_"))
        for baseline in baselines:
            delta = stages[name]["word_errors"]["total"] - stages[baseline]["word_errors"]["total"]
            comparisons[f"{name}_vs_{baseline}"] = {
                "delta_word_errors": delta,
                "result": "win" if delta < 0 else "loss" if delta > 0 else "tie",
                "word_edits": word_edits(readings[baseline], readings[name]),
                "formula_changes": formula_edits(readings[baseline], readings[name]),
            }
    return {
        "page": page, "row": row, "reference_tokens": len(ref.split()),
        "text_answered": key in text, "image_answered": None if image is None else key in image,
        "stages": stages, "comparisons": comparisons,
    }


def totals(records, fields):
    return {field: sum(record[field] for record in records) for field in fields}


def summarize(rows):
    coverage = dict(rows=len(rows), reference_tokens=sum(row["reference_tokens"] for row in rows),
                    text_answered=sum(row["text_answered"] for row in rows),
                    image_answered=None if rows[0]["image_answered"] is None
                    else sum(row["image_answered"] for row in rows))
    stages = {}
    for name in rows[0]["stages"]:
        records = [row["stages"][name] for row in rows]
        errors = totals([r["word_errors"] for r in records], ("total", *EDITS))
        formula = [r["formula_errors"] for r in records]
        stages[name] = dict(word_errors=errors, wer=errors["total"] / coverage["reference_tokens"],
                            formula_errors=totals(formula, FORMULA_CHANGES),
                            rows_with_formula_errors=sum(any(f.values()) for f in formula))
    comparisons = {}
    for name in rows[0]["comparisons"]:
        records = [row["comparisons"][name] for row in rows]
        outcomes = Counter(r["result"] for r in records)
        formula = [r["formula_changes"] for r in records]
        comparisons[name] = dict(
            wins=outcomes["win"], losses=outcomes["loss"], ties=outcomes["tie"],
            delta_word_errors=sum(r["delta_word_errors"] for r in records),
            word_edits=totals([r["word_edits"] for r in records], ("total", *EDITS)),
            formula_changes=totals(formula, FORMULA_CHANGES),
            rows_with_formula_changes=sum(any(f.values()) for f in formula),
        )
    return {**coverage, "stages": stages, "comparisons": comparisons}


def evaluate(readings_dir, text_dir, image_dir=None):
    with tarfile.open(ARCHIVE) as archive:
        historical, historical_image, expected, archive_hashes = archived_scores(archive)
        check_archive(archive, historical, historical_image, expected)
    lines, reading_hashes = read_initial(readings_dir, historical)
    text, text_hashes = parse_answers(read_pages(text_dir, "text"), "text", lines)
    image, image_hashes = None, None
    if image_dir is not None:
        image, image_hashes = parse_answers(read_pages(image_dir, "image"), "image", lines)
    rows = [row_report(key, historical[key], historical_image[key], text, image)
            for key in sorted(historical)]
    return {
        "pages": list(PAGES), "overall": summarize(rows),
        "per_page": {p: summarize([row for row in rows if row["page"] == p]) for p in PAGES},
        "rows": rows,
        "sha256": dict(development_archive_members=archive_hashes, readings=reading_hashes,
                       text=text_hashes, image=image_hashes),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readings", type=Path, help="directory of blind A1 page readings")
    parser.add_argument("--text", type=Path, help="directory of text-pass answer JSON")
    parser.add_argument("--image", type=Path, help="directory of image-pass answer JSON")
    parser.add_argument("--out", type=Path, help="write the full per-row JSON report")
    parser.add_argument("--check-archive", action="store_true", help="replay the historical scores")
    args = parser.parse_args()
    try:
        if args.check_archive:
            require(not any((args.readings, args.text, args.image, args.out)),
                    "--check-archive is a standalone aggregate check")
            with tarfile.open(ARCHIVE) as archive:
                historical, historical_image, expected, _ = archived_scores(archive)
                summary = check_archive(archive, historical, historical_image, expected)
        else:
            require(args.readings is not None and args.text is not None,
                    "--readings and --text are required")
            report = evaluate(args.readings, args.text, args.image)
            summary = report["overall"]
            if args.out:
                with args.out.open("x", encoding="utf-8") as destination:
                    json.dump(report, destination, indent=2)
                    destination.write("\n")
    except (OSError, ValueError, TypeError, KeyError, tarfile.TarError) as exc:
        parser.exit(2, f"score: {exc}\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
