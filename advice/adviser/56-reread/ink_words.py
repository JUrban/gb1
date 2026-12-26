"""Show only ranked word proposals for one physical row of a private ink search."""
import argparse
import json
from pathlib import Path
import re


def index(search):
    if search.get("pipeline") != "a1-gallery-search-v1":
        raise ValueError("unrecognized search")
    rows = {}
    for q in search["queries"]:
        for r in q["rows"]:
            key = q["page"], int(r["row"])
            if key in rows:
                raise ValueError("duplicate physical row")
            spellings = [v["word"] for v in r["ranked"]]
            if len(set(spellings)) != len(spellings) or any(
                    not re.fullmatch("[a-zäöü]+",w) for w in spellings):
                raise ValueError("unexpected proposal")
            rows[key] = spellings
    return rows


def lookup(rows, page, line, limit=30):
    if not 1 <= limit <= 30:
        raise ValueError("expected 1 to 30 words")
    if (page,line) not in rows:
        raise ValueError("row outside the prepared search")
    return rows[page,line][:limit]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("search",type=Path)
    cli.add_argument("page",type=int)
    cli.add_argument("line",type=int)
    cli.add_argument("--limit",type=int,default=30)
    a = cli.parse_args()
    words = lookup(index(json.loads(a.search.read_bytes())),a.page,a.line,a.limit)
    print(json.dumps(dict(page=a.page,line=a.line,proposals=words),ensure_ascii=False))
