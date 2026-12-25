"""Public counts, local scoring and isolation checks. No manuscript images needed."""

import csv
import json
import re
import sys
import tempfile
from pathlib import Path

import gallery_bounds as gb
from labels_only import SOURCE_PAGES, build, gallery_index


def reject(f, *args):
    try:
        f(*args)
    except (ValueError, FileExistsError):
        return
    raise AssertionError(f"{f.__name__} accepted an invalid input")


def test_at(root, tmp):
    result = gb.describe(root)
    assert result == json.loads(Path(__file__).with_name("results.json").read_text())
    refs, _, _, _ = gb.split_data(root)
    source = tmp / "g8"
    out = tmp / "word_list"
    cfg = root / "config/eye.md"
    (source / "gallery").mkdir(parents=True)
    (source / "INSTRUCTIONS.md").write_text(
        re.sub(r"\d+ spellings", "273 spellings", cfg.read_text())
    )
    idx = source / "gallery/index.json"
    ix = {}
    with (root / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            word = gb.core(r["written"])
            if (
                int(r["page"]) in SOURCE_PAGES
                and r["alignment"] == "hand"
                and word
                and len(ix.setdefault(word, [])) < 4
            ):
                ix[word].append(r["crop"] + ".png")
    idx.write_text(json.dumps(ix))
    assert gallery_index(idx) == ix
    for folder in ["sheets", "answers", "work"]:
        (source / folder).mkdir()
    wanted = {Path("gallery/index.json")}
    for p in gb.TARGET:
        (source / f"rows/p{p:03}").mkdir(parents=True)
        for f in [Path(f"rows/p{p:03}/r00.jpg"), Path(f"sheets/p{p:03}_rows00-04.jpg")]:
            (source / f).write_bytes(b"query")
            wanted.add(f)
    for name in [
        "answers/p041.json",
        "work/draft.txt",
        "gallery/test.png",
        "rows/p041/extra.jpg",
        "sheets/p039_rows00-02.jpg",
    ]:
        (source / name).write_text("private")
    build(source, out, cfg)
    assert {f.relative_to(out) for f in out.rglob("*") if f.is_file()} == wanted | {
        Path("INSTRUCTIONS.md")
    }
    assert all((out / f).read_bytes() == (source / f).read_bytes() for f in wanted)
    assert not list((out / "answers").iterdir())
    reject(build, source, out, cfg)
    (source / "pages").mkdir()
    reject(build, source, tmp / "leak", cfg)
    assert not (tmp / "leak").exists()
    answers = tmp / "answers"
    answers.mkdir()

    def write(field, blank=False, omit=None):
        for p in sorted(gb.TARGET):
            rows = {
                f"{i:02}": {
                    field: "⟨?:abc⟩" if blank else " ".join(w or "¤" for w in row)
                }
                for (pg, i), row in refs.items()
                if pg == p and (pg, i) != omit
            }
            (answers / f"p{p:03}.json").write_text(
                json.dumps({"page": p, "rows": rows})
            )

    for field in ("reading", "strict"):
        for blank in (False, True):
            write(field, blank)
            stats = gb.actual(root, answers, idx)
            for k, n in {
                "all": 256,
                "covered": 138,
                "uncovered": 118,
                "single_scored": 70,
                "single_indexed": 64,
            }.items():
                assert stats[k]["n"] == n and stats[k]["right"] == (0 if blank else n)
                expected = result["archived_text_pass_vs_first"][k]["right"]
                assert stats[k]["baseline_right"] == expected
                assert stats[k]["gained"] == (0 if blank else n - expected)
                assert stats[k]["lost"] == (expected if blank else 0)
                assert stats[k]["missing"] + stats[k]["nonletter_or_gap"] == (
                    n if blank else 0
                )
                assert not stats[k]["wrong_letters"]
    same = gb.actual(root, answers, idx, answers)
    assert all(v["gained"] == v["lost"] == 0 for v in same.values())
    write("reading", omit=min(refs))
    reject(gb.actual, root, answers, idx)
    write("reading")
    ix["ersatzbezeichnung"] = ix.pop(min(ix))
    idx.write_text(json.dumps(ix))
    reject(gb.actual, root, answers, idx)
    ix["ersatzbezeichnung"][0] = "Hs973-212_p041_l01_w00.png"
    idx.write_text(json.dumps(ix))
    reject(gallery_index, idx)
    reject(gb.unique, [("a", 1), ("a", 2)])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        test_at(Path(sys.argv[1]).resolve(), Path(d))
    print("Public counts, G8 isolation, raw and converted scoring, invalid inputs OK")
