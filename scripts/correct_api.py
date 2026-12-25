"""The corrector as an API call: page files in, answer files out.

Sends the page files of `correct.py make` to a Claude model, in groups of consecutive pages, with the
instructions of config/corrector.md (and, if given, worked examples from `correct.py examples`), and writes
one pNNN.json per page in the form `correct.py score` and `correct.py changes` read.

    correct_api.py PAGES_DIR ANSWERS_DIR [--examples EXAMPLES.md] [--model claude-opus-5-6] [--effort high]
                   [--group 9] [--instructions config/corrector.md] [--dry-run]

Credentials are taken from the environment by the SDK (`ant auth login`, or ANTHROPIC_API_KEY); every call is
billed to that account.  --dry-run builds the requests and prints their sizes without sending anything.
Pages that already have an answer file are skipped, so an interrupted run can be continued.

NOT YET RUN AGAINST THE API (no credentials on the development machine): the measurements in the notebook were
made with Claude Code agents reading the same files and the same instructions.  The request shapes follow the
SDK documentation; the conversion of a response into answer files is covered by tests/test_decode.py.
"""
import argparse, glob, json, os, re, sys, time

SCHEMA = {
    "type": "object",
    "properties": {
        "pages": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "page": {"type": "integer"},
                    "rows": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "row": {"type": "string"},
                                "strict": {"type": "string"},
                                "best": {"type": "string"},
                                "changes": {
                                    "type": "array",
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "from": {"type": "string"},
                                            "to": {"type": "string"},
                                            "kind": {"type": "string", "enum": ["alt", "raw", "ending", "conjecture"]},
                                            "sure": {"type": "integer"},
                                            "why": {"type": "string"},
                                        },
                                        "required": ["from", "to", "kind", "sure", "why"],
                                        "additionalProperties": False,
                                    },
                                },
                            },
                            "required": ["row", "strict", "best", "changes"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["page", "rows"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["pages"],
    "additionalProperties": False,
}

DELIVERY = """You are called through an API and cannot write files. Where the instructions ask for one file
per page, return instead ONE JSON object: {"pages": [{"page": 3, "rows": [{"row": "07", "strict": "...",
"best": "...", "changes": [...]}]}]}, with one entry per page file below, and in `rows` only the rows in
which you change something (an empty list if none). `row` is the two-digit row number of the page file."""


def groups(pages_dir, n):
    """Consecutive page files in groups of at most n; a jump in the page numbers starts a new group."""
    files = sorted(glob.glob(f"{pages_dir}/p*.txt"))
    out, cur, last = [], [], None
    for f in files:
        p = int(re.search(r"p(\d+)\.txt$", f).group(1))
        if cur and (len(cur) >= n or (last is not None and p != last + 1)):
            out.append(cur); cur = []
        cur.append((p, f)); last = p
    if cur:
        out.append(cur)
    return out


def build_request(group, instructions, examples=None):
    """(system blocks, user text) for one group of pages.  The system part is the same for every group, so it
    is marked for the prompt cache."""
    text = instructions
    if examples:
        text += "\n\n" + examples
    system = [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]
    parts = [open(f, encoding="utf-8").read().rstrip() for _, f in group]
    user = DELIVERY + "\n\nThe page files:\n\n" + "\n\n".join(parts)
    return system, user


def page_rows(page_file):
    """The two-digit row numbers a page file shows for reading (rows given as `known`, `formula` or `other`
    are context and not to be answered)."""
    rows, cur = set(), None
    for line in open(page_file, encoding="utf-8"):
        m = re.match(r"row (\d+)\b", line)
        if m:
            cur = f"{int(m.group(1)):02d}"
        elif cur and re.match(r"\s+first\s*:", line):      # only a row with a reading can be answered
            rows.add(cur)
    return rows


def to_answer_files(data, group_pages, rows_of=None):
    """The model's JSON -> ({page: answer file content}, problems) in the layout of correct.py.

    A run is accepted only if `problems` is empty: the answer must hold exactly one entry for every page of
    the group and no other page, and every row it names must be a row of that page's file (`rows_of`:
    {page: set of two-digit row numbers}).  Without this check a page the model left out would silently
    become a file that says "nothing to change"."""
    out = {p: {"page": p, "rows": {}} for p in group_pages}
    problems, seen = [], []
    for pg in data.get("pages") or []:
        p = pg.get("page")
        if p not in out:
            problems.append(f"page {p} is not in the request"); continue
        if p in seen:
            problems.append(f"page {p} answered twice"); continue
        seen.append(p)
        for r in pg.get("rows") or []:
            m = re.search(r"\d+", str(r.get("row", "")))
            if not m:
                problems.append(f"page {p}: row without a number ({r.get('row')!r})"); continue
            row = f"{int(m.group()):02d}"
            if rows_of is not None and row not in rows_of[p]:
                problems.append(f"page {p}: row {row} is not in the page file"); continue
            if row in out[p]["rows"]:
                problems.append(f"page {p}: row {row} answered twice"); continue
            if not r.get("strict"):
                problems.append(f"page {p}: row {row} without a strict text"); continue
            out[p]["rows"][row] = {
                "strict": r["strict"], "best": r.get("best") or r["strict"], "changes": r.get("changes") or []}
    problems += [f"page {p} has no entry in the answer" for p in group_pages if p not in seen]
    return out, problems


def call(client, a, system, user):
    """One streamed request; returns (parsed JSON or None, final message)."""
    import anthropic
    kw = dict(model=a.model, max_tokens=64000, system=system, messages=[{"role": "user", "content": user}],
              thinking={"type": "adaptive"},
              output_config={"effort": a.effort, "format": {"type": "json_schema", "schema": SCHEMA}})
    try:
        if a.no_fallback:
            with client.messages.stream(**kw) as stream:
                msg = stream.get_final_message()
        else:               # a request declined by a safety classifier is re-run on the model the API routes it to
            with client.beta.messages.stream(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kw) as stream:
                msg = stream.get_final_message()
    except anthropic.RateLimitError:
        print("  rate limited after the SDK's retries; wait and run again (finished pages are kept)"); raise
    except anthropic.APIStatusError as e:
        print(f"  API error {e.status_code}: {e.message}"); raise
    except anthropic.APIConnectionError:
        print("  network error; run again (finished pages are kept)"); raise
    if msg.stop_reason != "end_turn":     # max_tokens, refusal, schema_enforcement_failed: nothing usable
        return None, msg
    text = next((b.text for b in reversed(msg.content) if b.type == "text"), None)
    try:
        return (json.loads(text) if text else None), msg
    except ValueError:
        return None, msg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages"); ap.add_argument("answers")
    ap.add_argument("--instructions", default="/project/config/corrector.md")
    ap.add_argument("--examples")
    ap.add_argument("--model", default="claude-opus-5-6")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--group", type=int, default=9, help="pages per request (neighbouring pages are context)")
    ap.add_argument("--no-fallback", action="store_true", help="do not let the API re-run a declined request on another model")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.answers, exist_ok=True)
    instructions = open(a.instructions, encoding="utf-8").read()
    examples = open(a.examples, encoding="utf-8").read() if a.examples else None
    todo = []
    for g in groups(a.pages, a.group):
        if all(os.path.exists(f"{a.answers}/p{p:03d}.json") for p, _ in g):
            continue
        todo.append(g)
    print(f"{len(todo)} requests to send ({sum(len(g) for g in todo)} pages), model {a.model}, effort {a.effort}")
    if a.dry_run:
        for g in todo:
            system, user = build_request(g, instructions, examples)
            print(f"  pages {g[0][0]}-{g[-1][0]}: system {len(system[0]['text'])} characters (cached after the first call), pages {len(user)} characters")
        return
    import anthropic
    client = anthropic.Anthropic()
    use = dict(input=0, cache_read=0, cache_write=0, output=0)
    log = open(f"{a.answers}/_run.jsonl", "a", encoding="utf-8")
    for g in todo:
        system, user = build_request(g, instructions, examples)
        data, msg = None, None
        for attempt in (1, 2):               # one more try when the output is unusable; API errors are raised
            t0 = time.time()
            data, msg = call(client, a, system, user)
            u = msg.usage
            use["input"] += u.input_tokens; use["output"] += u.output_tokens
            use["cache_read"] += u.cache_read_input_tokens or 0; use["cache_write"] += u.cache_creation_input_tokens or 0
            log.write(json.dumps(dict(pages=[p for p, _ in g], attempt=attempt, request_id=msg._request_id, model=msg.model,
                                      stop_reason=msg.stop_reason, seconds=round(time.time() - t0, 1), input=u.input_tokens,
                                      output=u.output_tokens, cache_read=u.cache_read_input_tokens, cache_write=u.cache_creation_input_tokens)) + "\n")
            log.flush()
            if data is not None:
                files, problems = to_answer_files(data, [p for p, _ in g], {p: page_rows(f) for p, f in g})
                if not problems:
                    break
                print(f"  pages {g[0][0]}-{g[-1][0]}: answer rejected, attempt {attempt}: " + "; ".join(problems[:6]))
                data = None; continue
            print(f"  pages {g[0][0]}-{g[-1][0]}: no usable output (stop reason {msg.stop_reason}), attempt {attempt}")
        if data is None:
            print(f"  pages {g[0][0]}-{g[-1][0]}: given up; no answer files written for them"); continue
        if msg.model != a.model:
            print(f"  note: pages {g[0][0]}-{g[-1][0]} were answered by {msg.model}, not {a.model}")
        for p, content in files.items():
            json.dump(content, open(f"{a.answers}/p{p:03d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  pages {g[0][0]}-{g[-1][0]}: {sum(len(c['rows']) for c in files.values())} rows changed")
    print("tokens:", use)


if __name__ == "__main__":
    main()
