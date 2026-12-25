"""Preserve local reader identities when writer-order text returns to physical pages."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from scripts.qwen_local import decode, encoded


def packet(folder, stage, number):
    """Report the original receipt separately from an answer subsequently edited by hand."""
    source = folder/stage
    answer = source/"answers"/f"p{number}.json"
    sidecar = source/"local/pages"/answer.name
    if not (sidecar.is_file() and answer.is_file()):
        return None
    record = decode(sidecar.read_bytes())
    if (record["stage"], record["page"]) != (stage, int(number)):
        raise ValueError(f"Wrong local reader record for {stage} p{number}")
    digest = sha256(encoded(decode(answer.read_bytes()))).hexdigest()
    info = dict(stage=stage, packet=int(number), alias=record["model"],
                answer_sha256=digest, local_answer_sha256=record["answer_sha256"],
                matches_local_answer=digest == record["answer_sha256"])
    if "reader_sha256" in record:
        info["reader_sha256"] = record["reader_sha256"]
    return info


def local_sources(passes, pages, origins):
    """Include explicit empty submissions and only the rows actually routed across pages."""
    folder = Path(passes)
    incoming = defaultdict(lambda: defaultdict(list))
    for (physical, row), source in origins.items():
        if physical != source:
            incoming[physical][source].append(int(row))
    result = {}
    for number in pages:
        entries = []
        for stage in ("layout", "text", "look"):
            own = packet(folder, stage, number)
            if own:
                entries.append(own)
            if stage == "text":
                for src, rows in sorted(incoming[number].items()):
                    other = packet(folder, stage, src)
                    if other:
                        entries.append(dict(other, routed_rows=sorted(rows)))
        result[number] = entries
    return result
