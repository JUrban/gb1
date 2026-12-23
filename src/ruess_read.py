"""Read the longhand headwords of the Ruess dictionary entries with a local VLM.

Output: data/ruess/headwords.jsonl  (id, text) -- raw model reading, to be
validated against a German word list afterwards (src/ruess_lexicon.py).
"""
import json, os, sys, time
import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor

ROOT = "/project"
MODEL = "Qwen/Qwen3-VL-8B-Instruct"
PROMPT = ("This is one row cut from a German dictionary printed in handwritten Latin cursive (about 1920). "
          "Transcribe the handwritten German headword exactly as written, including a leading dash if there is one "
          "(a dash means the first part of the previous headword is repeated). Ignore small numbers under the word "
          "and ignore any shorthand squiggles. Answer with the headword only.")


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    bs = int(sys.argv[2]) if len(sys.argv) > 2 else 32
    idx = json.load(open(f"{ROOT}/data/ruess/entries.json"))
    out_path = f"{ROOT}/data/ruess/headwords.jsonl"
    done = set()
    if os.path.exists(out_path):
        done = {json.loads(l)["id"] for l in open(out_path)}
    todo = [r["id"] for r in idx if r["id"] not in done]
    if limit:
        todo = todo[:limit]
    proc = AutoProcessor.from_pretrained(MODEL)
    proc.tokenizer.padding_side = "left"
    model = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16).to("cuda").eval()
    t0 = time.time()
    with open(out_path, "a") as fo:
        for i in range(0, len(todo), bs):
            ids = todo[i:i + bs]
            imgs = []
            for e in ids:
                im = Image.open(f"{ROOT}/data/ruess/entries/{e}_hw.png").convert("RGB")
                im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS)
                imgs.append(im)
            msgs = [[{"role": "user", "content": [{"type": "image", "image": im}, {"type": "text", "text": PROMPT}]}] for im in imgs]
            inputs = proc.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True,
                                              return_tensors="pt", padding=True).to("cuda")
            with torch.no_grad():
                out = model.generate(**inputs, max_new_tokens=24, do_sample=False)
            texts = proc.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
            for e, t in zip(ids, texts):
                fo.write(json.dumps(dict(id=e, text=t.strip()), ensure_ascii=False) + "\n")
            fo.flush()
            if (i // bs) % 10 == 0:
                el = time.time() - t0
                print(f"{i + len(ids)}/{len(todo)}  {el:.0f}s  {(i + len(ids)) / el:.1f} it/s  last: {texts[-1]!r}", flush=True)


if __name__ == "__main__":
    main()
