"""Private, development-only reader inputs. Keep scoring in a separate process."""
from argparse import ArgumentParser, Namespace
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import layout_pass
import look_again
import correct

DEV = (30, 53, 89, 118)
TEST = (25, 45, 64, 85, 91, 113)
NAMES = [f"p{p:03d}" for p in DEV]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def strip_reference(d, page):
    if (d.get("blind") is not True or d["page"] != f"p{page:03d}" or page not in DEV
            or not set(DEV + TEST).issubset(d["heldout"])
            or not d["model"].endswith("f2_joint_a1_p1r6z_s1/last.pt")):
        raise ValueError(f"Unexpected A1 input for {page}")
    rows = []
    for line in d["lines"]:
        row = {key: line[key] for key in ("line", "greedy", "lm_text") if key in line}
        row["nbest"] = [{"text": x["text"]} for x in line.get("nbest") or []]
        rows.append(row)
    return dict(page=d["page"], blind=True, heldout=d["heldout"], model=d["model"], lines=rows)


def prepare(data, out):
    layout = out / "geometry"
    for folder in ("readings", "pages", "lines"):
        (layout / folder).mkdir(parents=True, exist_ok=False)
    readings = out / "readings"
    readings.mkdir()
    text = out / "page/passes/text"
    (text / "pages").mkdir(parents=True)
    (text / "answers").mkdir()
    shutil.copyfile(ROOT / "config/corrector.md", text / "INSTRUCTIONS.md")
    pinned = load(ROOT / "annotations/row_boxes.json")["pages"]
    for p, name in zip(DEV, NAMES):
        d = strip_reference(load(data / "readings_blind_a1" / f"{name}.json"), p)
        lines = load(data / "lines" / f"{name}.json")
        if ([r["line"] for r in d["lines"]] != [r["line"] for r in lines["lines"]]
                or [r["bbox"] for r in lines["lines"]] != pinned[name[1:]]["rows"]):
            raise ValueError(f"Unexpected geometry for {name}")
        dump(readings / f"{name}.json", d)
        dump(layout / "readings" / f"{name}.json", d)
        dump(layout / "lines" / f"{name}.json", {"lines": [
            {"line": r["line"], "bbox": r["bbox"]} for r in lines["lines"]]})
        shutil.copyfile(data / "pages" / f"{name}.png", layout / "pages" / f"{name}.png")
        blind, n, known = correct.page_file(d, p, known=False, n_alts=8)
        if known:
            raise ValueError("Unexpected labelled row")
        (text / "pages" / f"{name}.txt").write_text(blind, encoding="utf-8")
        print(name, n, "rows,", len(blind), "characters")
    shutil.copytree(text, out / "group/passes/text")
    # Use manifest positions 1..4 only for the separate geometry smoke test.
    dump(layout / "pages.json", [{"name": name} for name in NAMES])
    layout_pass.make(Namespace(run=str(layout), out=str(layout / "passes/layout"),
                               sub="readings", only=None, pages=None))


def prepare_look(data, out):
    answers = out / "page/passes/text/answers"
    if {p.stem for p in answers.glob("p*.json")} != set(NAMES):
        raise ValueError("Need the complete set of four page answers")
    dest = out / "page/passes/look"
    if dest.exists():
        raise FileExistsError(dest)
    gallery = out / "gallery"
    look_again.BANK = str(data / "wordbank_b4a")
    look_again.gallery(Namespace(out=str(gallery), ban=",".join(map(str, DEV)), fold=-1))
    for name in NAMES:
        for line in load(out / "readings" / f"{name}.json")["lines"]:
            if not (data / "linecrops" / name / f"l{line['line']:02d}.jpg").is_file():
                raise FileNotFoundError(f"{name}, row {line['line']}")
    look_again.build(Namespace(out=str(dest), stage1=[str(answers)], gallery=str(gallery),
                               per_sheet=5, eye=None, crops=str(data / "linecrops")),
                     DEV, str(out / "readings"), known=False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("start", "look"))
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    (prepare if args.step == "start" else prepare_look)(args.data, args.out)
