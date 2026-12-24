"""Cross-validation over the manuscript's pages (5 page-level folds; the test pages stay out of everything).

  P=rocm-venv/bin/python; C=scripts/cv.py                   (always from /project)
  $P $C folds                                               -> config/folds.json
  $P $C lm K [--base models/lm_logic]                       -> models/cv/lm_fK  (built, then checked)
  $P $C lm-adapted K                                        -> models/cv/lmb_fK (as models/lm_best, on the fold's lexicon; checked)
  $P $C train-cmd ARM K --init CKPT [train.py options]      -> prints the command; run it on the GPU
  $P $C read ARM K [--lm adapted] [--tag T]                 -> data/cv/ARM[_T]/pNNN.json, fold_K.json
  $P $C evidence ARM NAME [--folds 0,1]                     -> word evidence added to data/cv/NAME/pNNN.json (for calibrate.py)
  $P $C score ARM
  $P $C compare ARM1 ARM2                                   (differences are ARM2 - ARM1)

The model of a fold is models/cv/ARM_fK/last.pt: the averaged weights after the last epoch.  best.pt is
never read (it is picked on --eval-pages).  Written by an agent (data/agents/cv/REPORT.md), moved into the
repository on 24 Dec 2026 with the adapted language model and --tag added.
"""
from __future__ import annotations

import argparse, hashlib, json, os, shlex, subprocess, sys, time

os.environ.setdefault("HTR_THREADS", "6")
ROOT = "/project"
HERE = f"{ROOT}/config"
sys.path.insert(0, f"{ROOT}/src")

FOLDS = f"{HERE}/folds.json"
MODELS, READINGS = f"{ROOT}/models/cv", f"{ROOT}/data/cv"
PY = "rocm-venv/bin/python"
N_FOLDS, CHUNKS_PER_FOLD = 5, 5
MORE = {"logic": "data/agents/logic_texts/text"}         # component name in info.json -> folder given to build.py --more
DEFAULT_BANK = "data/wordbank_b4a"
# case `finetune` of scripts/more_data_runs2.sh, with the values of models/p2_ft_jr2_s1 (40 epochs, 4e-5)
RECIPE = ("--epochs 40 --lr 4e-5 --warmup 0.05 --bs 24 --wd 0.01 --drop 0.1 --aug 0.8 --ema 0.999 --steps-per-epoch 100 "
          "--eval-every 5 --synth 0.35 --mem-frac 0.6 --bank-prob 0.8 --extra data/ruess/train_AB.jsonl:0.03 --seed 1").split()
RESERVED = ("--out", "--heldout", "--eval-pages", "--all-pages", "--no-bernays")      # set by train-cmd


def test_pages():
    from htr.data import TEST_PAGES
    assert sorted(TEST_PAGES) == [25, 45, 64, 85, 91, 113]
    return list(TEST_PAGES)


def load_folds():
    F = json.load(open(FOLDS))
    pages = [p for f in F["folds"] for p in f["pages"]]
    assert len(pages) == len(set(pages)) and not set(pages) & set(test_pages())
    return F


def fold(k):
    F = load_folds()
    assert 0 <= k < len(F["folds"]), f"fold {k}: 0..{len(F['folds']) - 1}"
    return F["folds"][k]["pages"]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def code_sha():
    """Fingerprint of the code a reading depends on: two arms read before and after an edit of it are not comparable."""
    fs = ["autoalign.py", "alignfmt.py", "lm/ngram.py"] + [f"htr/{x}.py" for x in ("charset", "decode", "evaluate", "model", "read_pages", "signs")]
    return {f: sha(f"{ROOT}/src/{f}") for f in fs}


def in_domain():
    for ln in open(f"{ROOT}/data/lm/bernays_2930.jsonl", encoding="utf-8"):
        yield json.loads(ln)


# ---------------------------------------------------------------- folds
def cmd_folds(a):
    from htr.data import bernays_items
    test = test_pages()
    items = bernays_items(pages=[p for p in range(1, 126) if p not in test])
    st = {}
    for it in items:
        s = st.setdefault(it["page"], [0, 0, 0])
        s[0] += 1
        if not it["approx"]:
            s[1] += 1; s[2] += len(it["text"].split())
    pages = sorted(st)
    # pages transcribed as one block stay together (their text cannot be told apart by page)
    glued = {(p, q) for r in in_domain() for p in r["pages"] for q in r["pages"] if q == p + 1}
    n_chunks = N_FOLDS * CHUNKS_PER_FOLD
    total = sum(s[2] for s in st.values())
    chunks, cur, done = [], [], 0
    for i, p in enumerate(pages):
        cur.append(p); done += st[p][2]
        last = i + 1 == len(pages)
        nxt = 0 if last else st[pages[i + 1]][2]
        # cut where the running total is nearest to the next multiple of total / n_chunks
        if last or (len(chunks) < n_chunks - 1 and (p, pages[i + 1]) not in glued
                    and done + nxt / 2 >= total * (len(chunks) + 1) / n_chunks):
            chunks.append(cur); cur = []
    assert len(chunks) == n_chunks, len(chunks)
    tok = lambda ps: sum(st[p][2] for p in ps)
    folds = [[] for _ in range(N_FOLDS)]
    for g in range(0, n_chunks, N_FOLDS):           # one chunk of each fifth of the lecture per fold, the heaviest to the lightest fold
        order = sorted(range(N_FOLDS), key=lambda k: (tok(folds[k]), k))
        for k, c in zip(order, sorted(chunks[g:g + N_FOLDS], key=lambda c: (-tok(c), c[0]))):
            folds[k] += c
    out = dict(note="5 folds of 5 runs of neighbouring pages, one run from each fifth of the lecture; scored = lines without '!'",
               test_pages_excluded=test, chunks=chunks,
               folds=[dict(fold=k, pages=sorted(f), lines=sum(st[p][0] for p in f), scored_lines=sum(st[p][1] for p in f), scored_tokens=tok(f))
                      for k, f in enumerate(folds)])
    if os.path.exists(FOLDS) and json.load(open(FOLDS)) != out and not a.force:
        sys.exit(f"{FOLDS} exists and differs (transcriptions or alignments changed?); models already trained belong to the old folds; --force to replace")
    json.dump(out, open(FOLDS, "w"), indent=1)
    for f in out["folds"]:
        print(f"fold {f['fold']}: {len(f['pages'])} pages, {f['lines']} lines, {f['scored_lines']} scored, {f['scored_tokens']} tokens: {f['pages']}")
    print("total:", len(pages), "pages,", sum(f["lines"] for f in out["folds"]), "lines,", sum(f["scored_lines"] for f in out["folds"]), "scored,", total, "tokens")


# ---------------------------------------------------------------- language model
def lm_dir(k):
    return f"{MODELS}/lm_f{k}"


def check_lm(k, d):
    """The in-domain component must be exactly the one trained on the allowed text; report chance repetitions."""
    from collections import Counter
    from htr.charset import normalize
    from lm.build import sentences
    from lm.ngram import KN, Mix
    held = set(fold(k)) | set(test_pages())
    info = json.load(open(f"{d}/info.json"))
    assert set(info["heldout"]) == held, "info.json: other pages were held out"
    allowed, mine = [], []
    for r in in_domain():
        if not set(r["pages"]) & held:
            allowed += sentences(r["text"])
        elif not set(r["pages"]) & set(test_pages()):
            mine += sentences(r["text"])
    s27 = sentences(open(f"{ROOT}/data/lm/bernays_1927.txt", encoding="utf-8").read())
    lex = json.load(open(f"{d}/lexicon.json"))
    vocab = set(lex) | set(".,:;!?()-„“§/'=+&…¤") | {str(x) for x in range(10)}
    want = KN(3).train(allowed + s27, vocab)
    got = Mix.load(f"{d}/lm.pkl").models[0]
    assert got.c == want.c, "the in-domain trigram counts are not those of the allowed text"
    words = {w for s in allowed for w in s}
    bad = [w for w, src in lex.items() if "b2930" in src and w not in words]
    assert not bad, f"lexicon words credited to held-out text: {bad[:5]}"
    pool = {tuple(s) for s in allowed + s27}
    same = Counter(" ".join(s) for s in mine if tuple(s) in pool)
    rep = dict(allowed_sentences=len(allowed), fold_sentences=len(mine), also_elsewhere=sum(same.values()),
               also_elsewhere_5plus=sorted(t for t in same if len(t.split()) >= 5))
    print("checked: in-domain counts equal those of the allowed text only;", json.dumps(rep, ensure_ascii=False))
    return rep


def cmd_lm(a):
    d = lm_dir(a.k)
    base = os.path.relpath(os.path.join(ROOT, a.base), ROOT)
    info = json.load(open(f"{ROOT}/{base}/info.json"))
    if not a.check:
        if os.path.exists(f"{d}/cv.json") and not a.force:
            sys.exit(f"{d} exists (--check to check it, --force to build it again)")
        more = info["names"][2:]
        assert info["names"][:2] == ["bernays", "wiki"] and all(n in MORE for n in more), info["names"]
        cmd = [PY, "src/lm/build.py", "--heldout", ",".join(map(str, sorted(fold(a.k) + test_pages()))), "--out", d,
               "--weights-from", f"{ROOT}/{base}/info.json"]
        for n in more:
            cmd += ["--more", f"{n}:{MORE[n]}"]
        print(shlex.join(cmd), flush=True)
        t = time.time()
        subprocess.run(cmd, cwd=ROOT, check=True)
        dec = json.load(open(f"{ROOT}/config/decoder.json"))
        json.dump(dec, open(f"{d}/decoder.json", "w"), indent=1)      # read first by decoder_settings (src/htr/decode.py)
        print("built in %d s" % (time.time() - t))
    built = json.load(open(f"{d}/info.json"))
    assert built["names"] == info["names"] and built["weights"] == info["weights"] and built["unigram_weight"] == info["unigram_weight"]
    rep = check_lm(a.k, d)
    json.dump(dict(fold=a.k, pages=fold(a.k), base=base, check=rep, lm_sha=sha(f"{d}/lm.pkl")), open(f"{d}/cv.json", "w"), indent=1, ensure_ascii=False)


def cmd_lm_adapted(a):
    """models/cv/lmb_fK: the adapted model (src/lm/build_adapted.py, as models/lm_best) with the fold and the test pages
    held out, on the lexicon of models/cv/lm_fK, which cmd_lm has checked."""
    from lm.build import sentences
    base, d = lm_dir(a.k), f"{MODELS}/lmb_f{a.k}"
    assert os.path.exists(f"{base}/cv.json"), f"build the base model first: lm {a.k}"
    held = sorted(fold(a.k) + test_pages())
    if not os.path.exists(f"{d}/info.json") or a.force:
        subprocess.run([PY, "src/lm/build_adapted.py", "--out", d, "--heldout", ",".join(map(str, held)), "--lexicon-from", base], cwd=ROOT, check=True)
    info = json.load(open(f"{d}/info.json"))
    assert set(info["heldout"]) == set(held), "info.json: other pages were held out"
    allowed = {w for r in in_domain() if not set(r["pages"]) & set(held) for s in sentences(r["text"]) for w in s}
    lex = json.load(open(f"{d}/lexicon.json"))
    bad = [w for w, src in lex.items() if "b2930" in src and w not in allowed]
    assert not bad, f"lexicon words credited to held-out text: {bad[:5]}"
    json.dump(json.load(open(f"{ROOT}/config/decoder.json")), open(f"{d}/decoder.json", "w"), indent=1)
    json.dump(dict(fold=a.k, pages=fold(a.k), base=os.path.relpath(base, ROOT), kind="adapted", lm_sha=sha(f"{d}/lm.pkl")), open(f"{d}/cv.json", "w"), indent=1)
    print(f"fold {a.k}: adapted model checked: none of the {sum('b2930' in v for v in lex.values())} words credited to the notes comes from a held-out page")


# ---------------------------------------------------------------- training
def bank_pages(bank):
    return {json.loads(l)["page"] for l in open(os.path.join(ROOT, bank, "index.jsonl"), encoding="utf-8")}


def fold_bank(bank, k):
    """The word bank without the crops of the fold's and the test pages: train.py --heldout does NOT remove them."""
    held = set(fold(k)) | set(test_pages())
    src = os.path.join(ROOT, bank)
    d = f"{MODELS}/bank_{os.path.basename(os.path.normpath(bank))}_f{k}"
    os.makedirs(d, exist_ok=True)
    keep = [l for l in open(f"{src}/index.jsonl", encoding="utf-8") if json.loads(l)["page"] not in held]
    n = sum(1 for _ in open(f"{src}/index.jsonl", encoding="utf-8"))
    txt = "".join(keep)
    f = f"{d}/index.jsonl"
    if not os.path.exists(f) or open(f, encoding="utf-8").read() != txt:
        open(f, "w", encoding="utf-8").write(txt)
    if not os.path.lexists(f"{d}/img"):
        os.symlink(f"{src}/img", f"{d}/img")
    assert os.path.realpath(f"{d}/img") == os.path.realpath(f"{src}/img") and not bank_pages(d) & held
    print(f"# word bank {bank}: {len(keep)} of {n} crops kept (pages of fold {k} removed)", file=sys.stderr)
    return os.path.relpath(d, ROOT)


def has_manuscript_lines(spec):
    f = os.path.join(ROOT, spec.partition(":")[0])
    return any("data/lines/p" in l or "Hs973-212" in l for l in open(f, encoding="utf-8"))


def check_init(path, allow_selected=False, depth=0):
    """No checkpoint in the chain of --init may have seen a line, a word crop or (as best.pt) a score of this manuscript."""
    import torch
    ck = torch.load(os.path.join(ROOT, path), map_location="cpu", weights_only=False)
    a = ck["args"]
    if not a.get("no_bernays"):
        sys.exit(f"{path}: trained on lines of this manuscript (no --no-bernays in its arguments): not usable for cross-validation")
    if a.get("bank"):
        sys.exit(f"{path}: trained with word crops of this manuscript (--bank {a['bank']})")
    for e in a.get("extra", []):
        if has_manuscript_lines(e):
            sys.exit(f"{path}: --extra {e} holds lines of this manuscript")
    if "dev_cer" in ck and not allow_selected:                          # written by train.py for best.pt only
        sys.exit(f"{path}: chosen by its error on manuscript pages {a.get('eval_pages') or '30,53,89,118'}, which are in the folds; "
                 "use the last.pt beside it (or --allow-selected-init)")
    if a.get("init"):
        check_init(a["init"], allow_selected, depth + 1)


def cmd_train(a, rest):
    held = sorted(fold(a.k) + test_pages())
    bank, extra, i = DEFAULT_BANK, [], 0
    while i < len(rest):
        o, eq, v = rest[i].partition("=")
        if len(o) > 2 and any(r.startswith(o) for r in RESERVED):        # argparse also accepts abbreviations
            sys.exit(f"{o} is set by the harness")
        if o in ("--b", "--ba", "--ban", "--ini", "--in", "--ex", "--ext", "--extr"):
            sys.exit(f"write {o} in full")
        if o == "--bank":
            if not eq:
                i += 1; v = rest[i]
            bank = v
        elif o == "--extra":
            if not eq:
                i += 1; v = rest[i]
            if has_manuscript_lines(v):
                sys.exit(f"--extra {v} holds lines of this manuscript; the harness cannot hold the fold out of it")
            extra += ["--extra", v]
        else:
            extra.append(rest[i])
        i += 1
    check_init(a.init, a.allow_selected_init)
    recipe = list(RECIPE)
    if a.no_default_extra:
        j = recipe.index("--extra"); del recipe[j:j + 2]
    # a monitor for the log only; pages of the TRAINING folds, so its figures are in-sample and mean nothing
    F = load_folds()
    mon = F["folds"][(a.k + 1) % len(F["folds"])]["pages"][:2]
    cmd = [PY, "src/htr/train.py", "--out", f"models/cv/{a.arm}_f{a.k}", "--init", a.init] + recipe
    if bank != "none":
        cmd += ["--bank", fold_bank(bank, a.k)]
    # --all-pages: without it train.py always holds out the four development pages, in every fold;
    # with it the held-out set is exactly --heldout, so the test pages must be (and are) in the list
    cmd += ["--all-pages", "--heldout", ",".join(map(str, held)), "--eval-pages", ",".join(map(str, mon))] + extra
    print(shlex.join(cmd))


# ---------------------------------------------------------------- reading
def check_model(path, k):
    """The model to read with has finished its schedule and was kept away from the fold and the test pages."""
    import torch
    held = set(fold(k)) | set(test_pages())
    ck = torch.load(path, map_location="cpu", weights_only=False)
    a = ck["args"]
    if ck["ep"] != a["epochs"]:
        sys.exit(f"{path}: epoch {ck['ep']} of {a['epochs']}: training is not finished")
    if not held <= set(ck["heldout"]):
        sys.exit(f"{path}: pages {sorted(held - set(ck['heldout']))} were not held out")
    if a.get("bank") and bank_pages(a["bank"]) & held:
        sys.exit(f"{path}: its word bank {a['bank']} holds crops of held-out pages")
    for e in a.get("extra", []):
        if has_manuscript_lines(e):
            sys.exit(f"{path}: --extra {e} holds lines of this manuscript")
    if a.get("init"):
        check_init(a["init"], allow_selected=True)
    return dict(ep=ck["ep"], init=a.get("init"), bank=a.get("bank"), seed=a.get("seed"))


def cmd_read(a):
    d = f"{MODELS}/lmb_f{a.k}" if a.lm == "adapted" else lm_dir(a.k)
    pages = fold(a.k)
    if a.stand_in:                                                       # harness test: a model that never saw the manuscript
        if not a.arm.startswith("_test"):
            sys.exit("--stand-in is for arms named _test*")
        model = os.path.join(ROOT, a.stand_in)
        check_init(a.stand_in, allow_selected=True)
        meta = dict(stand_in=True)
    else:
        model = f"{MODELS}/{a.arm}_f{a.k}/last.pt"
        meta = check_model(model, a.k)
    if a.pages:
        if not a.arm.startswith("_test"):
            sys.exit("--pages is for arms named _test*")
        pages = [p for p in pages if p in {int(x) for x in a.pages.split(",")}]
    lmi = json.load(open(f"{d}/cv.json"))
    assert lmi["pages"] == fold(a.k) and lmi["lm_sha"] == sha(f"{d}/lm.pkl"), "the language model was built for other folds"
    from htr.decode import decoder_settings
    fixed = json.load(open(f"{ROOT}/config/decoder.json"))["best"]
    dec = decoder_settings(d)
    assert all(dec[x] == v for x, v in fixed.items()), "decoder settings differ from config/decoder.json"
    from htr.read_pages import read
    out = f"{READINGS}/{a.arm}" + (f"_{a.tag}" if a.tag else "")
    done = f"{out}/fold_{a.k}.json"
    if os.path.exists(done):
        os.remove(done)
    code = code_sha()
    t = time.time()
    # word evidence is switched off: it is not scored, and its candidate list follows the checkpoint's record, not the fold
    read(pages, lambda p: model, d, None, out, workers=a.workers, blind=True, with_evidence=False)
    json.dump(dict(fold=a.k, pages=pages, model=model, lm=d, lm_base=lmi["base"], lm_sha=lmi["lm_sha"], decoder=dec, blind=True, code=code,
                   seconds=round(time.time() - t), **meta), open(done, "w"), indent=1)
    print(f"fold {a.k}: {len(pages)} pages read into {out} in {time.time() - t:.0f} s")


def cmd_evidence(a):
    """Word evidence (optical support of every word of the first reading among the candidate vocabulary, without a
    language model) for fold readings, as src/htr/calibrate.py needs it.  Every page gets it from the model that
    held it out; the candidate vocabulary leaves out the pages that model's checkpoint records as held out."""
    import torch
    from autoalign import line_logprobs, load_model
    from htr.evidence import WordScorer, candidate_vocab
    from htr.read_pages import model_heldout, spans_px
    torch.set_num_threads(a.threads)
    d = f"{READINGS}/{a.name}"
    n = 0
    for k in (int(x) for x in a.folds.split(",")):
        mp = f"{MODELS}/{a.arm}_f{k}/last.pt"
        check_model(mp, k)
        held = model_heldout(mp)
        assert set(fold(k)) <= set(held), f"fold {k}: the model did not hold out its fold"
        model = load_model(mp)
        scorer = WordScorer(candidate_vocab(heldout=held))
        for pg in fold(k):
            f = f"{d}/p{pg:03d}.json"
            if not os.path.exists(f):
                continue
            R = json.load(open(f))
            assert R["model"] == mp and R["blind"], f"{f} was not read by the model of fold {k}"
            todo = [l for l in R["lines"] if (l.get("lm_text") or "").strip()]
            lps = line_logprobs(model, [f"{ROOT}/data/lines/p{pg:03d}/l{l['line']:02d}.png" for l in todo]) if todo else []
            for l, lp in zip(todo, lps):
                l["spans"] = spans_px(lp.cpu().numpy(), l["lm_text"], l["w"])
                l["evidence_hyp"] = scorer.evidence(lp, l["lm_text"]) or []
                n += 1
            json.dump(R, open(f + ".tmp", "w"), ensure_ascii=False); os.replace(f + ".tmp", f)
        print(f"fold {k}: evidence written", flush=True)
    print("lines with evidence:", n)


# ---------------------------------------------------------------- scores
FIELDS = (("raw", "greedy"), ("decoded", "lm_text"))


def arm_lines(arm):
    """{fold: (meta, {(page, line): record})} of the folds read so far; lines selected as in paired.py."""
    from htr.paired import lines_of
    d, out = f"{READINGS}/{arm}", {}
    for k in range(len(load_folds()["folds"])):
        if os.path.exists(f"{d}/fold_{k}.json"):
            m = json.load(open(f"{d}/fold_{k}.json"))
            assert set(m["pages"]) <= set(fold(k)), f"{arm}: fold {k} was read with other folds"
            for p in m["pages"]:
                r = json.load(open(f"{d}/p{p:03d}.json"))
                assert r["model"] == m["model"] and r["blind"], f"p{p:03d} was not read by the model of fold {k}"
            out[k] = (m, lines_of(d, m["pages"]))
    if not out:
        sys.exit(f"nothing read yet for {arm}")
    return out


def matrix(L, keys, field):
    import numpy as np
    from htr.paired import counts
    return np.array([counts(L[k]["text"], L[k].get(field) or "") for k in keys], np.float64)


def cmd_score(a):
    A = arm_lines(a.arm)
    rows, pool = [], {}
    for k, (m, L) in sorted(A.items()):
        rows.append((str(k) + ("" if m["pages"] == fold(k) else " (part)"), L)); pool.update(L)
    rows.append(("total", pool))
    res = {}
    print(f"{'fold':>9} {'lines':>6} {'tokens':>7} {'raw CER':>8} {'raw WER':>8} {'dec CER':>8} {'dec WER':>8}")
    for name, L in rows:
        keys = sorted(L)
        v = {}
        for f, field in FIELDS:
            c = matrix(L, keys, field).sum(0)
            v[f + "_cer"], v[f + "_wer"], n = c[0] / c[1], c[2] / c[3], int(c[3])
        res[name] = dict(lines=len(keys), tokens=n, **{x: round(float(y), 4) for x, y in v.items()})
        print(f"{name:>9} {len(keys):6d} {n:7d} " + " ".join(f"{100 * v[x]:8.2f}" for x in ("raw_cer", "raw_wer", "decoded_cer", "decoded_wer")))
    if len(A) < N_FOLDS:
        print("folds not read yet:", [k for k in range(N_FOLDS) if k not in A])
    json.dump(res, open(f"{READINGS}/{a.arm}/score.json", "w"), indent=1)


def cmd_compare(a):
    import numpy as np
    A, B = arm_lines(a.a), arm_lines(a.b)
    ks = sorted(set(A) & set(B))
    if set(A) != set(B):
        print("only the folds read for both are compared:", ks)
    assert ks, "no fold in common"
    LA, LB = {}, {}
    for k in ks:
        for x in ("lm_sha", "decoder", "pages"):
            if A[k][0][x] != B[k][0][x]:
                sys.exit(f"fold {k}: the two arms were read with a different {x}")
        ca, cb = A[k][0]["code"], B[k][0]["code"]
        if ca != cb:
            sys.exit(f"fold {k}: the reading code changed between the arms ({', '.join(f for f in ca if ca[f] != cb.get(f))}): run `read` again for both")
        LA.update(A[k][1]); LB.update(B[k][1])
    keys = sorted(LA)
    assert keys == sorted(LB) and all(LA[x]["text"] == LB[x]["text"] for x in keys), "the two readings do not cover the same lines"
    n = len(keys)
    pages = sorted({p for p, _ in keys})
    pg = np.array([pages.index(p) for p, _ in keys])
    il = np.random.RandomState(0).randint(0, n, size=(a.n, n))                       # the draws of paired.py
    ip = np.random.RandomState(1).randint(0, len(pages), size=(a.n, len(pages)))
    print(f"{a.b} minus {a.a}: folds {ks}, {len(pages)} pages, {n} lines, {sum(len(LA[x]['text'].split()) for x in keys)} tokens (negative = {a.b} better)")
    res = dict(a=a.a, b=a.b, folds=ks, lines=n)
    for f, field in reversed(FIELDS):
        ca, cb = matrix(LA, keys, field), matrix(LB, keys, field)
        for m, e, t in (("cer", 0, 1), ("wer", 2, 3)):
            r = {}
            for unit, idx, D, N in (("lines", il, cb[:, e] - ca[:, e], ca[:, t]),
                                    ("pages", ip, np.bincount(pg, cb[:, e] - ca[:, e]), np.bincount(pg, ca[:, t]))):
                d = D[idx].sum(1) / N[idx].sum(1)
                r[unit] = dict(lo=round(float(np.percentile(d, 2.5)), 4), hi=round(float(np.percentile(d, 97.5)), 4), p_b_better=round(float((d < 0).mean()), 4))
            fa, fb = ca[:, e].sum() / ca[:, t].sum(), cb[:, e].sum() / cb[:, t].sum()
            res[f"{f}_{m}"] = dict(a=round(float(fa), 4), b=round(float(fb), 4), diff=round(float(fb - fa), 4), **r["lines"], by_page=r["pages"])
            print(f"  {f:>7} {m.upper()}: {100 * fa:6.2f} -> {100 * fb:6.2f}  diff {100 * (fb - fa):+6.2f}"
                  f"  95 % [{100 * r['lines']['lo']:+.2f}, {100 * r['lines']['hi']:+.2f}] over lines, "
                  f"[{100 * r['pages']['lo']:+.2f}, {100 * r['pages']['hi']:+.2f}] over pages;  P(better) {r['lines']['p_b_better']:.3f}")
    json.dump(res, open(f"{READINGS}/compare_{a.a}_{a.b}.json", "w"), indent=1)


def main():
    os.chdir(ROOT)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("folds"); p.add_argument("--force", action="store_true")
    p = sp.add_parser("lm"); p.add_argument("k", type=int); p.add_argument("--base", default="models/lm_logic")
    p.add_argument("--check", action="store_true", help="only check an existing build"); p.add_argument("--force", action="store_true")
    p = sp.add_parser("lm-adapted"); p.add_argument("k", type=int); p.add_argument("--force", action="store_true")
    p = sp.add_parser("train-cmd", allow_abbrev=False); p.add_argument("arm"); p.add_argument("k", type=int); p.add_argument("--init", required=True)
    p.add_argument("--allow-selected-init", action="store_true", help="accept a best.pt chosen on the development pages")
    p.add_argument("--no-default-extra", action="store_true", help="leave out the recipe's --extra data/ruess/train_AB.jsonl:0.03 (--extra adds up)")
    p = sp.add_parser("read"); p.add_argument("arm"); p.add_argument("k", type=int); p.add_argument("--workers", type=int, default=8)
    p.add_argument("--stand-in", default=None, help="test only: read with this checkpoint"); p.add_argument("--pages", default=None, help="test only")
    p.add_argument("--lm", default="base", choices=["base", "adapted"], help="adapted: models/cv/lmb_fK (lm-adapted K)")
    p.add_argument("--tag", default=None, help="readings go to data/cv/ARM_TAG (score and compare take that name)")
    p = sp.add_parser("evidence"); p.add_argument("arm"); p.add_argument("name", help="folder under data/cv with that arm's readings")
    p.add_argument("--folds", default="0,1,2,3,4"); p.add_argument("--threads", type=int, default=8)
    p = sp.add_parser("score"); p.add_argument("arm")
    p = sp.add_parser("compare"); p.add_argument("a"); p.add_argument("b"); p.add_argument("--n", type=int, default=10000)
    a, rest = ap.parse_known_args()
    if rest and a.cmd != "train-cmd":
        ap.error("unknown arguments: " + " ".join(rest))
    if a.cmd == "train-cmd":
        cmd_train(a, rest)
    else:
        {"folds": cmd_folds, "lm": cmd_lm, "lm-adapted": cmd_lm_adapted, "read": cmd_read, "evidence": cmd_evidence, "score": cmd_score,
         "compare": cmd_compare}[a.cmd](a)


if __name__ == "__main__":
    main()
