"""Encoder outputs of frozen recognisers.  python extract.py JOB PART NPARTS ; JOB = p1 | a1_f0 | a1_f1 | aug1 | aug2 | fh
Saves feats/JOB/<i>.npz with l3 (after encoder layer 3) and l6 (final encoder output, before the output layer), float16, one frame per 2 px."""
import os, sys, random, time
sys.path.insert(0, "/project/data/agents/probe")
import numpy as np, torch, cv2
from items import bernays, faulhaber, OUT
from autoalign import load_model, PAD
from htr.data import augment
torch.set_num_threads(1)
job, part, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
if job == "aug2":      # cut from the plan (time)
    sys.exit()
path = {"a1_f0": "models/cv/a1_f0/last.pt", "a1_f1": "models/cv/a1_f1/last.pt"}.get(job, "models/p1_fh_r6z_s1/last.pt")
m = load_model("/project/" + path, "cpu")
keep = {}
m.layers[2].register_forward_hook(lambda mod, i, o: keep.__setitem__("l3", o))
items = faulhaber() if job == "fh" else bernays()
os.makedirs(f"{OUT}/feats/{job}", exist_ok=True)
t0 = time.time(); c = 0
with torch.no_grad():
    for i, it in enumerate(items):
        f = f"{OUT}/feats/{job}/{i}.npz"
        if i % n != part or os.path.exists(f):
            continue
        im = cv2.imread(it["img"], 0)
        if job.startswith("aug"):
            im = augment(im, random.Random(int(job[3:]) * 100003 + i), 0.8)
        W = (im.shape[1] + 15) // 16 * 16 + PAD
        X = torch.zeros(1, 1, 96, W); X[0, 0, :, :im.shape[1]] = torch.from_numpy(im.astype(np.float32) / 255.0)
        xl = torch.tensor([im.shape[1]])
        h = m.features(X, xl); T = int(m.out_len(xl)[0])
        np.savez(f, l6=h[0, :T].numpy().astype(np.float16), l3=keep["l3"][0, :T].numpy().astype(np.float16))
        c += 1
        if c % 100 == 0:
            print(job, part, i, round((time.time() - t0) / c, 3), "s/line", flush=True)
