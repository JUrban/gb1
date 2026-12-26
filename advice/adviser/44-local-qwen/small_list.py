"""Restrict a forward numbered choice to the first k options. No prior answers or references."""
from copy import deepcopy

from compact import lines, require


def trim(job, cap):
    require(type(cap) is int and 2 <= cap <= 9, "Invalid option cap")
    first, options, original = job
    req = deepcopy(original)
    fields = req["schema"]["properties"]
    require(list(first) == list(options) == list(fields) == req["schema"]["required"], "Unaligned targets")
    parts = req["prompt"].split("\n\n")
    reduced = {}
    for j, block in enumerate(parts):
        if not block.startswith("row "):
            continue
        key = block.split("\n", 1)[0][4:]
        if key not in options:
            continue
        require(key not in reduced, "Duplicate target")
        values = options[key]
        require(0 < len(values) <= 9 and list(values) == [str(i+1) for i in range(len(values))]
                and fields[key] == {"type": "string", "enum": list(values)} and values["1"] == first[key],
                "Not a forward choice")
        header, raw, shown = block.split("\n", 2)
        display = lines(list(values.values()), first[key])
        require(shown == "\n".join(display), "Different options on screen")
        reduced[key] = dict(list(values.items())[:cap])
        fields[key]["enum"] = list(reduced[key])
        parts[j] = "\n".join([header, raw, *display[:cap]])
    require(list(reduced) == list(options), "Missing or moved target")
    req["prompt"] = "\n\n".join(parts)
    require(cap < 9 or (req == original and options == reduced), "Failed round trip")
    return first, reduced, req
