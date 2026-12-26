"""Preflight the H63 search using public data. These are hypothetical interventions."""

import contextlib
import io
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "config/scholar_search")]
import search

from compare76 import ROOT, analyze, frozen, public_rows, sl


def corpus(path):
    with path.open("w") as f:
        for page, rows in public_rows():
            for i, layer, t, _ in rows:
                if layer not in ("T", "M"):
                    continue
                tokens = re.findall(r"\$[^$]*\$[.,;:)]*|\S+", t)
                if tokens:
                    print(
                        "public",
                        page,
                        f"r{i:02}",
                        layer,
                        " ".join(f"{j}:{x}" for j, x in enumerate(tokens, 1)),
                        sep="\t",
                        file=f,
                    )


def shows(C, query, page, rc):
    lines = []
    C.show(C.by_shape(search.shape(query)), page, 8, lines)
    return any(line.startswith(f"p. {page} r{rc:02} ") for line in lines)


def baseline():
    """Use precisely the unit lists and the two columns of the registered count."""
    counts = {}
    for path in sorted(
        (ROOT / "annotations/scholar_loop/ms2930/argue").glob("g*/steps.tsv")
    ):
        units = next(
            line
            for line in path.with_name("ITEM.md").read_text().splitlines()
            if line.startswith("units in your folder:")
        )
        mine = {
            int(n)
            for block in re.findall(r"\(pages ([0-9, ]+)\)", units)
            for n in block.split(",")
        }
        assert mine
        rows = [
            r.split("\t")
            for r in path.read_text().splitlines()
            if len(r.split("\t")) >= 4
        ]
        refs = {}
        for step in rows:
            outside = [
                (n, found)
                for n, found in sl.cited_pages(step[1] + " ; " + step[3])
                if n not in mine
            ]
            if outside:
                refs[step[0]] = any(r for _, r in outside)
        counts[path.parent.name] = dict(
            steps=len(rows), external=len(refs), with_row=sum(refs.values()), ids=refs
        )
    return counts


def audit(tmp):
    path = Path(tmp) / "lecture_rows.tsv"
    corpus(path)
    C = search.Corpus(path)
    text, _, planted, _ = frozen()
    counts = Counter(
        rows=len(C.rows),
        pages=len(set(r["page"] for r in C.rows)),
        formulas=sum("$" in r["text"] for r in C.rows),
    )

    def run(args):
        with contextlib.redirect_stdout(io.StringIO()):
            return search.main(args, corpus=str(path), folder=tmp)

    for x in planted:
        page, r, _ = x.address
        prefix = f"p. {page} r{r:02} "
        assert x.original in C.rows[C.at[page, f"r{r:02}"]]["text"]
        counts["targets"] += 1
        counts["open_self"] += any(
            line.startswith(prefix) and x.original in line
            for line in run(["open", str(page)])
        )
        counts["row_self"] += any(
            line.startswith(prefix) for line in run(["row", str(page), str(r)])
        )
        counts["damaged_shape_self"] += shows(C, x.damage, page, r)
        counts["source_shape_self"] += shows(C, x.original, page, r)
    for tex in text.values():
        t = analyze(tex)[0]
        if t and r"\sim" in tex:
            counts["parseable_sim"] += 1
            counts["lost_equivalence"] += search.shape(tex).count("↔") < tex.count(
                r"\sim"
            )
    examples = {}
    for page, z in [
        (24, r"A \lor (A \seq B)"),
        (28, r"A \to (A \lor B)"),
        (97, r"(Ex) A(x) \vee (Ex) B(x)"),
    ]:
        output = run(["formula", z, "--from", str(page)])
        examples[str(page)] = {}
        for line in output:
            if line.startswith("##"):
                part = line.split()[1].rstrip(":")
                examples[str(page)][part] = []
            if line.startswith("p. "):
                examples[str(page)][part].append(" ".join(line.split()[1:3]))
    return dict(
        counts=counts,
        h62=baseline(),
        examples=examples,
        parser={
            z: " ".join(search.shape(z))
            for z in (
                r"A \sim B",
                r"A \equiv B",
                r"A \sim (B \to A)",
                r"A \overline{B}",
                r"A_1 \& A_2 \seq A_1",
                r"A_1 \& A_2 \seq A_2",
            )
        },
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(audit(tmp), ensure_ascii=False, sort_keys=True, indent=2))
