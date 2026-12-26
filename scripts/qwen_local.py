"""Run an already prepared layout, text or look pass against a loopback llama-server."""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import hashlib
import http.client
import json
import os
import re
import uuid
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

    def __init__(self, server, cache, *, cache_only=False):
        self.server = server
        self.cache = cache
        self.cache_only = cache_only
        self.calls = []

    def body(self, *, system, prompt, images, schema, max_tokens, tag):
        """Format without inference, for context checks and offline request verification."""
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
        return encoded(request)

    def text_size(self, **request):
        """Use the server's own chat template and tokenizer. No generation or cache access."""
        if request["images"]:
            raise ValueError("Text sizing cannot count visual tokens")
        body = self.body(**request)
        prompt = self.server.request("/apply-template", body)["prompt"]
        if not isinstance(prompt, str) or not prompt:
            raise ValueError("Local server returned an invalid chat template")
        content = encoded(dict(content=prompt, add_special=True, parse_special=True))
        tokens = self.server.request("/tokenize", content)["tokens"]
        if not isinstance(tokens, list) or not tokens or any(type(i) is not int for i in tokens):
            raise ValueError("Local server returned invalid token IDs")
        return hashlib.sha256(body).hexdigest(), len(tokens), decode(body)["max_tokens"]

    def image_size(self, **request):
        """Count the complete body with llama-server's multimodal chat tokenizer."""
        if not request["images"]:
            raise ValueError("Image sizing requires prepared views")
        body = self.body(**request)
        data = self.server.request("/v1/chat/completions/input_tokens", body)
        n = data.get("input_tokens") if isinstance(data, dict) else None
        if type(n) is not int or n <= 0:
            raise ValueError("Local server returned an invalid image prompt length")
        return hashlib.sha256(body).hexdigest(), n, decode(body)["max_tokens"]

    def __call__(self, *, system, prompt, images, schema, max_tokens, tag):
        body = self.body(system=system, prompt=prompt, images=images, schema=schema,
                         max_tokens=max_tokens, tag=tag)
        digest = hashlib.sha256(body).hexdigest()
        path = self.cache / (digest + ".json")
        if path.exists():
            record = decode(path.read_bytes())
            if (record.get("sha256") != digest or record.get("model") != self.server.model or
                    type(record.get("images")) is not int or record["images"] != len(images)):
                raise ValueError("Stale local response")
        else:
            if self.cache_only:
                raise FileNotFoundError(f"{tag}: no matching cached request for a recorded page")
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


LOOK_OPTIONS = ("original_strips", "checks_first", "whole_page")


def _look_options(stage, options):
    """Keep inactive options out of historical reader identities."""
    if options is None:
        return {}
    if (not isinstance(options, dict) or options.keys() - set(LOOK_OPTIONS)
            or any(type(v) is not bool for v in options.values())):
        raise ValueError("Invalid look options")
    enabled = {k: True for k in LOOK_OPTIONS if options.get(k)}
    if enabled and stage != "look":
        raise ValueError("Original strips, checks first and whole page apply only to look passes")
    return enabled


def bind_reader(folder, stage, server, context, preserve_spacing, profile, look_options=None):
    """Pin new passes before inference. Old caches remain verifiable without relabelling."""
    path = folder / "local/reader.json"
    offline = isinstance(server, VerifyCache)
    if profile is not None:
        required = ("run", "model", "alias", "weights_sha256")
        if not isinstance(profile, dict) or not all(isinstance(profile.get(k), str) and profile[k] for k in required):
            raise ValueError("Reader profile needs a run, model, alias and weights_sha256")
        if profile["alias"] != server.model:
            raise ValueError("Reader profile does not match server alias")
        for key in ("weights_sha256", "projector_sha256"):
            if key == "weights_sha256" or stage != "text" or key in profile:
                if not re.fullmatch("[0-9a-f]{64}", str(profile.get(key, ""))):
                    raise ValueError(f"Missing or invalid {key}")
        allowed = {*required, "projector_sha256", "model_revision", "engine", "quantization", "projector"}
        if profile.keys() - allowed or not all(isinstance(v, str) for v in profile.values()):
            raise ValueError("Unexpected reader profile fields")
    if not path.exists():
        if offline or any((folder / "local" / sub).is_dir() and any((folder / "local" / sub).glob("*.json"))
                          for sub in ("requests", "pages")):
            if look_options:
                raise ValueError("Cannot assign new look options to an unbound cache")
            if profile is not None:
                raise ValueError("Cannot assign a profile to an existing or unbound cache")
            return None
    options = dict(alias=server.model, stage=stage, context=context, preserve_spacing=preserve_spacing,
                   seed=4441, temperature=0.0, reasoning_budget=getattr(server, "reasoning_budget", 0))
    options.update(_look_options(stage, look_options))
    code = {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
            for name in ("qwen_local.py", f"qwen_{stage}.py")}
    if not path.exists():
        binding = dict(format=1, id=uuid.uuid4().hex, options=options, code=code, profile=profile)
        try:
            save_new(path, binding)
        except FileExistsError:
            pass
    raw = path.read_bytes()
    binding = decode(raw)
    if binding["format"] != 1 or binding["options"] != options:
        if offline:
            raise FileNotFoundError("Pass settings do not match the recorded run")
        raise ValueError("Reader settings changed, use a fresh pass folder")
    if (not offline or profile is not None) and binding["profile"] != profile:
        raise ValueError("Reader profile changed or missing, use the original profile or a fresh pass folder")
    if not offline and binding["code"] != code:
        raise ValueError("Reader code changed, use a fresh pass folder")
    return hashlib.sha256(raw).hexdigest()


def read_one(folder, stage, page, server, context, preserve_spacing=False, reader_sha256=None, look_options=None):
    fn = f"p{page:03d}.json"
    out = folder / "answers" / fn
    stats = folder / "local" / "pages" / fn
    if isinstance(server, VerifyCache) and not (stats.is_file() and out.is_file()):
        raise FileNotFoundError(f"Cannot verify incomplete local page {fn}")
    if out.exists() and not stats.is_file():
        raise FileExistsError(f"Existing answer has no local provenance: {out}")
    # Once the page receipt exists, a miss means the inputs changed or the cache
    # is incomplete. Never regenerate evidence for a recorded decision.
    ask = Ask(server, folder / "local" / "requests", cache_only=stats.is_file())
    if stage == "text":
        import qwen_text
        answer = qwen_text.read_page(folder, page, ask, context, preserve_spacing)
    elif stage == "layout":
        import qwen_layout
        answer = qwen_layout.read_page(folder, page, ask)
    elif stage == "look":
        import qwen_look
        answer = qwen_look.read_page(folder, page, ask, **(look_options or {}))
    else:
        raise ValueError("Unknown reader")
    record = dict(stage=stage, page=page, model=server.model, calls=ask.calls,
                  answer_sha256=hashlib.sha256(encoded(answer)).hexdigest())
    if reader_sha256 is not None:
        record["reader_sha256"] = reader_sha256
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


def selected_pages(folder, pages):
    available = {int(f.stem[1:]) for f in (folder / "pages").glob("p[0-9][0-9][0-9].txt")}
    if pages is None:
        pages = sorted(available)
    if not pages or len(set(pages)) != len(pages) or not set(pages) <= available:
        raise ValueError(f"Missing, empty or duplicate page selection in {folder}")
    return pages


def planned_requests(stage, folder, pages, context, look_options=None):
    """Reuse the inference builders. Keep at most one page of images in memory."""
    if stage == "text":
        from qwen_text import text_groups
        instructions = (folder / "INSTRUCTIONS.md").read_text(encoding="utf-8")
        for p in pages:
            text = (folder / "pages" / f"p{p:03d}.txt").read_text(encoding="utf-8")
            yield from text_groups(text, instructions, p, context)
    elif stage == "look":
        from qwen_look import look_groups
        for p in pages:
            yield from look_groups(folder, p, **(look_options or {}))
    elif stage == "layout":
        from qwen_layout import layout_request
        for p in pages:
            yield layout_request(folder, p)
    else:
        raise ValueError("Unknown reader")


def check_context(stage, folder, server, pages=None, context="page", *, look_options=None):
    """Count all planned requests including the generation reserve, without inference."""
    if stage != "text" and context != "page":
        raise ValueError("Group context applies only to text passes")
    look_options = _look_options(stage, look_options)
    pages = selected_pages(folder, pages)
    server.check()
    window = server.request("/props")["default_generation_settings"]["n_ctx"]
    if type(window) is not int or window <= 0:
        raise ValueError("Local server did not report a positive per-slot context")
    reader = Ask(server, None)
    size = reader.text_size if stage == "text" else reader.image_size
    longest = total = calls = nrows = required = images = 0
    overflow = []
    for targets, req in planned_requests(stage, folder, pages, context, look_options):
        _, n, limit = size(**req)
        nrows += len(targets)
        images += len(req["images"])
        calls += 1
        total += n
        longest = max(longest, n)
        required = max(required, n + limit)
        if n + limit > window:
            overflow.append(req["tag"])
    report = dict(pages=len(pages), target_rows=nrows, requests=calls, prompt_tokens=total,
                  longest_prompt=longest, context_per_slot=window, required=required,
                  minimum_spare=window-required, oversized_requests=overflow)
    if stage != "text":
        report["images"] = images
    return report


def check_text_context(folder, server, pages=None, context="page"):
    return check_context("text", folder, server, pages, context)


def run(stage, folder, server, pages=None, context="page", jobs=1, preserve_spacing=False, profile=None,
        *, look_options=None):
    if jobs < 1 or jobs > 8:
        raise ValueError("Use one to eight simultaneous pages")
    if stage != "text" and (context != "page" or preserve_spacing):
        raise ValueError("Context and formula spacing apply only to text passes")
    look_options = _look_options(stage, look_options)
    pages = selected_pages(folder, pages)
    server.check()
    binding = bind_reader(folder, stage, server, context, preserve_spacing, profile, look_options)
    start = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(lambda p: read_one(folder, stage, p, server, context, preserve_spacing,
                                                   binding, look_options), pages))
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
    parser.add_argument("--original-strips", action="store_true", help="send prepared row JPEGs unchanged (look only)")
    parser.add_argument("--checks-first", action="store_true", help="request evidence before final wording (look only)")
    parser.add_argument("--whole-page", action="store_true", help="supply the current page reading for context (look only)")
    parser.add_argument("--preserve-formula-spacing", action="store_true",
                        help="text only: keep detached punctuation after formula markers")
    parser.add_argument("--reasoning-budget", type=int, default=0, help="optional extra inference tokens per request (default off)")
    check = parser.add_mutually_exclusive_group()
    check.add_argument("--verify-cache", action="store_true",
                       help="offline check of completed local answers against inputs and cache, no writes")
    check.add_argument("--check-context", action="store_true",
                       help="count prompt and output budgets on the server without generation")
    parser.add_argument("--timeout", type=int, default=600, help="loopback socket timeout in seconds (default 600)")
    parser.add_argument("--port", type=int, default=PORT, help="llama-server on 127.0.0.1 only")
    parser.add_argument("--reader-profile", type=Path, help="private run identity JSON with verified model hashes")
    parser.add_argument("--alias", default=ALIAS, help="expected llama-server model name")


def main(a):
    pages = [int(p) for p in a.pages.split(",")] if a.pages is not None else None
    look_options = {k: getattr(a, k, False) for k in LOOK_OPTIONS}
    client = VerifyCache if a.verify_cache else Server
    if a.timeout <= 0:
        raise ValueError("Expected a positive socket timeout")
    server = client(a.port, a.alias, timeout=a.timeout, reasoning_budget=a.reasoning_budget)
    if a.check_context:
        if a.step != "text" and a.preserve_formula_spacing:
            raise ValueError("Formula spacing applies only to text passes")
        report = check_context(a.step, a.out / "passes" / a.step, server, pages, a.context,
                               look_options=look_options)
        print(json.dumps(report, indent=2))
        if report["oversized_requests"]:
            raise SystemExit("Some requests exceed the active context window")
        return
    profile = decode(a.reader_profile.read_bytes()) if a.reader_profile else None
    run(a.step, a.out / "passes" / a.step, server, pages, a.context, a.jobs, a.preserve_formula_spacing, profile,
        look_options=look_options)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    main(parser.parse_args())
