"""Builds answer_v2.md, steps_v2.tsv, verdict_v2.tsv, changes_v2.tsv and checks/run_all.py from proof/ by named
replacements, so that everything not replaced here is unchanged."""
import os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(H, p), encoding="utf-8").read()


def wr(p, t):
    open(os.path.join(H, p), "w", encoding="utf-8").write(t)


def sub(t, pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (t.count(a), a[:60])
        t = t.replace(a, b)
    return t


a = rd("proof/answer.md")
i, j = a.index("*Analysis.* For the magnitudes"), a.index("**What rests on page 21.**")
k = a.index("## 4. What is used")
analysis = """*Analysis (S16).* The lecture has two forms of these axioms (p108 r17–r18 names both).

For the *real numbers* p. 13 lists as properties what p025 r13–r15 calls their axioms: 1) an addition, associative and commutative (r14); 2) M+N and M are different (r16); 3) if M, N are different, M+X = N or N+X = M has a solution (r17–r19); 4) there is a unit E (r22–r24). Take the map M → M+E. By 1) it is defined for every M and stays in the system. It is one-to-one: if M+X = N, then N+E = (M+E)+X by 1), which differs from M+E by 2). It omits E: M+E = E would be E+M = E, against 2). So the system is infinite in Dedekind's sense. Nor is it finite in the sense of counting: k things a₁,…,a_k would give the k1 different things E, a₁+E,…,a_k+E, against the independence of number from order, as above.

For the *magnitudes* of p. 9, axioms 1)–4) give the same with any magnitude β in place of E. But they do not say that there is a magnitude; the empty system satisfies them (K12). The lecture takes one, the "unit magnitude" from which p010 r03 starts. With it the system is infinite.

*Page 69 (S17)* says the same of "the axioms of analysis" and gives no reason; the reason is S16. That such a system is also *finished* lies, as for numbers, in asking for a system of things.

"""
rests = """**What rests on page 21.** R068 (p031 r09 itself repeats how a numeral is formed) and the first half of R058. The second half of R058, and R152, hold for any system satisfying the axioms, whether or not its things are figures. By Dedekind's definition they are free of page 21; the proof by counting is not, since p031 r15–r17 counts with the numerals 1, 11, …. It needs only numerals actually formed, not their totality.

"""
a = a[:i] + analysis + rests + a[k:]
a = sub(a, [
    ("I cite them as \"p020/p021 (text)\"; no reading there was checked.",
     "I cite them as \"p020/p021 (text)\"; no reading there was checked. The same holds of pages 5, 9, 10, 13 and 108, which I know only as read."),
    ("5. Space, motion and tones do not supply it (pp. 22–24); axiomatic geometry would be circular (p025 r03–r05). Hence C2; C3 is stated.",
     "5. (S8) Can the examples of p. 22 (line, motion, tones) supply it? Not from physics or sense perception (p023 r01–r02). For pure intuition the page does *not* deny it: that the infinite line is intuitively graspable is \"at the least very questionable and in need of discussion\", and the same is to be said of the tones (p024 r03–r07); besides, so special and disputed an evidence would be an unsatisfying basis for arithmetic (p024 r16–r20). Axiomatic geometry would be circular (p025 r03–r05). What is questionable and disputed is not self-evident (my link), and C2 claims no more. C3 is stated."),
    ("* Not proved anywhere here: sense (b).",
     "* In R152 for analysis: that the system is not empty. For the real numbers this is axiom 4) of p. 13; for magnitudes no axiom of p. 9 says it, and p010 r03 takes it for granted.\n* Not proved anywhere here: sense (b)."),
    ("Kept.\n\nNo hole was closed by a changed reading.",
     "Kept.\n6. *Argument:* does p. 24 deny an intuitive infinite, or doubt it? *Ink,* p024 r03.7–r03.9: the outlines of \"mindestens\" and \"sehr\" in the gallery, then that of \"Frage\" with a longer ending. *Result:* a doubt; S8 is corrected, the reading kept.\n7. *Argument:* does p. 69 speak of analysis at all? *Ink,* p069 r10.14: two dots, then the outline that stands for \"Analysis\" in p067 r18 and p068 r02. Kept.\n\nNo hole was closed by a changed reading."),
    ("the proof can now be given from the lecture's own pp. 31–33.",
     "the proof can now be given from the lecture's own pp. 31–33, with p. 13 (or a unit magnitude, p. 10) for analysis."),
    ("nothing here uses it.\n",
     "nothing here uses it. The ink of pages 9, 10 and 13. Two stronger statements are unproved: that intuition *cannot* supply the finished infinite (the page only doubts that it does), and that the totality of numerals cannot be derived from anything weaker (sense (b)).\n"),
    ("`checks/run_all.py`, ten lines, all finite cases",
     "`checks/run_all.py`, thirteen lines, all finite cases"),
])
a = a.rstrip() + " K11–K13 test S16 and S17; S8 is a report of the page and has no program.\n"
# shortened to keep the limit of words; the content of the rounds stays in changes_v2.tsv
b0, b1 = a.index("2. *Argument:* C2 would be reversed"), a.index("6. *Argument:* does p. 24")
a = a[:b0] + """2.–5. *Looked at and kept* (outlines in `changes_v2.tsv`): p025 r08.3 "eine", not "keine", which would reverse C2; p025 r09.10 "Gesamtheit"; p069 r11.1 "muss"; p031 r01 "Zu S. 21.!", so the insert belongs to p. 21.
""" + a[b1:]
a = sub(a, [
    (" Enlarged beside the penultimate sign of p030 r15 it is the same form. *Result:* I confirm the first reader's \"daraus\"; the text as handed on lacks it.", " It has the form of the penultimate sign of p030 r15. *Result:* \"daraus\", as the first reader; the text handed on lacks it."),
    (" That is a later reading (from memory: Kripke, 1960s).", " That is a later reading."),
    (", all finite cases (figures to 300 strokes, maps on up to 7 things, arrangements of up to 6, tables on up to 3); the general statements rest on the hand proofs.", ", all finite cases; the general statements rest on the hand proofs."),
    (" That page 69 gives no reason is the lecturer's omission; he probably takes it as known from pp. 25 and 33.", ""),
    ("*Page 69 (S17)* says the same of \"the axioms of analysis\" and gives no reason; the reason is S16.", "*Page 69 (S17)* says the same of the axioms of analysis; the reason is S16."),
    (" Its sentence on the ordinary digits is garbled as read; nothing here uses it.", ""),
    ("* X50 can be closed for the argument.\n", "* X50 can be closed for the argument, not for the ink.\n"),
])
r0, r1 = a.index("7. *Argument:* does p. 69"), a.index("No hole was closed")
a = a[:r0] + "\n" + a[r1:]
a = a.replace("lacks it.\n2.–5.", "lacks it.\n2.–5.").replace("Kept.\n\n\nNo hole", "Kept.\n\nNo hole")
a = sub(a, [
    ("p069 r11.1 \"muss\";", "p069 r10.14 \"Analysis\" and r11.1 \"muss\";"),
    ("* In R152 for analysis: that the system is not empty. For the real numbers this is axiom 4) of p. 13; for magnitudes no axiom of p. 9 says it, and p010 r03 takes it for granted.", "* In R152 for magnitudes: that there is one."),
    (" With it the system is infinite.", ""),
    (" That such a system is also *finished* lies, as for numbers, in asking for a system of things.", ""),
    (" By Dedekind's definition they are free of page 21; the proof by counting is not, since p031 r15–r17 counts with the numerals 1, 11, …. It needs only numerals actually formed, not their totality.", " By Dedekind's definition they are free of page 21; the proof by counting uses its numerals (p031 r15–r17), but not their totality."),
    ("; besides, so special and disputed an evidence would be an unsatisfying basis for arithmetic (p024 r16–r20)", "; so special and disputed an evidence would also be an unsatisfying basis for arithmetic (r16–r20)"),
    (", the outlines of \"mindestens\"", ", the outlines of \"mindestens\"") if False else ("the outlines of \"mindestens\" and \"sehr\" in the gallery, then that of \"Frage\" with a longer ending", "outlines of \"mindestens\" and \"sehr\", then of \"Frage\" with a longer ending"),
    (" (R069): contradiction. The proof of R069 is not circular.", " (R069): contradiction. R069 is not circular."),
    (", but their machine-read text is in `whole.md` (lines 562–617), so the construction need not be taken from the account. I cite them as \"p020/p021 (text)\"; no reading there was checked. The same holds of pages 5, 9, 10, 13 and 108, which I know only as read.", "; I cite their machine-read text in `whole.md` as \"p020/p021 (text)\". Pages 5, 9, 10, 13 and 108 are also known to me only as read."),
    (" K11–K13 test S16 and S17; S8 is a report of the page and has no program.", " K11–K13 test S16 and S17."),
    (" Comparison of numerals is on page 57.", " (Comparison: p. 57.)"),
    (" That is a later reading.", ""),
    ("**Open:** the ink of pages 20 and 21. The ink of pages 9, 10 and 13.", "**Open:** the ink of pages 9, 10, 13, 20 and 21."),
    ("lacks it.\n2.–5. *Looked", "lacks it.\n\n2.–5. *Looked"),
    ("belongs to p. 21.\n6. ", "belongs to p. 21.\n\n6. "),
])
wr("answer_v2.md", a)
print("answer_v2 words", len(a.split()))

new = {
 "S8": ["S8", "p022 r07-r19; p023 r01-r02; p024 r03-r07, r16-r20; p025 r03-r05",
  "The examples of the infinite (line, motion, tones) cannot be advanced from the standpoint of physics or of sense perception; for pure intuition it is at the least very questionable whether the infinite line is graspable, and the same is said of the tones; such special and disputed evidence would be an unsatisfying basis for arithmetic; appeal to axiomatic geometry would be circular.",
  "on the page", "- (the page doubts, it does not deny, that intuition supplies the finished infinite)", "not checked"],
 "S16": ["S16", "p013 r14-r24 with p025 r13-r15 (real numbers); p009 r11-r16 with p010 r03 (magnitudes); no photographs of p009, p010, p013",
  "Real numbers: by 1) (an addition, associative and commutative), 2) (M+N differs from M) and 3) (one of two different numbers is the other plus something), M -> M+E is a one-to-one map of the system into itself that omits the unit E, which exists by 4); so the system is infinite in Dedekind's sense, and k things in all would give k+1 different ones E, a_1+E, ..., a_k+E, against S12 and S13. Magnitudes: the same by 1)-4) of page 9 with any magnitude b for E, provided there is one, as the unit magnitude of page 10.",
  "supplied", "the argument is mine, the axioms and the unit are the lecture's; that 'an addition' is defined for all pairs, with its value in the system; for magnitudes, that there is one: no axiom of page 9 says it, page 10 r03 takes it; independence of number from order (S12, S13) and Dedekind's definition (page 33 r20-r21)", "program K09, K11, K12, K13; general case by hand"],
 "S17": ["S17", "p069 r10-r11",
  "The same, that the system must be actually infinite, is said of the axioms of analysis.",
  "on the page", "that no finite system satisfies them: S16, for the real numbers from their axioms alone (page 13), for magnitudes given a unit magnitude (page 10); that the system is finished lies in asking for a system of things (page 69 r10); no reason is given on the page", "program K11, K12; general case by hand"],
}
out = []
for l in rd("proof/steps.tsv").splitlines():
    if l.strip():
        lab = l.split("\t")[0]
        out.append("\t".join(new[lab]) if lab in new else l)
wr("steps_v2.tsv", "\n".join(out) + "\n")

v = sub(rd("proof/verdict.tsv"), [
    ("and follows, without the construction, from the independence of number from order (pages 31-32) or Dedekind's definition (page 33).",
     "and follows from the independence of number from order (pages 31-32, which counts with the numerals of page 21 but not with their totality) or, without the construction, by Dedekind's definition (page 33); for analysis it needs that the system is not empty (the unit of page 13, axiom 4, or the unit magnitude of page 10).")])
wr("verdict_v2.tsv", v)

c = rd("proof/changes.tsv").rstrip("\n") + "\n" + "\n".join("\t".join(x) for x in [
 ["024", "r03.7", "keep", "mindesten", "92", "The same outline as both gallery cuttings of 'mindestens': angular start, two loops, rising end stroke, here with a longer end.", "Part of the hedge: the page doubts, it does not deny."],
 ["024", "r03.8", "keep", "sehr", "95", "Small round loop with a short hooked stroke, as all three gallery cuttings and page 024 r16.6.", "Strengthens the doubt, still a doubt."],
 ["024", "r03.9", "keep", "fraglich", "85", "The long rising start and angular middle of 'Frage' (four gallery cuttings) with a longer ending; the word itself has no cutting.", "Whether the infinite line is graspable by intuition is questionable, so S8 may not say that intuition does not supply it."],
 ["069", "r10.14", "keep", "analysis", "93", "Two dots, then the outline of page 067 r18 and page 068 r02 (same word, dots included).", "Page 69 speaks of the axioms of analysis as well as of number theory."],
]) + "\n"
wr("changes_v2.tsv", c)

r = rd("proof/checks/run_all.py").rstrip("\n") + '''

# K11 the map x -> x+e (S16): over ALL associative commutative tables on 1-3 things with 'one of two different things is
#     the other plus something' (p013 no. 3, p009 no. 4), every failure of 'one-to-one' or of 'omits e' breaks 'x+y is not x'
#     at the very place the proof names
ok = True; seen = fails = 0
for n in (1, 2, 3):
    R = range(n)
    for t in it.product(R, repeat=n * n):
        ad = lambda x, y: t[x * n + y]
        if any(ad(x, y) != ad(y, x) for x in R for y in R):
            continue
        if any(ad(ad(x, y), z) != ad(x, ad(y, z)) for x in R for y in R for z in R):
            continue
        if any(x != y and not any(ad(y, c) == x or ad(x, c) == y for c in R) for x in R for y in R):
            continue
        seen += 1
        for e in R:
            for m in R:
                if ad(m, e) == e:                       # e not omitted: then e+m = e
                    fails += 1; ok &= ad(e, m) == e
                for x in R:
                    p = ad(m, x)                        # p = m+x, different from m
                    if p != m and ad(p, e) == ad(m, e):  # not one-to-one: then (m+e)+x = m+e
                        fails += 1; ok &= ad(ad(m, e), x) == ad(m, e)
report("K11", ok and seen > 0 and fails > 0, f"{seen} tables, {fails} failures of the map, each breaks 'x+y is not x' where the proof says")

# K12 a thing must exist: the empty system meets no. 1-4 of p. 9 and no. 1-3 of p. 13, but not 'there is a unit' (p. 13 no. 4)
def ax(n, t):
    R = range(n); ad = lambda x, y: t[x * n + y]
    return (all(ad(x, y) == ad(y, x) for x in R for y in R)
            and all(ad(ad(x, y), z) == ad(x, ad(y, z)) for x in R for y in R for z in R)
            and all(ad(x, y) != x for x in R for y in R)
            and all(x == y or any(ad(y, c) == x or ad(x, c) == y for c in R) for x in R for y in R))
empty = ax(0, ()); unit = any(True for _ in range(0))
some = sum(ax(n, t) for n in (1, 2, 3) for t in it.product(range(n), repeat=n * n))
report("K12", empty and not unit and some == 0, "the empty system meets the axioms without a unit; no table on 1-3 things does")

# K13 the k+1 things of S16 in a true case: positive fractions, E = 1; any k of them give k+1 different ones, E first
from fractions import Fraction as Fr
Q = sorted({Fr(p, q) for p in range(1, 6) for q in range(1, 4)})
ok = True; c = 0
for k in range(1, 5):
    for s in it.combinations(Q, k):
        ok &= len({Fr(1), *(x + 1 for x in s)}) == k + 1; c += 1
report("K13", ok, f"{c} finite sets of positive fractions, E and the a+E are always one more")
'''
wr("checks/run_all.py", r)
