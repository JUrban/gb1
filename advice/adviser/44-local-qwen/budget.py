"""Fresh input-only copies of the original whole-page pass for a paired budget comparison."""
from argparse import ArgumentParser
from pathlib import Path
import shutil

PAGES = (30, 53, 89, 118)
BUDGETS = (512, 2048)


def prepare(run):
    source = run / "page/passes/text"
    for budget in BUDGETS:
        dest = run / f"b{budget}/passes/text"
        (dest / "pages").mkdir(parents=True)
        (dest / "answers").mkdir()
        for p in PAGES:
            name = f"p{p:03d}.txt"
            shutil.copyfile(source / "pages" / name, dest / "pages" / name)
        shutil.copyfile(source / "INSTRUCTIONS.md", dest / "INSTRUCTIONS.md")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    prepare(parser.parse_args().out)
