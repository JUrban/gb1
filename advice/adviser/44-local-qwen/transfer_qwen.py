"""Private, restartable transfer of the local text reader to sealed A1c pages."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import time

from transfer import ROOT, bind, decode, load, order, require, sha
from qwen_local import ALIAS, PORT, Ask, Server, encoded, save_new
from qwen_text import checked, text_groups
from correct import page_file

BUDGET = 2048
INTRO = """The pages are lecture notes on mathematical logic (Göttingen, winter 1929/30: propositional and predicate
calculus, axiomatics, consistency, the decision problem, with references to the literature), written in German
in Gabelsberger shorthand."""
NEUTRAL = "The pages are handwritten German lecture notes in Gabelsberger shorthand."


def template():
    text = (ROOT / "config/corrector.md").read_text(encoding="utf-8")
    require(text.count(INTRO) == 1, "unexpected text prompt")
    text = text.replace(INTRO, NEUTRAL)
    require(not any(y in text for y in ("1927", "1929", "1934")), "dated prompt")
    return text


def groups(key, page):
    """Check the projection before passing any field into the reader."""
    require(set(page) == {"page", "lines"} and page["page"] == key, "wrong page")
    ids = []
    for r in page["lines"]:
        require(set(r) == {"line", "lm_text", "greedy", "nbest"} and
                type(r["line"]) is int and r["line"] >= 0 and
                len(r["nbest"]) <= 20 and all(set(b) == {"text"} for b in r["nbest"]),
                "unexpected projection")
        alternatives = [b["text"] for b in r["nbest"]]
        require(r["lm_text"] == (alternatives[0] if alternatives else "") and
                all(isinstance(s, str) and s.isprintable()
                    for s in [r["lm_text"], r["greedy"], *alternatives]), "invalid reading")
        ids.append(r["line"])
    require(ids and ids == sorted(set(ids)), "row order")
    p = int(key[1:])
    text, _, known = page_file(dict(blind=True, lines=page["lines"]), p, known=False, n_alts=8)
    require(known == 0, "unexpected reference")
    for target, req in text_groups(text, template(), p, "page"):
        req["tag"] = req["tag"].replace(f"p{p:03d}", key)
        yield target, req


class Cutoff(Exception):
    pass


class Invalid(Exception):
    pass


class Client(Server):
    def __init__(self, replay=False, timeout=600):
        require(type(timeout) is int and timeout > 0, "positive transport timeout required")
        super().__init__(PORT, ALIAS, timeout=timeout, reasoning_budget=BUDGET)
        self.replay = replay

    def request(self, route, body=None):
        if self.replay:
            raise FileNotFoundError("missing request in offline replay")
        result = super().request(route, body)
        if route == "/v1/chat/completions":
            if len(result["choices"]) != 1:
                raise Invalid
            reason = result["choices"][0]["finish_reason"]
            if reason == "length":
                raise Cutoff
            if reason != "stop":
                raise Invalid
            try:
                payload = decode(result["choices"][0]["message"]["content"])
            except (KeyError, TypeError, ValueError):
                raise Invalid from None
            if not isinstance(payload, dict):
                raise Invalid
        return result


def decide(folder, server, target, request, *, recorded=False):
    """Keep local failures separate from usable answers and from cache integrity errors."""
    key = sha(encoded(request))
    marker = folder / "decisions" / (key + ".json")
    prior = None
    if marker.exists():
        prior = load(marker)
        require(isinstance(prior, dict), "damaged decision")
    if (server.replay or recorded) and prior is None:
        raise FileNotFoundError("missing group decision")
    if prior is not None:
        require(prior["group"] == key and prior["targets"] == list(target)
                and prior["status"] in ("read", "length", "invalid", "validation")
                and type(prior["retry"]) is bool, "damaged decision")
        if prior["status"] in ("length", "invalid"):
            require(prior["call"] is None and (prior["status"] != "length" or prior["retry"]),
                    "missing failure marker")
            return {}, prior
    ask = Ask(server, folder / "requests", cache_only=prior is not None)
    retry = prior["retry"] if prior else False
    changes = {}
    while True:
        params = dict(request, max_tokens=4096) if retry else request
        cached = None
        try:
            reply = ask(**params)
        except Cutoff:
            if not retry:
                retry = True
                continue
            status = "length"
        except Invalid:
            status = "invalid"
        else:
            call, = ask.calls
            path = folder / "requests" / (call["sha256"] + ".json")
            require(call["model"] == ALIAS and call["images"] == 0, "wrong local reader")
            cached = dict(sha256=call["sha256"], record=sha(path.read_bytes()))
            try:
                changes = checked(reply, target, preserve_spacing=True)
                status = "read"
            except ValueError:
                status = "validation"
        break
    decision = dict(group=key, targets=list(target), retry=retry, status=status, call=cached)
    if prior is None:
        save_new(marker, decision)
    else:
        require(prior == decision, "changed group decision")
    return changes, decision


def process(key, raw, expected, folder, server):
    require(sha(raw) == expected, "changed optical projection")
    page = decode(raw)
    changes, decisions, status = {}, [], {}
    # All decisions precede the first layer write. Missing layers alone
    # can be reconstructed from them until the run is sealed.
    recorded = any((folder / layer / (key + ".json")).exists()
                   for layer in ("calls", "strict", "best"))
    for target, request in groups(key, page):
        edits, info = decide(folder, server, target, request, recorded=recorded)
        require(not status.keys() & target.keys(), "repeated group")
        status.update(dict.fromkeys(target, info["status"]))
        changes.update(edits)
        decisions.append(info)
    record = dict(page=key, parent=expected, groups=decisions, changes=changes)
    outputs = {"calls": record}
    for layer in ("strict", "best"):
        rows = []
        for r in page["lines"]:
            rid = f'{r["line"]:02d}'
            text = changes[rid][layer] if rid in changes else r["lm_text"]
            rows.append(dict(line=r["line"], text=text, status=status.get(rid, "context")))
        outputs[layer] = dict(page=key, layer=layer, parent=expected, lines=rows)
    digests = {}
    for name, result in outputs.items():
        dest = folder / name / (key + ".json")
        if server.replay:
            require(load(dest) == result, "changed saved layer")
        else:
            bind(dest, result)
        digests[name] = sha(dest.read_bytes())
    print("Page", key, len(page["lines"]), "lines,", len(decisions), "groups,",
          sum(s != "read" for s in status.values()), "fallback rows", flush=True)
    return digests


def run(source, digest, out, mode, timeout=600):
    start = time.monotonic()
    seal = (source / "sealed.json").read_bytes()
    require(sha(seal) == digest, "wrong optical seal")
    expected = decode(seal)
    require(list(expected) == order(), "page inventory mismatch")
    def optical(k):
        return (source / "readings" / (k + ".json")).read_bytes()
    pages = {k: optical(k) for k in order()}
    total = targets = calls = 0
    for k, raw in pages.items():
        require(sha(raw) == expected[k], "optical projection changed")
        page = decode(raw)
        total += len(page["lines"])
        for target, _ in groups(k, page):
            targets += len(target)
            calls += 1
    require(total == 5018, "wrong row inventory")
    print("Validated", total, "rows,", targets, "targets,", calls, "requests", flush=True)
    if mode == "plan":
        return
    server = Client(mode == "replay" or (out / "sealed.json").exists(), timeout=timeout)
    settings = dict(model=ALIAS, input_sha256=digest, prompt=sha(template().encode()),
                    budget=BUDGET, spacing=True, context="page", n_alts=8,
                    targets=targets, calls=calls, batch=5)
    if server.replay:
        require(load(out / "inputs.json") == settings, "reader settings mismatch")
    else:
        server.check()
        bind(out / "inputs.json", settings)
    def one(k):
        return process(k, pages[k], expected[k], out / k[0], server)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip(order(), pool.map(one, order()), strict=True))
    if server.replay:
        require(load(out / "sealed.json") == results, "changed reader output")
    else:
        bind(out / "sealed.json", results)
    print("Complete", mode, len(results), "pages in", round(time.monotonic()-start, 1), "s")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "read", "replay"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--digest", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=600,
                        help="loopback socket timeout in seconds, unrelated to generation limits")
    a = parser.parse_args()
    run(a.source, a.digest, a.out, a.mode, timeout=a.timeout)
