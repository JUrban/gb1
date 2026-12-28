"""Replay the 8g scorer and publisher in a temporary checkout of the inputs."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2

import places99 as p

GAPS = p.ROOT / "annotations/gaps2930"
ARCHIVE = GAPS / "unread_marks_h84"
CASE = "p067_l01"
lm = p.lm


def load(path):
    return json.loads(path.read_text())


def stage(root):
    # cmd_publish copies files under the script's own root, even with --out.
    work = root / "trial"
    data = load(ARCHIVE / "places.json")
    inputs = [
        "PB-MathLog27-30.tex",
        "scripts/loop_marks.py",
        "annotations/scholar_loop/ms2930/unread_marks.json",
    ]
    pages = set()
    for x in data["places"]:
        page, row = map(int, re.fullmatch(r"p(\d+)_l(\d+)", x["name"]).groups())
        if page not in p.PAGES:
            raise ValueError(x)
        x.update(page=page, row=row)
        pages.add(page)
    for page in sorted(pages):
        inputs.append(f"annotations/gaps2930/p{page:03}.json")
        png = root / f"data/pages/p{page:03}.png"
        png.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(
            str(png),
            cv2.cvtColor(p.camera(page), cv2.COLOR_RGB2BGR),
            [cv2.IMWRITE_PNG_COMPRESSION, 1],
        ):
            raise OSError(png)
    for name in inputs:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p.ROOT / name, root / name)
    for reader in p.READERS:
        (work / reader).mkdir(parents=True)
        for name in ("answers.tsv", "done.txt"):
            shutil.copyfile(ARCHIVE / reader / name, work / reader / name)
        shutil.copyfile(ARCHIVE / "rows.md", work / reader / "rows.md")
    (work / "host-only.json").write_text(json.dumps(data))
    return work


def run(work, *args):
    root = work.parent
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join(
            [str(p.ROOT / "src"), os.environ.get("PYTHONPATH", "")]
        ),
    )
    script = root / "scripts/loop_marks.py"
    subprocess.run(
        [sys.executable, "-B", str(script), args[0], str(work), *args[1:]],
        check=True,
        env=env,
        cwd=root,
        stdout=subprocess.DEVNULL,
    )


def match_letter(work):
    # One deliberately artificial answer. Preserve both notes and all controls.
    path = work / "sonnet/answers.tsv"
    source = lm.read_answers(work / "opus/answers.tsv", {CASE})[CASE][0]
    rows = path.read_text().splitlines(keepends=True)
    (target,) = [i for i, row in enumerate(rows) if row.startswith(CASE + "\t")]
    fields = rows[target].split("\t")
    if lm.norm(fields[1]) == lm.norm(source):
        raise ValueError("unexpected original agreement")
    fields[1] = source
    rows[target] = "\t".join(fields)
    path.write_text("".join(rows))


def signature(mark):
    return [mark["decision"], mark["printed"], mark["why"]]


def publish(work):
    run(
        work,
        "publish",
        "--rule",
        "h84",
        "--min-controls",
        "3",
        "--min-planted",
        "3",
        "--out",
        str(work / "trial.json"),
    )
    return load(work / "trial.json")


def replay(work):
    run(work, "score")
    score = load(work / "score.json")
    pub = publish(work)
    # Try the change only on a throwaway copy and reuse precisely the same score.
    script = work.parent / "scripts/loop_marks.py"
    subprocess.run(
        ["patch", "--batch", "--fuzz=0", str(script), str(p.HERE / "candidate.patch")],
        check=True,
        cwd=work.parent,
        stdout=subprocess.DEVNULL,
    )
    candidate = publish(work)
    shutil.copyfile(p.ROOT / "scripts/loop_marks.py", script)
    revised = {
        f"p{m['page']:03}_l{m['row']:02}": signature(m) for m in candidate["marks"]
    }
    archived = load(GAPS / "unread_marks_blind_h84.json")
    ref = {f"p{m['page']:03}_l{m['row']:02}": signature(m) for m in archived["marks"]}
    host = load(work / "host-only.json")["places"]
    scored = {q["name"]: q for q in score["asked"]}
    output = {}
    for m in pub["marks"]:
        name = f"p{m['page']:03}_l{m['row']:02}"
        q = scored[name]
        if name != CASE and signature(m) != ref[name]:
            raise ValueError(f"unexpected difference at {name}")
        output[name] = dict(
            same=q["same_place"],
            alike=q["readers_alike"],
            matches_archive=signature(m) == ref[name],
        )
        if name != CASE and revised[name] != signature(m):
            raise ValueError(f"candidate changed {name}")
        if name == CASE:
            # This typed-item branch uses no near-formula list.
            answers = {r: w["answer"] for r, w in m["answers"].items()}
            direct = lm.decide2(
                answers,
                m["loop"]["reading"],
                m["now"],
                [],
                pub["counting"],
                same_ink=q["same_place"],
            )
            output[name].update(
                published=signature(m), explicit=list(direct), candidate=revised[name]
            )
    if set(output) != set(ref) or set(ref) != set(scored):
        raise ValueError("question mismatch")
    names = {x["name"] for x in host}
    places = [lm.read_answers(work / n / "answers.tsv", names) for n in p.READERS]
    controls = {}
    for x in host:
        if x["kind"] != "control":
            continue
        name = x["name"]
        a, b = [lm.place_of(d[name][2]) for d in places]
        controls[name] = lm.same_place(a, b)
        if not controls[name]:
            controls[name] = lm.same_place(a, b, p.ink(x["page"]))
    return dict(
        controls_same=controls,
        control_scores_match=score["readers"]
        == load(ARCHIVE / "score.json")["readers"],
        counting=pub["counting"],
        asked=output,
    )


def main():
    with tempfile.TemporaryDirectory(prefix="replay99-") as d:
        root = Path(d).resolve()
        if root.is_relative_to(p.ROOT):
            raise ValueError("Set TMPDIR outside Git")
        work = stage(root)
        actual = replay(work)
        match_letter(work)
        test = replay(work)
        if not (
            test["controls_same"] == actual["controls_same"]
            and test["control_scores_match"]
        ):
            raise ValueError("controls changed")
        return dict(archive=actual, synthetic_67=test["asked"][CASE])


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True, indent=2, ensure_ascii=False))
