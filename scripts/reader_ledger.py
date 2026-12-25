"""Private, append-only attribution for manuscript outputs from any reader.

One identity per run, one immutable receipt per page, batch or other unit.
Only file names relative to the private root and hashes enter a receipt.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile


def token(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", value):
        raise ValueError("Invalid run or unit ID")
    return value


def digest(path):
    with path.open("rb") as stream:
        return sha256_stream(stream)


def sha256_stream(stream):
    h = sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def checked(root, name):
    """Check even intermediate directories, including broken links."""
    name = Path(name)
    if name.is_absolute() or ".." in name.parts or not name.parts:
        raise ValueError("Expected a relative path under the private root")
    path = root
    for part in name.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Linked paths are not accepted")
    return path


def publish(path, body):
    """Same record on restart is OK. A changed record needs a new ID."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    data = dict(body, registered_utc=datetime.now(timezone.utc).isoformat())
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            try:
                f.write(json.dumps(data, sort_keys=True, allow_nan=False, indent=2).encode() + b"\n")
                f.flush()
                os.fsync(f.fileno())
                try:
                    os.link(tmp, path)
                except FileExistsError:
                    pass
            finally:
                tmp.unlink(missing_ok=True)
    old = json.loads(path.read_bytes())
    old.pop("registered_utc")
    if old != body:
        raise ValueError(f"Conflicting provenance in {path.name}. Use a fresh ID")
    return digest(path)


def receipt(run, unit):
    return Path(token(run)) / "units" / (token(unit) + ".json")


def record(root, ledger, identity, unit, inputs, outputs, parents=()):
    """identity is deliberately supplied, never inferred from environment or directory."""
    if not all(isinstance(identity.get(k), str) and identity[k].strip()
               for k in ("run", "model", "pipeline", "revision")):
        raise ValueError("Require run, model, pipeline and revision")
    run = token(identity["run"])
    target = checked(ledger, receipt(run, unit))
    source = checked(ledger, Path(run) / "reader.json")
    def files(names):
        rows = {Path(n).as_posix(): digest(checked(root, n)) for n in names}
        if not rows or len(rows) != len(names):
            raise ValueError("Expected distinct nonempty filesets")
        return rows
    ins, outs = files(inputs), files(outputs)
    if ins.keys() & outs.keys():
        raise ValueError("Inputs and outputs overlap")
    links = {}
    for pair in parents:
        parent, key = pair.split("/")
        if (parent, key) == (run, unit):
            raise ValueError("A unit cannot be its own parent")
        links[pair] = digest(checked(ledger, receipt(parent, key)))
    reader_hash = publish(source, {"format": 1, "identity": identity})
    return publish(target, dict(format=1, run=run, unit=unit, reader_sha256=reader_hash,
                                parents=links, inputs=ins, outputs=outs))


def verify(root, ledger, run, unit):
    """Rehash named bytes, reader and immediate parent receipts without writing."""
    data = json.loads(checked(ledger, receipt(run, unit)).read_bytes())
    reader = checked(ledger, Path(run) / "reader.json")
    if (data["format"], data["run"], data["unit"], data["reader_sha256"]) != (1, run, unit, digest(reader)):
        raise ValueError("Reader or receipt changed")
    for pair, expected in data["parents"].items():
        if digest(checked(ledger, receipt(*pair.split("/")))) != expected:
            raise ValueError("Parent receipt changed")
    for role in ("inputs", "outputs"):
        for name, expected in data[role].items():
            if digest(checked(root, name)) != expected:
                raise ValueError(f"{run}/{unit} changed {role}")
    return len(data["outputs"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    sub = parser.add_subparsers(dest="action", required=True)
    create = sub.add_parser("record")
    create.add_argument("identity", type=Path, help="private run identity JSON")
    create.add_argument("unit")
    create.add_argument("--input", action="append", required=True)
    create.add_argument("--output", action="append", required=True)
    create.add_argument("--parent", action="append", default=[], help="run/unit")
    sub.add_parser("verify")
    find = sub.add_parser("find")
    find.add_argument("output", help="relative path or SHA-256")
    a = parser.parse_args()
    if a.action == "record":
        print(record(a.root, a.ledger, json.loads(a.identity.read_bytes()), a.unit,
                     a.input, a.output, a.parent))
        return
    total = units = 0
    for path in sorted(a.ledger.glob("*/units/*.json")):
        run, _, name = path.relative_to(a.ledger).parts
        if a.action == "verify":
            total += verify(a.root, a.ledger, run, path.stem)
            units += 1
        else:
            outs = json.loads(checked(a.ledger, receipt(run, path.stem)).read_bytes())["outputs"]
            if a.output in outs or a.output in outs.values():
                identity = json.loads(checked(a.ledger, Path(run) / "reader.json").read_bytes())["identity"]
                print(json.dumps(dict(unit=path.stem, identity=identity), sort_keys=True))
                units += 1
    if not units:
        raise SystemExit("No matching receipts")
    if a.action == "verify":
        print(f"Verified {units} units, {total} output files")


if __name__ == "__main__":
    main()
