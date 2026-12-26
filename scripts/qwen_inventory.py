"""Look up local pass origins without a server or any changes to a run."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from scripts.qwen_local import LOOK_OPTIONS, decode
from scripts.qwen_sources import packet

STAGES = ("layout", "text", "look")
PROFILE = {"run", "model", "alias", "weights_sha256", "projector_sha256", "model_revision", "engine",
           "quantization", "projector"}
SETTINGS = {"alias", "stage", "context", "preserve_spacing", "seed", "temperature", "reasoning_budget"}


def metadata(folder, stage):
    path = folder / "local/reader.json"
    if not path.is_file():
        return None
    raw = path.read_bytes()
    item = decode(raw)
    options = item["options"]
    profile = item.get("profile")
    if item["format"] != 1 or options["stage"] != stage or not isinstance(options["alias"], str):
        raise ValueError(f"{stage} has an inconsistent reader binding")
    if profile is not None:
        if (profile.get("alias") != options["alias"] or
                not all(isinstance(profile.get(k), str) and profile[k] for k in ("run", "model")) or
                not re.fullmatch("[0-9a-f]{64}", str(profile.get("weights_sha256", "")))):
            raise ValueError(f"Invalid {stage} profile")
        profile = {k: v for k, v in profile.items() if k in PROFILE and isinstance(v, str)}
    settings = {k: v for k, v in options.items() if k in SETTINGS and type(v) in (str, bool, int, float)}
    if stage == "look":
        settings.update({k: True for k in LOOK_OPTIONS if options.get(k) is True})
    return dict(reader_sha256=sha256(raw).hexdigest(), id=item["id"], settings=settings,
                code={k: item["code"][k] for k in ("qwen_local.py", f"qwen_{stage}.py")}, profile=profile)


def entries(folder):
    result = {}
    for p in sorted(folder.glob("p*.json")):
        m = re.fullmatch(r"p([0-9]{3})\.json", p.name)
        if m and p.is_file():
            result[int(m[1])] = p
    return result


def packets(passes):
    all_stages, readers = {}, {}
    for stage in STAGES:
        source = passes/stage
        binding = metadata(source, stage)
        if binding:
            readers[stage] = binding
        submitted, saved = entries(source/"answers"), entries(source/"local/pages")
        for number in sorted(submitted.keys() | saved.keys()):
            record = dict(stage=stage, packet=number)
            if number not in saved:
                record["state"] = "no_local_record"
            elif number not in submitted:
                record["state"] = "missing_answer"
            else:
                data = packet(passes, stage, f"{number:03}")
                record.update(data)
                record["state"] = "matches" if data["matches_local_answer"] else "edited"
                if "reader_sha256" not in data:
                    record["identity"] = "legacy"
                elif not binding or (data["reader_sha256"], data["alias"]) != (
                        binding["reader_sha256"], binding["settings"]["alias"]):
                    record["identity"] = "binding_mismatch"
                else:
                    record["identity"] = "profile" if binding["profile"] else "alias_only"
            all_stages[stage, number] = record
    return readers, all_stages


def applied(info, records):
    stage, number = info["stage"], info["packet"]
    if stage not in STAGES or type(number) is not int:
        raise ValueError("Invalid local origin")
    item = dict(stage=stage, packet=number)
    if "routed_rows" in info:
        rows = info["routed_rows"]
        if not isinstance(rows, list) or not all(type(r) is int and r >= 0 for r in rows):
            raise ValueError("Invalid row routing")
        item["routed_rows"] = rows
    current = records.get((stage, number))
    if not current or current["state"] not in ("edited", "matches"):
        item["link"] = "unavailable"
    elif current["identity"] == "binding_mismatch" or any(
            info.get(k) != current.get(k) for k in ("alias", "reader_sha256", "local_answer_sha256")):
        item["link"] = "different_reader_or_record"
    elif info["answer_sha256"] != current["answer_sha256"]:
        item["link"] = "changed_since_apply"
    else:
        item["link"] = "current"
    item["edited_at_apply"] = info["answer_sha256"] != info["local_answer_sha256"]
    if "reader_sha256" in info:
        item["reader_sha256"] = info["reader_sha256"]
    return item


def inventory(out):
    root = Path(out)
    if not (root/"passes").is_dir():
        raise ValueError("Expected a run containing passes/")
    readers, records = packets(root/"passes")
    corrected = []
    for path in sorted((root/"readings_corrected").glob("*.json")):
        sources = decode(path.read_bytes()).get("local_sources", [])
        if sources:
            corrected.append(dict(file=path.name, sources=[applied(s, records) for s in sources]))
    states = Counter(r["state"] for r in records.values())
    identities = Counter(r["identity"] for r in records.values() if "identity" in r)
    links = Counter(s["link"] for page in corrected for s in page["sources"])
    return dict(format=1, counts=dict(states=states, identities=identities, applied_links=links),
                readers=readers, packets=list(records.values()), corrected=corrected)
