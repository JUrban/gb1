"""Builds steps_v2, mend, verdict_v2, changes_v2 and checks/run_all.py from the files handed in, changing only what is named here."""
import os
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(T, p), encoding="utf-8").read()
def wr(p, s): open(os.path.join(T, p), "w", encoding="utf-8").write(s)

new = {
"S8": ["p65 r10-r14",
  "The page: with these stipulations neither (Ex)not-P or (x)P, nor (x)not-P or (Ex)P, can be inferred. For finitely admitted forms of inference and arbitrary P this follows from S12 (principle F): in the model of S14 neither member of the first alternative holds at the first stage; in its mirror image (first a thing without P, later another with P) neither member of the second does.",
  "the refusal: on the page; the proof: supplied",
  "S12 and the two models; the stipulations of S6 and S7 only abbreviate and add no premise. 'May not presuppose' (S6, S7) alone would not give it",
  "small cases K04, K11"],
"S9": ["p65 r15; struck: r14 (beginning), r19-r20",
  "The page: that means the law of double negation no longer holds. This is true of plain denial (not-A: A is excluded): in the mirror model of S8 not-not-(Ex)P holds at the first stage and (Ex)P does not, so by S12 'from not-not-A infer A' is no finitely admitted form. It is false of the stipulated opposites: applied twice they turn (x)P into (x)not-not-P and (Ex)P into (Ex)not-not-P, which for settled P are (x)P and (Ex)P again.",
  "the sentence: on the page; the restriction to plain denial and the proof: supplied",
  "S12 and the mirror model; P settled, for the second half only. The struck r19-r20 states the link to S8 (excluded middle and double negation equivalent if the law of contradiction is presupposed); as general laws of plain denial they are, but the proof does not use this",
  "small cases K12, K13, K14"],
"S18": ["-",
  "For settled P: if one grants (i) that the denial of (x)P makes a search for the exception end, and (ii) that a search which ends is already a 'there is', one has granted the step from the denial to (Ex)not-P. So whoever refuses the step refuses (i) or (ii); refusing (i) need involve no demand for a bound.",
  "supplied",
  "nothing beyond (i) and (ii), which are named as conditions and not asserted; (i) is Markov's principle (from memory)",
  "program K15; K09 for the missing bound"],
}
out = []
for l in rd("proof/steps.tsv").rstrip("\n").split("\n"):
    k = l.split("\t")[0]
    out.append("\t".join([k] + new[k]) if k in new else l)
wr("steps_v2.tsv", "\n".join(out) + "\n")

mend = [
["S8", "mended", "S12 (F), the model of S14 for the first alternative and its mirror image, written out, for the second; S6 and S7 only for what the alternatives abbreviate", "yes", "K11",
 "That whatever is finitely inferred is true in every staged model, together with a model for each of the two alternatives in which neither member holds.", "as reported", "supplied"],
["S9", "corrected", "S12 (F) and the mirror model of S8, for plain denial only; the stipulated opposites unfolded, for the second half; the struck r19-r20 only as the writer's own link to S8", "yes", "K12, K13, K14",
 "That the denial applied twice is the plain one and not the stipulated opposite, and that the form then fails in a staged model (F); the link between the two laws is in the struck rows, the restriction to plain denial was not found in the notebook.", "as reported",
 "supplied (only the link to excluded middle is written, struck: page: p065 r19-r20)"],
["S18", "corrected", "two conditions named in the step: the denial makes the search end; a search that ends counts as 'there is'", "no", "K15",
 "That everyone who refuses the step grants that the search ends; this is not so, therefore the 'only if' is given up for 'refuses one of the two conditions'.", "no rows", "supplied"],
]
wr("mend.tsv", "\n".join("\t".join(m) for m in mend) + "\n")

v = rd("proof/verdict.tsv").rstrip("\n").split("\t")
assert v[6] == "10"
v[6] = "15"
v[7] = ("The refusals of the counterexample and of the two alternatives become a proof once one adds that finitely admitted forms of inference preserve truth in staged models; "
        "with the same principle double negation fails for plain denial, while for the stipulated opposites (P settled) the page's sentence on it is false; "
        "the lecture supports this half (pages 61, 65) without stating it, and the full identification of finite reasoning with the models is neither stated nor needed.")
wr("verdict_v2.tsv", "\t".join(v) + "\n")

ch = [
["065", "r10.13", "change", "können:", "75", "two dots, one above the other and slightly slanted, after the arch of 'können'; r13 ends in a clearer colon", "the formula of r11 is what cannot be inferred; the step S8 does not depend on it"],
["065", "r10.11", "keep", "nicht", "95", "bare slanting stroke before 'schliessen'", "the first alternative is refused"],
["065", "r13.5", "keep", "nicht", "95", "bare slanting stroke before 'schliessen'", "the second alternative is refused"],
["065", "r11 (struck beginning)", "keep", "struck: (x) with two bars, P(x), arrow, (x)P(x)", "90", "two parallel bars over (x), arrow, second (x)P(x) without a bar, all under the zigzag of the deletion", "double negation stood here before the alternative; whether plain or stipulated the row does not say"],
["065", "r14 (struck beginning)", "keep", "struck: (Ex) with two bars, P(x), arrow, (Ex)P(x)", "92", "two parallel bars over (Ex), arrow, second (Ex)P(x) without a bar, all under the zigzag of the deletion", "the instance of double negation that fails for plain denial"],
["065", "r20.2", "keep", "struck: doppelten", "90", "d with looped p below the line and long up-stroke, as in r15.12", "the struck note is about double negation; it states the link to excluded middle"],
]
wr("changes_v2.tsv", rd("proof/changes.tsv").rstrip("\n") + "\n" + "\n".join("\t".join(c) for c in ch) + "\n")

p = rd("proof/checks/run_all.py")
a = "So the step is refused only if 'there is' asks more than an unbounded search"
b = "sys.exit(0 if all(OUT) else 1)"
assert p.count(a) == 1 and p.count(b) == 1
p = p.replace(a, "(exceptions are given here, so that the search ends is not tested)")
p = p.replace(b, '''
# ---- added after the referee: S8, S9, S18 ----
UP2 = [[0, 1], [1]]
D2 = [frozenset({0}), frozenset({0, 1})]
FIRST = {"P": {(0, 0), (1, 0)}}      # S14: first a thing with P, later another without
MIRROR = {"P": {(1, 1)}}             # first a thing without P, later another with P
def at(s, w, I): return force(parse(s), w, UP2, D2, I, {})
SETTLED = "all x. (P(x) | ~P(x))"

say("K11", not at(EN, 0, FIRST) and not at(ALL, 0, FIRST) and not at(f"{EN} | {ALL}", 0, FIRST) and at(SETTLED, 0, FIRST)
    and not at(AN, 0, MIRROR) and not at(EX, 0, MIRROR) and not at(f"{AN} | {EX}", 0, MIRROR) and at(SETTLED, 0, MIRROR),
    "S8: in the model of S14 neither (Ex)not-P nor (x)P, in its mirror image neither (x)not-P nor (Ex)P, at the first stage; P settled in both")

say("K12", at(f"~~{EX}", 0, MIRROR) and not at(EX, 0, MIRROR) and not at(f"~{EX}", 0, MIRROR)
    and holds(f"~~{ALL} -> {ALL}", decidable=True),
    "S9, plain denial: in the mirror model not-not-(Ex)P holds and (Ex)P does not; for (x)P and settled P the same search finds no countermodel, so the failure is at 'there is'")

tw = {F: stip(parse(f"~~{F}")) for F in (ALL, EX)}
say("K13", tw[ALL] == parse("all x. ~~P(x)") and tw[EX] == parse("ex x. ~~P(x)")
    and all(counter(("iff", tw[F], parse(F)), decidable=True) is None for F in (ALL, EX))
    and counter(("imp", tw[EX], parse(EX))) is not None,
    "S9, stipulated opposites: twice gives (x)not-not-P and (Ex)not-not-P, equivalent to the statement for settled P; refused if P is not settled, so the condition is needed")

same, split = True, False
for ups, top, imp in kripke.heyting(4):
    neg = lambda a: imp(a, frozenset())
    lem, dn = all(a | neg(a) == top for a in ups), all(neg(neg(a)) <= a for a in ups)
    same &= lem == dn; split |= not lem
say("K14", same and split and at(f"~~({AN} | {EX})", 0, MIRROR) and holds(f"{AN} -> ~{EX}") and holds(f"~{EX} -> {AN}"),
    "struck p65 r19-r20: as general laws of plain denial excluded middle and double negation hold in the same orders of truth values (up to 4 points) and fail in some; (x)not-P is the plain denial of (Ex)P")

# K15: D = the denial, E = the search ends, T = 'there is'
rows = list(itertools.product((False, True), repeat=3))
both = all((not d) or t for d, e, t in rows if ((not d) or e) and ((not e) or t))
one = [any(d and not t for d, e, t in rows if c(d, e, t)) for c in (lambda d, e, t: (not d) or e, lambda d, e, t: (not e) or t)]
ends_now = any((0, x) not in FIRST["P"] for x in D2[0])
say("K15", both and all(one) and at(f"~{ALL}", 0, FIRST) and at(SETTLED, 0, FIRST) and not ends_now,
    "S18: (i) and (ii) together give the step, neither alone does; in the model of S14 (x)P is denied, P settled, and the search through the things present ends at no exception: (i) refused with no word of a bound")
sys.exit(0 if all(OUT) else 1)''')
wr("checks/run_all.py", p)
