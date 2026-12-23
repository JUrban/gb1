#!/usr/bin/env python
"""Append rows to notes/alignment_findings.md.
  note.py silent  "<page>" "<what>"
  note.py contra  "<page/line>" "<transcription>" "<what the reader saw>"
  note.py layout  "<text>"
Several rows: repeat the group, separated by '--'."""
import sys
p = "/project/notes/alignment_findings.md"
s = open(p, encoding="utf-8").read()
args = sys.argv[1:]
groups, cur = [], []
for a in args:
    if a == "--":
        groups.append(cur); cur = []
    else:
        cur.append(a)
groups.append(cur)
for g in groups:
    kind, rest = g[0], [x.replace("|", "/") for x in g[1:]]
    if kind == "silent":
        a = s.index("\n## Places where the ink contradicts"); s = s[:a].rstrip("\n") + f"\n| {rest[0]} | {rest[1]} |\n" + s[a:]
    elif kind == "contra":
        b = s.index("\n## Layout notes"); s = s[:b].rstrip("\n") + f"\n| {rest[0]} | {rest[1]} | {rest[2]} |\n" + s[b:]
    else:
        s = s.rstrip("\n") + f"\n* {rest[0]}\n"
open(p, "w", encoding="utf-8").write(s)
print("rows added:", len(groups))
