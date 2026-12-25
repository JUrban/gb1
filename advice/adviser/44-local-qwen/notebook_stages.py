"""Check 1934 stage membership against manifest names, without loading a reading or image."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from notebook_panels import OMIT, positions
from paired_regions import require

BASE = ("rows", "first_reading", "layout")
LATER = ("text", "image", "editor", "collation", "formulas_second")


def inventory(manifest, record):
    names = [entry["name"] for entry in manifest]
    require(len(names) == len(set(names)) == 63 and all(names), "expected original position names")
    keys = [entry["name"] for entry in record["pages"]]
    require(len(keys) == 63 and set(keys) == set(names), "different manifest")
    pos = {k: i for i, k in enumerate(names, 1)}
    by_stage = {}
    for entry in record["pages"]:
        stages = entry["stages"]
        require(type(stages) is list and all(isinstance(s, str) for s in stages)
                and len(stages) == len(set(stages)), "invalid stages")
        for stage in stages:
            by_stage.setdefault(stage, set()).add(pos[entry["name"]])
    return by_stage


def report(manifest, record):
    seen = inventory(manifest, record)
    result = {}
    for stage in (*BASE, *LATER):
        expected = set(positions(() if stage in BASE else OMIT["alice_61"]))
        actual = seen.get(stage, set())
        result[stage] = dict(present=len(actual), extra=len(actual-expected), absent=len(expected-actual))
    return result


def example(with_stops=True):
    """Simulate a folder with 63 positions and collation only on the 61 retained."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"scripts"))
    import provenance
    manifest = [dict(name=f"synthetic{i:03d}") for i in positions(())]
    pages = [dict(item, file=f"p{i:03d}.md", run="synthetic",
                  collated=None if i in OMIT["alice_61"] else {"applied": 1})
             for i, item in enumerate(manifest, 1)]
    with TemporaryDirectory() as d:
        (Path(d)/"pages.json").write_text(json.dumps(pages))
        stops = {manifest[i-1]["name"]: dict(stage="layout", why="fixture") for i in OMIT["alice_61"]}
        facts = dict(last_stage=stops) if with_stops else {}
        record = provenance.record(d, facts, {"name": "synthetic"}, "fixture", "2026-12-25")
    return report(manifest, record)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path)
    p.add_argument("--provenance", type=Path)
    p.add_argument("--omit-stops", action="store_true", help="synthetic control without last_stage facts")
    a = p.parse_args()
    if bool(a.manifest) != bool(a.provenance) or (a.manifest and a.omit_stops):
        p.error("provide both files, or neither to run the synthetic example")
    counts = report(json.loads(a.manifest.read_bytes()), json.loads(a.provenance.read_bytes())) if a.manifest else example(not a.omit_stops)
    print(json.dumps(counts, indent=2))
