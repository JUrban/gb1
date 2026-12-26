"""Check 224 request correspondences and stage only the new Qwen targets, separate from keys."""
from argparse import ArgumentParser
import json
from pathlib import Path

import h19_read
import h20_read
from h19_images import check
from h19_packet import order as order_a
from h20_packet import order as order_b
from h25_packet import digest, order, read, require, resources
from h25_score import truth


def stage(folder):
    pairs, labels = resources(), truth()
    changed = {path for path, (_, _, k) in labels.items() if k != "positive"}
    folder.mkdir(mode=0o700)
    def store(raw):
        key = digest(raw)
        file = folder/(key+".png")
        if not file.exists():
            file.write_bytes(raw)
        require(file.read_bytes() == raw, "Image mismatch")
        return key
    items = {}
    for i, path in enumerate(order(changed), 1):
        whole, target, refs = [read(path.replace("/items/", "/"+part+"/")) for part in ("items","target","gallery")]
        reverse = check(whole, target, refs)
        items[f"{i:03d}"] = dict(words=list(pairs[path]), target=store(target),
                                  forward=store(refs), reverse=store(reverse))
    raw = (json.dumps(items, ensure_ascii=False, sort_keys=True)+"\n").encode()
    (folder/"questions.json").write_bytes(raw)
    return digest(raw), labels


def lookup(labels, a, b):
    old = set(record[0] for record in labels.values())
    require(old <= set(a) | set(b) and not set(a) & set(b), "Unmatched earlier location")
    addresses = {}
    for panel, keys in (("h19", order_a(a)), ("h20", order_b(b))):
        for i, name in enumerate(keys, 1):
            addresses[name] = panel, f"{i:03}"
    return {path: addresses[prior] for path, (prior, _, _) in labels.items()}


def same_prompt(before, after, *, new_target):
    require(set(before) == set(after) and all(before[k] == after[k] for k in before if k not in ("tag", "images")),
            "Different prompt")
    require(len(before["images"]) == len(after["images"]) and before["images"][0] == after["images"][0],
            "Different gallery")
    require((before["images"] != after["images"]) == new_target, "Target substitution mismatch")


def audit(first, later, folder):
    from h19_packet import resources as sources_a
    from h20_packet import resources as sources_b
    key, labels = stage(folder)
    link = lookup(labels, sources_a(), sources_b())
    jobs = {"h19": dict(h19_read.cases(first)),
            "h20": dict(h19_read.cases(later, expected=h20_read.PACKET, count=81))}
    new = dict(h19_read.cases(folder, expected=key, count=32))
    ask = h19_read.Ask(h19_read.Client(True), None)
    copied = altered = 0
    inputs = resources()
    changed = order(k for k in labels if labels[k][-1] != "positive")
    for path in order(labels):
        full, target, gallery = [read(path.replace("/items/", "/"+part+"/")) for part in ("items","target","gallery")]
        reverse = check(full, target, gallery)
        panel, number = link[path]
        positive = labels[path][-1] == "positive"
        for side, refs in (("forward", gallery), ("reverse", reverse)):
            words = inputs[path] if side == "forward" else inputs[path][::-1]
            prompt = h19_read.TASK+f"\nA = {words[0]}\nB = {words[1]}"
            for arm in ("target", "gallery"):
                before = jobs[panel][f"{arm}/{side}/{number}"]
                shown = [refs, target] if arm == "target" else [refs]
                after = dict(before, prompt=prompt, images=shown)
                change = arm == "target" and not positive
                same_prompt(before, after, new_target=change)
                if positive:
                    require(ask.body(**before) == ask.body(**after), "Different positive body")
                else:
                    idx = changed.index(path)+1
                    require(ask.body(**new[f"{arm}/{side}/{idx:03}"]) == ask.body(**after), "Changed question")
                altered += change
                copied += not change
    require((copied, altered) == (160,64), "Expected assignments")
    print("New packet digest", key)
    print("Reused", copied, "new", altered, "images", len(list(folder.glob("*.png"))))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("first", "later", "folder"):
        p.add_argument("--"+name, type=Path, required=True)
    audit(**vars(p.parse_args()))
