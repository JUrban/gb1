"""Run an already prepared layout, text or look pass against a loopback llama-server."""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import hashlib
import http.client
import json
import os
from pathlib import Path
import tempfile
import time

ALIAS = "gb1-qwen4-q5"
PORT = 18765


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encoded(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def save_new(path, obj):
    """Exclusive publication, including under interruption or concurrent runs."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(encoded(obj) + b"\n")
            f.flush()
            os.link(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def image_part(image):
    data = image if isinstance(image, bytes) else Path(image).read_bytes()
    if data.startswith(b"\xff\xd8\xff"):
        kind = "jpeg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        kind = "png"
    else:
        raise ValueError("Expected JPEG or PNG")
    uri = f"data:image/{kind};base64," + base64.b64encode(data).decode("ascii")
    return {"type": "image_url", "image_url": {"url": uri}}


class Server:
    """No credentials, redirects, proxy lookup, remote URLs, tools or file access by the model."""

    def __init__(self, port, model, timeout=600, reasoning_budget=0):
        if type(reasoning_budget) is not int or not 0 <= reasoning_budget <= 4096:
            raise ValueError("Expected a reasoning budget from 0 to 4096")
        self.reasoning_budget = reasoning_budget
        self.port = port
        self.model = model
        self.timeout = timeout

    def request(self, route, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        try:
            conn.request("GET" if body is None else "POST", route, body, {"Content-Type": "application/json"})
            response = conn.getresponse()
            raw = response.read(8 * 1024 * 1024)
            if response.status != 200:
                # Server errors can echo the complete prompt. Never print them.
                raise RuntimeError(f"Local server {route} returned HTTP {response.status}")
            return decode(raw)
        finally:
            conn.close()

    def check(self):
        names = {m["id"] for m in self.request("/v1/models")["data"]}
        if self.model not in names:
            raise ValueError(f"Expected local model alias {self.model}")


class VerifyCache(Server):
    """Recreate completed pages in memory without a server or any cache writes."""

    def check(self):
        pass

    def request(self, route, body=None):
        raise FileNotFoundError("No matching cached request for this input and configuration")


class Ask:
    """One reader page. Reuse exactly matching completed requests after an interruption."""

    def __init__(self, server, cache):
        self.server = server
        self.cache = cache
        self.calls = []

    def __call__(self, *, system, prompt, images, schema, max_tokens, tag):
        content = [image_part(img) for img in images] + [{"type": "text", "text": prompt}]
        request = {
            "model": self.server.model, "temperature": 0.0, "seed": 4441,
            "max_tokens": max_tokens, "stream": False, "cache_prompt": True,
            "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": content}],
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "reading", "strict": True, "schema": schema}},
        }
        budget = getattr(self.server, "reasoning_budget", 0)
        if budget:
            request.update(reasoning_effort="low", reasoning_budget_tokens=budget,
                           chat_template_kwargs={"enable_thinking": True},
                           max_tokens=max_tokens + budget)
        body = encoded(request)
        digest = hashlib.sha256(body).hexdigest()
        path = self.cache / (digest + ".json")
        if path.exists():
            record = decode(path.read_bytes())
            if record["sha256"] != digest:
                raise ValueError("Stale local response")
        else:
            start = time.monotonic()
            result = self.server.request("/v1/chat/completions", body)
            if len(result["choices"]) != 1 or result["choices"][0]["finish_reason"] != "stop":
                raise ValueError(f"{tag}: truncated or missing reply")
            choice = result["choices"][0]
            answer = decode(choice["message"]["content"])
            if not isinstance(answer, dict):
                raise ValueError(f"{tag}: expected an object")
            record = dict(sha256=digest, model=self.server.model, images=len(images),
                          seconds=round(time.monotonic() - start, 3), usage=result.get("usage", {}),
                          timings=result.get("timings", {}), answer=answer)
            save_new(path, record)
        self.calls.append({"tag": tag, **{k: v for k, v in record.items() if k != "answer"}})
        print(f"{tag}: {record['seconds']} s, {record['usage'].get('completion_tokens', '?')} output tokens", flush=True)
        return record["answer"]


def read_one(folder, stage, page, server, context, preserve_spacing=False):
    fn = f"p{page:03d}.json"
    out = folder / "answers" / fn
    stats = folder / "local" / "pages" / fn
    if isinstance(server, VerifyCache) and not (stats.is_file() and out.is_file()):
        raise FileNotFoundError(f"Cannot verify incomplete local page {fn}")
    if out.exists() and not stats.is_file():
        raise FileExistsError(f"Existing answer has no local provenance: {out}")
    ask = Ask(server, folder / "local" / "requests")
    if stage == "text":
        import qwen_text
        answer = qwen_text.read_page(folder, page, ask, context, preserve_spacing)
    elif stage == "layout":
        import qwen_layout
        answer = qwen_layout.read_page(folder, page, ask)
    elif stage == "look":
        import qwen_look
        answer = qwen_look.read_page(folder, page, ask)
    else:
        raise ValueError("Unknown reader")
    record = dict(stage=stage, page=page, model=server.model, calls=ask.calls,
                  answer_sha256=hashlib.sha256(encoded(answer)).hexdigest())
    # A previous page is reusable only after re-creating its requests and matching its answer.
    for path, obj in ((stats, record), (out, answer)):
        if path.exists():
            if decode(path.read_bytes()) != obj:
                raise ValueError(f"{path}: inputs or answers changed, use a fresh pass folder")
        else:
            if isinstance(server, VerifyCache):
                raise FileNotFoundError(f"Missing verification file {path}")
            save_new(path, obj)
    return record


def run(stage, folder, server, pages=None, context="page", jobs=1, preserve_spacing=False):
    if jobs < 1 or jobs > 8:
        raise ValueError("Use one to eight simultaneous pages")
    if stage != "text" and (context != "page" or preserve_spacing):
        raise ValueError("Context and formula spacing apply only to text passes")
    available = {int(f.stem[1:]) for f in (folder / "pages").glob("p[0-9][0-9][0-9].txt")}
    if pages is None:
        pages = sorted(available)
    if not pages or len(set(pages)) != len(pages) or not set(pages) <= available:
        raise ValueError(f"Missing, empty or duplicate page selection in {folder}")
    server.check()
    start = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(lambda p: read_one(folder, stage, p, server, context, preserve_spacing), pages))
    calls = [c for result in results for c in result["calls"]]
    if isinstance(server, VerifyCache):
        print(f"Verified {stage}: {len(results)} completed pages, {len(calls)} cached requests offline")
        return results
    print(f"{stage}: {len(results)} pages, {len(calls)} requests including cached, "
          f"{time.monotonic()-start:.1f} s wall time. Answers in {folder}/answers")
    return results


def arguments(parser):
    parser.add_argument("step", choices=("layout", "text", "look"))
    parser.add_argument("--out", type=Path, required=True, help="pipeline run with a prepared passes/STEP folder")
    parser.add_argument("--pages", help="comma-separated prepared page numbers (default all)")
    parser.add_argument("--context", choices=("page", "group"), default="page", help="group is the text ablation")
    parser.add_argument("--jobs", type=int, default=1, help="concurrent pages, match server slots")
    parser.add_argument("--preserve-formula-spacing", action="store_true",
                        help="text only: keep detached punctuation after formula markers")
    parser.add_argument("--reasoning-budget", type=int, default=0, help="optional extra inference tokens per request (default off)")
    parser.add_argument("--verify-cache", action="store_true",
                        help="offline check of completed local answers against inputs and cache, no writes")
    parser.add_argument("--port", type=int, default=PORT, help="llama-server on 127.0.0.1 only")
    parser.add_argument("--alias", default=ALIAS, help="expected llama-server model name")


def main(a):
    pages = [int(p) for p in a.pages.split(",")] if a.pages is not None else None
    client = VerifyCache if a.verify_cache else Server
    server = client(a.port, a.alias, reasoning_budget=a.reasoning_budget)
    run(a.step, a.out / "passes" / a.step, server, pages, a.context, a.jobs, a.preserve_formula_spacing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    main(parser.parse_args())
