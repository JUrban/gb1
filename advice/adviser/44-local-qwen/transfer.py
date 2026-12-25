"""Stage matched line images or prepare sealed, blind A1c transfer readings."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / sub) for sub in ("scripts", "src")]
from qwen_local import decode, save_new

MODEL = "f2_joint_a1c_p1r6z_s1"
LM = "lm_best_all_no27"
PINS = {
    MODEL + "/last.pt": "da9f1266577728fef7d2af606bbd9dae68585eddc8bbacd89cdb6ef2cd7c562a",
    MODEL + "/args.json": "bf3f49b25683f640b89ceaee8ef3f65c62fe2e5e4b6c2c608fcf49d75734d69d",
    LM + "/info.json": "59dc3957d6891b80f18cd37026f097114000812fe6168b49a83d6a445eca0ee8",
    LM + "/lexicon.json": "14a15d87d595159f4efa21412b92f22c5885ed5567b1f7d45bf34dfad6e81535",
    LM + "/lm.pkl": "e7dcd066220f94705d3d43905db2a15f75f16d5233e06503e55136ba787a0541",
}
FREQ = Path("/project/data/ext/freq/de_full.txt")  # default path in htr.decode.lexicon_words
FREQ_HASH = "a5fc13f4efaaf70fd9226d11295fd3cd4c2264852ee1fad22c0abaf64acec8dc"
DECODER_HASH = "ec1cbb8daffe44766231c91e26079ff83a6fb7b71f34a51f5eb52787e7c7cd65"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return decode(path.read_bytes())


def bind(path, value):
    if path.exists():
        require(load(path) == value, "would change a frozen record")
    else:
        save_new(path, value)


def order():
    a = [18] + [i for i in range(1, 118) if i not in (18, 48, 49, 103, 104, 105, 106, 107)]
    b = list(range(1, 64))
    return [f"{vol}{i:03d}" for k in range(len(a))
            for vol, group in (("A", a), ("B", b)) for i in group[k:k+1]]


def check_page(image, lines, expected):
    boxes = [dict(line=int(r["line"]), bbox=list(map(int, r["bbox"]))) for r in lines]
    ids = [r["line"] for r in boxes]
    require(ids and ids == sorted(set(ids)) and min(ids) >= 0, "row order")
    require(expected == dict(rows=len(lines), image_sha256=sha(image),
                             geometry_sha256=sha(json.dumps(boxes).encode())), "page mismatch")


def check_png(raw, w):
    require(w > 0 and raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24
            and struct.unpack(">II", raw[16:24]) == (w, 96), "line geometry mismatch")


def strip(folder, key, line):
    return folder / key / f"l{line:02d}.png"


def stage(data, expected, folder):
    indexes = {"A": load(data / "ms1927/P_all/pages.json"),
               "B": load(data / "ms1934/run/pages.json")}
    require([len(v) for v in indexes.values()] == [117, 63] and
            set(expected) == set(order()), "page inventory")
    records = {}
    for key in order():
        i = int(key[1:])
        name = indexes[key[0]][i-1]["name"]
        require(Path(name).name == name and name not in ("", ".", ".."), "invalid stem")
        src = data / ("ms1934/run" if key[0] == "B" else
                      "ms1927/P_sup" if i > 107 else "ms1927/C")
        rows = load(src / "lines" / (name + ".json"))["lines"]
        check_page((src / "pages" / (name + ".png")).read_bytes(), rows, expected[key])
        records[key] = dict(expected[key], lines=[])
        for r in rows:
            lid, w = int(r["line"]), int(r["w"])
            dest = strip(folder, key, lid)
            raw = (src / "lines" / name / dest.name).read_bytes()
            check_png(raw, w)
            dest.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            if not dest.exists():
                with dest.open("xb") as f:
                    f.write(raw)
            require(dest.read_bytes() == raw, "line copy changed")
            records[key]["lines"].append(dict(line=lid, w=w, sha256=sha(raw)))
    for vol, n in (("A", 2755), ("B", 2263)):
        require(sum(r["rows"] for k, r in records.items() if k[0] == vol) == n, "row inventory")
    bind(folder / "pages.json", records)
    print("Staged", len(records), "pages,", sum(r["rows"] for r in records.values()),
          "lines, manifest", sha((folder / "pages.json").read_bytes()), flush=True)


def images(folder, key, record):
    rows = []
    for r in record["lines"]:
        path = strip(folder, key, r["line"])
        raw = path.read_bytes()
        check_png(raw, r["w"])
        require(sha(raw) == r["sha256"], "line changed")
        rows.append(dict(line=r["line"], w=r["w"], img=str(path)))
    require(len(rows) == record["rows"], "row count changed")
    return rows


def project(key, rows, page):
    require(page["page"] == key and page["blind"] is True and
            all(page[f"{field}_with_1927"] is False and page[f"{field}_part_1927"] is None
                for field in ("lm", "vocab")), "wrong reading source")
    result = []
    for original, r in zip(rows, page["lines"], strict=True):
        require((r["line"], r["w"]) == (original["line"], original["w"])
                and r["spec"] is None and r["text"] is None, "row mismatch")
        options = [dict(text=b["text"]) for b in r["nbest"]]
        require(len(options) <= 20 and r["lm_text"] == (options[0]["text"] if options else "")
                and all(isinstance(t, str) for t in
                        [r["greedy"], r["lm_text"], *(b["text"] for b in options)]), "beam mismatch")
        result.append(dict(line=r["line"], lm_text=r["lm_text"], greedy=r["greedy"], nbest=options))
    return dict(page=key, lines=result)


def check_model(models):
    for name, digest in PINS.items():
        require(sha((models / name).read_bytes()) == digest, "model mismatch")
    require(sha(FREQ.read_bytes()) == FREQ_HASH, "general German frequency list changed")
    require(sha((ROOT / "config/decoder.json").read_bytes()) == DECODER_HASH and
            not (models / LM / "decoder.json").exists(), "unexpected decoder")
    info = load(models / LM / "info.json")
    require(load(models / MODEL / "args.json")["synth_no_1927"] is True
            and info["with_1927"] is False and not info.get("part_1927"), "wrong training source")


def optical(models, folder, digest, out, workers):
    start = time.monotonic()
    os.environ.update(GB_NO_1927="1", ROCR_VISIBLE_DEVICES="", HIP_VISIBLE_DEVICES="",
                      CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    os.environ.pop("GB_1927_PART", None)
    check_model(models)
    raw = (folder / "pages.json").read_bytes()
    require(sha(raw) == digest, "input manifest changed")
    records = decode(raw)
    require(list(records) == order(), "page order changed")
    from htr.read_pages import read
    import torch
    require(not torch.cuda.is_available(), "hide accelerator for the optical pass")
    torch.set_num_threads(3)
    bind(out / "inputs.json", dict(manifest=digest, model=PINS, decoder=DECODER_HASH,
                                   frequency=FREQ_HASH, torch=str(torch.__version__), threads=3))
    model = str(models / MODEL / "last.pt")
    lm = str(models / LM)
    drafts = out / "drafts"
    def page_path(k):
        return out / "readings" / (k + ".json")
    def finish(k):
        draft = load(drafts / (k + ".json"))
        require((draft["model"], draft["lm"]) == (model, lm), "wrong checkpoint")
        bind(page_path(k), project(k, records[k]["lines"], draft))
    missing = []
    for k in order():
        images(folder, k, records[k])
        if page_path(k).exists():
            finish(k)
        else:
            missing.append(k)
    print("Validated all inputs, pages to decode", len(missing), flush=True)
    if missing:
        read(missing, lambda _: model, lm, {}, str(drafts), nbest=20, workers=workers,
             with_evidence=False, blind=True, lines_of=lambda k: images(folder, k, records[k]),
             name_of=lambda k: k)
    check_model(models)
    for k in missing:
        finish(k)
    bind(out / "sealed.json", {k: sha(page_path(k).read_bytes()) for k in order()})
    print("Complete", len(records), "pages in", round(time.monotonic()-start, 1), "s", flush=True)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="step", required=True)
    stage_args = sub.add_parser("stage")
    for flag in ("data", "manifest", "folder"):
        stage_args.add_argument("--" + flag, type=Path, required=True)
    read_args = sub.add_parser("optical")
    for flag in ("models", "folder", "out"):
        read_args.add_argument("--" + flag, type=Path, required=True)
    read_args.add_argument("--digest", required=True)
    read_args.add_argument("--workers", type=int, default=8)
    a = parser.parse_args()
    if a.step == "stage":
        stage(a.data, load(a.manifest), a.folder)
    else:
        optical(a.models, a.folder, a.digest, a.out, a.workers)


if __name__ == "__main__":
    main()
