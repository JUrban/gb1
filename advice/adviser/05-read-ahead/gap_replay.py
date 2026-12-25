"""Measure how much known context can change real gaps. Run in the worker's /project checkout."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

START = ("<s>", "<s>")
NAMES = ["blind", "known", "hide1", "hide3", "hide7", "known_roles"]


def replay_page(dec, rows):
    """Emit a line before revealing its text. State j withholds the preceding j segmented rows.
    Each state is independent of every later row. Cache identical incoming contexts within a row.
    """
    blind = role = START
    states = [START] * 8
    results = []
    for r in rows:
        memory = {}

        def predict(ctx, memory=memory, r=r):
            if ctx not in memory:
                nb = dec.decode(r["lp"], ctx=ctx, nbest=20)
                memory[ctx] = (nb[0]["text"], tuple(nb[0]["ctx"])) if nb else ("", ctx)
            return memory[ctx]

        preds = [predict(c) for c in states]
        B = predict(blind)
        R = predict(role)
        if B[0] != r["stored"]:
            raise ValueError(
                f"Baseline differs on page {r['page']}, line {r['line']}. Stop and check checkpoint, LM, decoder and execution environment."
            )
        outputs = [B, preds[0], preds[1], preds[3], preds[7], R]
        results.append(
            {
                "page": r["page"],
                "line": r["line"],
                "spec": r["spec"],
                "score": r["score"],
                "ref": r["text"],
                "hyps": dict(zip(NAMES, [x[0] for x in outputs])),
                "calls": len(memory),
            }
        )
        blind = B[1]
        new0 = dec.ctx_after(r["text"], states[0]) if r["text"] else preds[0][1]
        states = [new0] + [out[1] for out in preds[:-1]]
        # Additional assisted control, keeping the annotation roles explicit.
        # X has no outgoing effect. F advances by one formula marker.
        if r["spec"] == "X":
            continue
        if r["spec"] == "F":
            role = dec.ctx_after("¤", role)
        elif r["text"]:
            role = dec.ctx_after(r["text"], role)
        else:
            role = R[1]
    return results


def worker(rows):
    import htr.evaluate as E

    return replay_page(E._DEC, rows)


def distance(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        curr = [i]
        for j, y in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[-1] + 1, prev[j - 1] + int(x != y)))
        prev = curr
    return prev[-1]


def summarize(pages):
    tables = defaultdict(Counter)
    changes = []
    for page in pages:
        prev = "start"
        for r in page:
            if r["score"] or r["spec"] == "U":
                real = r["spec"] == "U"
                if real and r["ref"]:
                    raise ValueError("unexpected reference for U")
                for name, base in [(name, "blind") for name in NAMES[1:]] + [
                    ("known_roles", "known")
                ]:
                    a = r["hyps"][base].split()
                    b = r["hyps"][name].split()
                    tag = ("U" if real else "clean") + " " + name + " vs " + base
                    for key in [tag, tag + " after " + prev]:
                        t = tables[key]
                        t["rows"] += 1
                        t["changed"] += a != b
                        t["between_hypotheses_edits"] += distance(a, b)
                        if not real:
                            ref = r["ref"].split()
                            t["reference_tokens"] += len(ref)
                            e0, e1 = distance(a, ref), distance(b, ref)
                            t["errors_base"] += e0
                            t["errors_variant"] += e1
                            t["delta_errors"] += e1 - e0
                            t["rows_improved"] += e1 < e0
                            t["rows_harmed"] += e1 > e0
                if real and len(set(r["hyps"].values())) > 1:
                    changes.append({k: r[k] for k in ("page", "line", "hyps")})
            prev = r["spec"] or "unknown"
    for k, t in tables.items():
        if k.startswith("clean "):
            if abs(t["delta_errors"]) > t["between_hypotheses_edits"]:
                raise AssertionError(k)
            t["delta_wer_points"] = round(
                100 * t["delta_errors"] / max(1, t["reference_tokens"]), 3
            )
    return {
        "tables": dict(tables),
        "changed_untranscribed": changes,
        "decoder_calls": sum(r["calls"] for p in pages for r in p),
    }


def run(args):
    repo = Path("/project")
    sys.path[:0] = [str(repo / "scripts"), str(repo / "src")]
    import cv
    import cv_tune
    import htr.evaluate as E
    from htr.decode import decoder_settings

    folds = list(map(int, args.folds.split(",")))
    if not folds or len(folds) != len(set(folds)) or not set(folds) <= set(range(5)):
        raise ValueError("invalid folds")
    all_pages = []
    out = {"folds": {}}
    for k in folds:
        held = set(cv.fold(k)) | set(cv.test_pages())
        md = json.loads((args.readings / f"fold_{k}.json").read_text())
        model = Path(cv.MODELS) / f"{args.arm}_f{k}" / "last.pt"
        if (
            md["pages"] != cv.fold(k)
            or not md["blind"]
            or Path(md["model"]).resolve() != model.resolve()
        ):
            raise ValueError(f"fold {k}: require unmodified full blind arm")
        lm = md["lm"]
        if (
            cv.sha(f"{lm}/lm.pkl") != md["lm_sha"]
            or decoder_settings(lm) != md["decoder"]
        ):
            raise ValueError(f"fold {k}: LM or decoder mismatch")
        if md["code"] != cv.code_sha():
            raise ValueError("use the original code that created the reading")
        rows, scheme = cv_tune.fold_lps(args.arm, k)
        pg = defaultdict(list)
        for r in rows:
            pg[r["page"]].append(r)
        if set(pg) != set(cv.fold(k)):
            raise ValueError("incomplete frame data")
        for p, v in pg.items():
            obj = json.loads((args.readings / f"p{p:03d}.json").read_text())
            if (
                obj["page"] != f"p{p:03d}"
                or not obj["blind"]
                or obj["model"] != md["model"]
                or not held <= set(obj["heldout"])
                or len(v) != len(obj["lines"])
            ):
                raise ValueError(f"unverified page {p}")
            for r, l in zip(v, obj["lines"]):
                if (
                    r["line"] != l["line"]
                    or r["text"] != l["text"]
                    or r["score"] != bool(l["text"] and not l.get("approx"))
                    or "lm_text_ngram" in l
                ):
                    raise ValueError(f"reading row mismatch on page {p}")
                r.update(spec=l.get("spec"), stored=l["lm_text"])
        f = next(f for f in cv.load_folds()["folds"] if f["fold"] == k)
        if (
            sum(r["score"] for r in rows),
            sum(len(r["text"].split()) for r in rows if r["score"]),
        ) != (f["scored_lines"], f["scored_tokens"]):
            raise ValueError(f"scoring coverage mismatch: {k}")
        with Pool(
            min(args.workers, len(pg)), initializer=E._init, initargs=(lm, {}, scheme)
        ) as pool:
            result = pool.map(worker, pg.values())
        out["folds"][k] = summarize(result)
        all_pages.extend(result)
        print(f"fold {k}: all {len(rows)} blind rows match", flush=True)
    total = out["combined"] = summarize(all_pages)
    for name, row in total["tables"].items():
        if " after " not in name:
            print(name, dict(row))
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("arm")
    ap.add_argument("readings", type=Path)
    ap.add_argument("--folds", default="0,1")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", required=True, type=Path)
    run(ap.parse_args())
