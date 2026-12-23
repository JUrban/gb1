"""Printed page numbers of the Ruess dictionary scans, read from the page headers with the local VLM.
Output: data/ruess/pagenums.json  {"s012R": 15, ...}; values checked for monotonicity (non-conforming -> null)."""
import json, os, re, sys
import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor

ROOT = "/project"
MODEL = "Qwen/Qwen3-VL-8B-Instruct"
PROMPT = "This is the top margin of a printed dictionary page. A page number is printed in the middle of the top frame line. Answer with that number only."


def main():
    lay = json.load(open(f"{ROOT}/data/ruess/layout.json"))
    names = [f"s{l['scan']:03d}{l['side']}" for l in lay]
    proc = AutoProcessor.from_pretrained(MODEL)
    proc.tokenizer.padding_side = "left"
    model = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16).to("cuda").eval()
    raw = {}
    for i in range(0, len(names), 16):
        ids = names[i:i + 16]
        imgs = []
        for n in ids:
            im = Image.open(f"{ROOT}/data/ruess/pages/{n}.png").convert("RGB")
            w, h = im.size
            im = im.crop((int(0.2 * w), 0, int(0.9 * w), 150)).resize((int(0.7 * w) * 2, 300), Image.LANCZOS)
            imgs.append(im)
        msgs = [[{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": PROMPT}]}] for im in imgs]
        inputs = proc.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True, return_tensors="pt", padding=True).to("cuda")
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=6, do_sample=False)
        for n, t in zip(ids, proc.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)):
            m = re.search(r"\d{1,3}", t)
            raw[n] = int(m.group()) if m else None
    # consistency: page numbers increase by 1 per page in scan order; accept values that fit a local run
    order = sorted(names, key=lambda n: (int(n[1:4]), n[4] == "R"))
    vals = [raw[n] for n in order]
    ok = {}
    for k, n in enumerate(order):
        v = vals[k]
        nb = [(vals[j] - (j - k)) for j in range(max(0, k - 3), min(len(order), k + 4)) if j != k and vals[j] is not None]
        if v is not None and nb and sum(1 for x in nb if x == v) >= 2:
            ok[n] = v
        else:
            # infer from neighbours if they agree
            from collections import Counter
            c = Counter(nb).most_common(1)
            ok[n] = c[0][0] if c and c[0][1] >= 3 else None
    json.dump(dict(read=raw, pages=ok), open(f"{ROOT}/data/ruess/pagenums.json", "w"), indent=0)
    print("read", sum(v is not None for v in raw.values()), "consistent", sum(v is not None for v in ok.values()), "of", len(names))
    print([(n, raw[n], ok[n]) for n in order if raw[n] != ok[n]][:40])


if __name__ == "__main__":
    main()
