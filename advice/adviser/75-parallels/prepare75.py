"""Build a private, local search kit from public lecture rows and five reference texts."""

import argparse
import json
import re
import shutil
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts")]
import scholar_loop as loop

import books75
from parallel75 import PAGES, RESERVED, Query, prompt, windows

DATA = ROOT / "annotations/scholar_loop/ms2930"
if not set(loop.TEST2930) <= RESERVED:
    raise ValueError("Check updated page embargo before loading any manuscript")


def rows():
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ResourceWarning)
        for n in PAGES:
            out[n] = {
                k: (tag, t)
                for k, tag, t, _ in loop.edition_rows(n)[0]
                if tag in ("T", "M") and "shorthand, not transcribed" not in t
            }
    return out


def books(folder):
    return windows(
        {
            label: {
                k: t.split()
                for k, t in books75.sections(label, books75.read(folder, label))
            }
            for label in books75.SOURCES
        }
    )


def logs(pages):
    for n in PAGES:
        (file,) = (DATA / "units").glob(f"*/page{n:03}/loop.tsv")
        for i, line in enumerate(file.read_text().splitlines(), 1):
            c = line.split("\t")
            q = prompt(n, i, c[:4], pages)
            if q:
                yield q, c


def agenda():
    res = DATA / "results"
    table = {
        x[0]: x[3:5]
        for x in (
            line.split("\t") for line in (res / "results.tsv").read_text().splitlines()
        )
    }
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ResourceWarning)
        items = loop.next_items(str(res / "open_v3.md"), ("b",))
    for _, num, text in items:
        pages = tuple(sorted(set(loop.next_pages(text))))
        assert set(pages) <= set(PAGES) and pages
        extra = " ".join(
            " ".join(table[key]) for key in re.findall(r"\bR\d{3}\b", text)
        )
        yield Query(f"g{num:02}", pages, text, extra)


def build(folder, out):
    corpus = {"pages": rows(), "books": {}, "original": {}}
    for label in books75.SOURCES:
        raw = books75.read(folder, label)
        corpus["books"][label] = {k: t.split() for k, t in books75.sections(label, raw)}
        if label in ("Principia", "Russell", "Dedekind", "Couturat"):
            corpus["original"][label] = {
                k: " ".join(t.split())
                for k, t in books75.sections(label, raw, inspect=True)
            }
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    shutil.copyfile(HERE / "parallel75.py", out / "query.py")
    (out / "corpus.json").write_text(json.dumps(corpus, ensure_ascii=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--books", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    build(args.books, args.out)
