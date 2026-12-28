"""Build the revised H91 text packet outside Git. No keys or answers are written."""

import argparse
import os
import shutil
from pathlib import Path

import match101 as m


def remove(line, num):
    mark = f"⟦{num}⟧"
    if line.count(mark) != 1:
        raise ValueError("insertion missing or ambiguous")
    if mark + " " in line:
        return line.replace(mark + " ", "", 1)
    if line.endswith(" " + mark):
        return line[: -len(mark) - 1]
    raise ValueError("non-separable insertion")


def erase(text, empty_ids):
    """Remove empty insertions and anonymize all remaining question numbers."""
    lines = text.splitlines(keepends=True)
    for _, _, offset, line in m.main_rows(text):
        clean = line
        for n in map(int, m.v.GAP.findall(line)):
            if n in empty_ids:
                clean = remove(clean, n)
        lines[offset] = lines[offset].replace(line, clean, 1)
    return m.v.GAP.sub(m.HOLE, "".join(lines))


def rebuild(text, old_empty, pairs):
    """Return text and a map from each new number to the old one (0 for an insertion)."""
    lines = text.splitlines(keepends=True)
    new = {(p.gap.page, p.gap.row): p.gap for p in pairs}
    if len(new) != len(pairs):
        raise ValueError("two insertions in one row")
    for page, row, offset, line in m.main_rows(text):
        edited = line
        for n in map(int, m.v.GAP.findall(line)):
            if n in old_empty:
                edited = remove(edited, n)
        if (page, row) in new:
            if m.v.GAP.search(line):
                raise ValueError("question reuse")
            edited = m.insert(line, new[page, row].index)
        lines[offset] = lines[offset].replace(line, edited, 1)
    mapping = {}

    def renumber(token):
        n = len(mapping) + 1
        mapping[n] = int(token[1])
        return f"⟦{n}⟧"

    revised = m.v.GAP.sub(renumber, "".join(lines))
    new_empty = {n for n, i in mapping.items() if not i}
    if len(new_empty) != len(pairs) or erase(text, old_empty) != erase(
        revised, new_empty
    ):
        raise ValueError("text changed outside insertions")
    sites, _ = m.collect(revised)
    old, _ = m.collect(text)
    if sorted(i for i in mapping.values() if i) != sorted(set(old) - set(old_empty)):
        raise ValueError("question keys changed")
    for n, i in mapping.items():
        s = sites[n]
        ref = old[i] if i else new[s.page, s.row]
        if (s.page, s.row, s.index, s.right, s.shape) != (
            ref.page,
            ref.row,
            ref.index,
            ref.right,
            ref.shape,
        ):
            raise ValueError("question moved")
    return revised, mapping


def packet():
    text = (m.H91 / "pages.md").read_text()
    roles = m.kinds()
    groups, _, _, pairs = m.plan(text, roles)
    if len(pairs) != 8:
        raise ValueError("unexpected number of pairs")
    revised, mapping = rebuild(text, {s.number for s in groups["empty"]}, pairs)
    return revised, mapping, pairs


def write(folder):
    if folder.resolve().is_relative_to(m.HERE.parents[2]):
        raise ValueError("choose a new private folder outside the repository")
    text, mapping, pairs = packet()
    folder.mkdir(parents=True, mode=0o700, exist_ok=False)
    (folder / "pages.md").write_text(text)
    shutil.copyfile(m.H91 / "TASK.md", folder / "TASK.md")
    print(f"Built {len(mapping)} questions including {len(pairs)} matched pairs")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    write(parser.parse_args().folder)
