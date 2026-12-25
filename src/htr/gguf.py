"""Private, resumable next-token scores from the local llama.cpp helper."""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def publish(path, obj):
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(json.dumps(obj, sort_keys=True, allow_nan=False).encode() + b"\n")
            f.flush()
            os.link(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def frame(pre, tail):
    a, b = pre.encode("utf-8"), tail.encode("utf-8")
    if not 0 < len(a) <= 65536 or len(b) > 65536:
        raise ValueError("Invalid byte counts for GGUF scorer")
    return f"{len(a)} {len(b)}\n".encode() + a + b


def parse(response):
    fields = response.split()
    if len(fields) < 3:
        raise ValueError("GGUF scorer returned no valid result")
    n, m = map(int, fields[:2])
    lp = list(map(float, fields[2:]))
    if (n < 1 or m != len(lp) or n+m-1 > 1024 or
            not all(math.isfinite(x) and x <= 0 for x in lp)):
        raise ValueError("Bad token probabilities or dimensions")
    return dict(prefix_tokens=n, tokens=m, logp=math.fsum(lp))


class Scorer:
    """One local model per process. Explicitly close or use a context manager."""

    def __init__(self, gguf, helper, cache, *, threads=12, layers=0, expected_sha256=None):
        self.cache = Path(cache)
        self.process = None
        self.calls = []
        self.gguf = Path(gguf).resolve(strict=True)
        self.helper = Path(helper).resolve(strict=True)
        if type(threads) is not int or not 1 <= threads <= 128 or type(layers) is not int or not 0 <= layers <= 999:
            raise ValueError("Unexpected thread count or layer count")
        sha = digest(self.gguf)
        if expected_sha256 is not None and expected_sha256 != sha:
            raise ValueError("Weight digest mismatch")
        self.identity = dict(model=self.gguf.name, weights_sha256=sha, helper_sha256=digest(self.helper),
                             threads=threads, gpu_layers=layers, protocol=1)
        reader = self.cache / "reader.json"
        if not reader.exists():
            if any((self.cache / "requests").glob("*.json")):
                raise ValueError("Unbound scoring cache")
            publish(reader, self.identity)
        if json.loads(reader.read_bytes()) != self.identity:
            raise ValueError("GGUF reader changed, use a fresh output directory")
        self.reader_sha256 = digest(reader)

    @classmethod
    def replay(cls, cache):
        """Reconstruct scores offline without weights, network, executable or writes."""
        result = cls.__new__(cls)
        result.process = None
        result.cache = Path(cache)
        reader = result.cache / "reader.json"
        result.identity = json.loads(reader.read_bytes())
        result.reader_sha256 = digest(reader)
        result.calls = []
        return result

    def _infer(self, payload):
        if not hasattr(self, "helper"):
            raise FileNotFoundError("Missing cached GGUF request")
        if self.process is None:
            args = [str(self.helper), str(self.gguf), str(self.identity["threads"]), str(self.identity["gpu_layers"])]
            self.process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                            stderr=subprocess.DEVNULL)
            ready = self.process.stdout.readline(128).split()
            if len(ready) != 2 or ready[0] != b"ready" or not ready[1].isdigit():
                raise RuntimeError("Cannot load GGUF scorer. Check the helper, model and available memory")
        self.process.stdin.write(payload)
        self.process.stdin.flush()
        return parse(self.process.stdout.readline(65536))

    def score(self, pre, tail):
        payload = frame(pre, tail)
        key = hashlib.sha256(self.reader_sha256.encode() + payload).hexdigest()
        path = self.cache / "requests" / (key + ".json")
        if not path.exists():
            publish(path, dict(request=key, **self._infer(payload)))
        row = json.loads(path.read_bytes())
        if (row["request"] != key or not 1 <= row["prefix_tokens"] <= 1024 or not 1 <= row["tokens"] <= 1024
                or not math.isfinite(row["logp"]) or row["logp"] > 0):
            raise ValueError("Invalid GGUF record")
        self.calls.append(row)
        return row["logp"]

    def logprobs(self, context, hyps):
        from htr.rescore import HEAD
        sep = " " if context and not context.endswith("\n") else ""
        return [self.score(HEAD + context, sep + h) for h in hyps]

    def close(self):
        if self.process is not None:
            p, self.process = self.process, None
            try:
                p.stdin.close()
                p.wait(timeout=30)
            except (BrokenPipeError, subprocess.TimeoutExpired):
                p.kill()
                p.wait()
            finally:
                p.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
