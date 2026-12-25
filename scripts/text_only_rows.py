"""H19d: the 66 places of the reversed control as text only, once inside the chain's rows, once inside the transcription's.
usage: h19d_build.py OUT
Research script as run on 25 Dec 2026 (notebook H19d); reads the held-back key of the 66 places."""
import collections, json, os, re, sys, shutil
sys.path[:0] = ["/project/scripts", "/project/src"]
import cv
from look_again import load_answers
from correct import pairs
from htr.charset import normalize
S = "/tmp/claude-1001/s/330651796628/scratchpad"; out_dir = sys.argv[1]
clean = lambda t: " ".join(normalize(t).split()); wd = lambda t: re.sub(r"[^a-zäöü0-9]", "", t)
K = json.load(open(S + "/h2/h1r_key/KEY.json", encoding="utf-8")); L = cv.arm_lines("a1_lmb"); OUT = {}; REF = {}
for k in (1, 2):
    a1, _ = load_answers([f"/project/data/correct/a1_lmb/text_v1_opus/f{k}"]); a2, _ = load_answers([f"/project/data/correct/a1_lmb/look_v1_opus/f{k}"])
    for key, r in sorted(L[k][1].items()):
        k2 = (key[0], int(key[1])); first = (r.get("lm_text") or "").split(); v1, v2 = a1.get(k2) or {}, a2.get(k2)
        now = clean(v1.get("strict") or " ".join(first)).split(); fin = clean(v2["final"]).split() if v2 and (v2.get("final") or "").strip() else None
        OUT[k2] = fin if fin is not None else now; REF[k2] = r["text"].split()
BRIEF = """# Which word stands here?  (from the text alone)

Lecture notes on mathematical logic (Göttingen, about 1930), written in German in shorthand.  Two readers have read
them independently of each other.  `items.tsv` lists places where their readings differ.  **You have no
photograph**: only what was typed.

`items.tsv` is tab-separated with a header line.  One line per place: its number; the row above; the row itself as
one reader has it, with the place marked `____`; the row below; the two candidate words **A** and **B** (lower
case, ss for ß).  `¤` stands for a formula.  A row above or below can be empty, and it need not continue the
sentence (headings, margins).

For every place say which of the two words more likely stands at `____`, judging by the sentence, German grammar
and usage, and the subject.  Nobody has told you which reader is the better one.

Write `answers.tsv` in this folder (the folder that holds this file), tab-separated, one line per place, no header:

    place <TAB> choice <TAB> certainty 0-100 <TAB> your reason, in a few words

* `choice`: `A`, `B`; `same` if the two words differ only in an ending or an umlaut and the text does not decide
  between them; `?` if the text gives you nothing to choose by.
* `certainty`: a whole number, your probability that the choice is right.

Answer every place.

Open nothing outside this folder.  No network, no sub-agents, no changes to anything but `answers.tsv`.  Never
leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.
"""
shutil.rmtree(out_dir, ignore_errors=True); T = collections.Counter()
for name in ("chain", "transcription"):
    os.makedirs(f"{out_dir}/{name}"); open(f"{out_dir}/{name}/BRIEF.md", "w", encoding="utf-8").write(BRIEF)
    with open(f"{out_dir}/{name}/items.tsv", "w", encoding="utf-8") as f:
        f.write("place\trow above\tthe row\trow below\tA\tB\n")
        for it in K:
            k2 = (it["page"], it["row"]); j = it["nth"] - 1; out, ref = OUT[k2], REF[k2]
            assert wd(out[j]) == it["hyp"], (it["id"], out[j], it["hyp"])
            if name == "chain":
                rows = OUT; i = j; toks = out
            else:
                m = {b: a for a, b in pairs(ref, out) if a is not None and b is not None}; i = m.get(j); rows = REF; toks = ref
                assert i is not None and wd(ref[i]) == it["ref"], (it["id"], i)
            row = " ".join("____" if t == i else w for t, w in enumerate(toks))
            ab, be = " ".join(rows.get((k2[0], k2[1] - 1), [])), " ".join(rows.get((k2[0], k2[1] + 1), []))
            T[(name, "row above", bool(ab))] += 1
            f.write(f"{it['id']}\t{ab}\t{row}\t{be}\t{it['cand']['A']}\t{it['cand']['B']}\n")
print(dict(T))
