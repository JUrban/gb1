"""Private structural test on the four prepared pilot layout pages."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import qwen_layout as layout
from qwen_local import ALIAS, PORT, Ask, Server, decode, save_new

LIMIT = 160
ADD = """
Use one observation per distinct feature. Never repeat an observation. Keep every visual
reason and the remarks under 160 characters. Use at most four digits per page number."""


def bounded(schema, counts):
    rows, words = len(counts), max(counts.values())
    result = deepcopy(schema)

    def visit(node, field=""):
        if isinstance(node, dict):
            if node.get("type") == "array":
                node["maxItems"] = {"rows": 2 * rows, "marks": rows, "order": rows,
                                    "continues": rows, "struck": words, "words": words}[field]
            if node.get("type") == "string" and "pattern" in node:
                node["pattern"] = r"^[0-9]{1,4}\.?$"
            if node.get("type") == "string" and field in ("seen", "remarks"):
                node["maxLength"] = LIMIT
            for key, value in node.items():
                visit(value, field if key == "anyOf" else key)
        elif isinstance(node, list):
            for value in node:
                visit(value, field)
    visit(result)
    return result


def signatures(items):
    return sorted(json.dumps({k: v for k, v in item.items() if k not in ("seen", "sure")},
                             sort_keys=True) for item in items)


def inspect(answer, counts):
    issues = []
    prose = [answer["remarks"]]
    for field in ("rows", "marks"):
        items = answer[field]
        if len(set(signatures(items))) != len(items):
            issues.append("duplicate_" + field)
        prose.extend(item["seen"] for item in items)
    if max(map(len, prose)) >= LIMIT:
        issues.append("capped_prose")
    if len(answer["rows"]) > 2 * len(counts) or len(answer["marks"]) > len(counts):
        issues.append("array_overflow")
    numbers = [answer["page_number"], (answer["continues_at"] or {}).get("page")]
    numbers += [mark.get("from_page") for mark in answer["marks"]]
    numbers += [item.get("target", {}).get("page") for item in answer["rows"]]
    if any(n and len(n.rstrip(".")) > 4 for n in numbers):
        issues.append("number_overflow")
    return issues


def structural(answer):
    return (signatures(answer["rows"]), signatures(answer["marks"]),
            answer["order"], answer["continues_at"], answer["page_number"])


def read(folder, dest, server, page):
    name = f"p{page:03d}"
    _, counts = layout._numbered_text(layout._prepared_file(folder, name + ".txt"), page)
    ask = Ask(server, dest / "requests")

    def restrict(**request):
        request["schema"] = bounded(request["schema"], counts)
        request["system"] += ADD
        return ask(**request)

    try:
        answer = layout.read_page(folder, page, restrict)
    except ValueError as exc:
        # Keep detailed diagnostics private. A missing reply stays missing.
        print(name, str(exc), file=sys.stderr)
        return dict(position=page, issues=["reply_or_address_failure"])
    issues = inspect(answer, counts)
    result = dict(position=page, issues=issues, tokens=ask.calls[0]["usage"]["completion_tokens"],
                  findings=len(answer["rows"]), marks=len(answer["marks"]))
    if not issues:
        save_new(dest / "answers" / (name + ".json"), answer)
    return result


def trial(run):
    folder, dest = run / "geometry/passes/layout", run / "bounded-layout"
    dest.mkdir()
    server = Server(PORT, ALIAS)
    server.check()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda p: read(folder, dest, server, p), range(1, 5)))
    save_new(dest / "outcomes.json", results)
    for result in results:
        p = result["position"]
        if p <= 3 and not result["issues"]:
            path = f"answers/p{p:03d}.json"
            old, new = (decode((root / path).read_bytes()) for root in (folder, dest))
            result["same_structure"] = structural(old) == structural(new)
    save_new(dest / "comparison.json", results)


def diagnostics(run):
    """Report only lengths and structural comparisons, including a withheld reply."""
    folder, dest = run / "geometry/passes/layout/answers", run / "bounded-layout"
    results = []
    for path in (dest / "requests").glob("*.json"):
        obj = decode(path.read_bytes())["answer"]
        p = obj["page"]
        old = folder / f"p{p:03d}.json"
        results.append(dict(position=p, max_reason=max([len(r["seen"]) for r in obj["rows"] + obj["marks"]] or [0]),
                            retained=structural(obj) == structural(decode(old.read_bytes())) if old.exists() else None))
    print(json.dumps(sorted(results, key=lambda x: x["position"]), indent=2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    (diagnostics if args.inspect else trial)(args.out)
