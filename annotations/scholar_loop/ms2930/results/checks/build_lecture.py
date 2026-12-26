"""Writes corrections.tsv and lecture_v3.md.  lecture/lecture.md is copied; only the passages in COR are changed, then result and
slip numbers are put in after the anchors in TAG.  Every old passage and every anchor must occur exactly once."""
import re
src = open("lecture/lecture.md", encoding="utf8").read(); t = src
W, S, U = "the account is wrong", "the account is too strong", "undecided"
# (number, section, old passage, what the calculation shows, verdict, new passage)
COR = [
("K01", "B, Examples", "as transcribed one case is missing, and the inference by cases fails.", "c04:L09,L11: with two cases the inference is still valid; what is false is the premise that every triangle is acute or right-angled", W,
 "as transcribed one case is missing; the inference by cases is valid even then, but its premise is false, since obtuse triangles fall under neither case."),
("K02", "C1, Reduction to one axiom", "So any finite system containing K can be replaced by one axiom.", "c05:L61: a three-valued table keeps K and detachment but not 𝔊; the page claims only that 𝔊 yields the given formulas; X63", S,
 "So from one axiom one gets any finite number of given formulas. The converse, that the given formulas yield 𝔊, is not claimed and does not hold for every system containing K; it holds if the system is strong enough to derive 𝔊, as every complete one is."),
("K03", "C1, Reduction to one axiom", "[R] The long formula of page 016, r17–r22 is of this form;", "X49 with c04:L50: the outer form is 𝔊, but the formula in the place of 𝔉 is not built as page 17 prescribes; steps 1-4 of page 19 go through with it", S,
 "[R] The long formula of page 016, r17–r22 has the outer form of 𝔊, but what stands in it for 𝔉 is not built from two formulas 𝔄, 𝔅 as on page 017; the steps of page 019 yield K and this formula from it;"),
("K04", "C2", "this is said to hold with one exception, I 2.\n\n[W] **A point no single page shows.** The exception depends on which form of V 2 is taken.", "c06:L22,L24, X03: I 3 follows from I 1, I 4 and V 1-3 in 16 steps, then I 2 as well; both can be left out", W,
 "this is said to hold with one exception, I 2. The count is wrong: I 3 also depends on the others, for it follows from I 1, I 4 and V 1–3, and then so does I 2, so that both could be left out together.\n\n[W] **A point no single page shows.** That I 2 is dependent holds for one form of V 2 only."),
("K05", "D, Simple sentences", "[R] c08 shows that the claim needs \"independent\" axiom systems, and that a cycle of two elements unconnected with anything else is an exception.", "c08:L17,L18: 4180 closed systems on 1 to 4 elements, no exception to the sharp form", S,
 "[R] c08 shows that the claim needs \"independent\" axiom systems, and that a cycle of two elements unconnected with anything else is an exception. Sharp form: more than one independent axiom system exists exactly if there is a cycle of three or more elements, or a cycle of two connected with a further element (tested on all systems up to four elements; not proved)."),
("K06", "D, Abundance", "an independent inabundant axiom system exists, and abundant sentences can be avoided in proofs of inabundant ones. [R] Proofs, for finite systems, in c09.", "c09:L54 with c10:L06-L09, X40: right for finitely many elements, false for the first example of page 38", S,
 "an independent inabundant axiom system exists, and abundant sentences can be avoided in proofs of inabundant ones. [R] Proofs in c09, for systems with finitely many elements; the page does not state this condition, and the first example of page 038 shows that the first theorem needs it."),
("K07", "D, Abundance", "Then: any dependent system A, B, … in which A follows from B [doubt Q15] can be made independent trivially, by A, A→B; the second axiom is abundant.", "c09:L58, X41: of 1105 cases on two variables 434 become independent, 671 not, namely those in which B follows from the rest with A", S,
 "Then: a dependent system A, B, … in which A follows from B [doubt Q15] can be made independent trivially, by A, A→B; the second axiom is abundant. This needs two provisos which the page omits: A must not follow from the other axioms, nor B from them together with A."),
("K08", "E", "Three pairs yield nothing, since a middle term that is always fulfilled satisfies them.", "c12:L10,L14,L15: ten of the sixteen pairs fall away; the page writes three of them out; the reason needs A and B not empty, and one pair falls away for another reason", W,
 "Ten of the sixteen fall away. For the pairs he names, a middle term that is always fulfilled satisfies the premises, provided that A and B are not empty, which he does not say; the pair +(A&M), +(B&¬M) has a result, but not one of the wanted form."),
("K09", "E", "(page 097, r22–page 098, r07)", "c23 (method), c24:L01-L06: page 97 ends at r21", W, "(page 097, r12–r13, and page 098, r01–r07)"),
("K10", "G, Foundation", "The condition on a is shown necessary by a derivation of 0=1 (c15, page 060, r10–r19).", "c15:L16, X26: the example violates only one half of the condition; the other half is needed too, by a countermodel on two things", S,
 "The condition on a is shown necessary by a derivation of 0=1 (c15, page 060, r10–r19); the example concerns only the case that a stands in the other member. That a must not remain in 𝔅 either is stated on page 063 and is also necessary."),
("K11", "G, Theories", "with transitivity and irreflexivity derived; commutativity is not needed.", "c20:L05, X52: one thing with 0+0=0 satisfies the axioms, and there 0<0", W,
 "and transitivity is derived; commutativity is not needed. Irreflexivity is not derived and does not follow from these axioms: one thing with 0+0=0 satisfies them."),
("K12", "G, Two relations between formulas", "so parts of a formula may be replaced.", "c17:L54, X31: false without the condition that the parts are transformable into each other, which page 71 omits and page 65 has", S,
 "so a part of a formula may be replaced by one into which it is transformable (page 071, r05–r08 omits this condition; page 065 has it)."),
("K13", "G, The transformations", "distribution over & and ∨; forming the negation [doubt Q66].", "c19:L74, X27: (x)A(x) ∨ (x)B(x) has no prenex form with one letter; renaming is used on page 77", S,
 "distribution over & and ∨; forming the negation [doubt Q66]. The claim that these rules bring every formula to the normal form needs renaming as well, which is not in the list; page 059 has it and page 077 uses it."),
("K14", "H, Decidable cases (table)", "| ∀…∀ (n) | n-zählig identisch | c22, page 092, r01–r05 and page 093, r01–r06 |\n| ∃…∃ | 1-zählig identisch | page 093, r07–r18 |\n| ∀…∀ (m) ∃…∃ | m-zählig identisch | page 093, r19 ff., c23, page 094 |", "c22:L55, X19: the formula of page 93 r08 is one-fold identical and not valid, and its prenex form has all-signs only; r19-r23 is the example of the existence case", W,
 "| ∀…∀ (n) | n-zählig identisch [R217, R218] | c22, page 092, r01–r05 and page 093, r01–r12 |\n| ∃…∃ | 1-zählig identisch [R219] | page 093, r13–r23 |\n| ∀…∀ (m) ∃…∃ | m-zählig identisch [R220] | c23, page 094 |"),
("K15", "J 3", "so that both are formulas that may be *provable* (page 118).", "c28:L56: a formula can be satisfiable while the corresponding formula is not provable (satisfiable only in domains of two or more things)", S,
 "so that both are formulas that may be *provable* (page 118). Provability takes the place of satisfiability but does not mean the same: a formula that is satisfiable only in domains of two or more things gives an unprovable one."),
("K16", "J 5", "the induction in the last member is not tied to it, so that formula does not yet define countability. On page 121, r20–r22 a curly bracket after (Ex) runs to the end.", "c29:L43,L44,L45, X67: with induction from some thing, that thing is of itself the first; no exception among all relations on 1 to 4 things, and a general proof", W,
 "the induction in the last member is not tied to it. This is no error of content: if induction holds from some thing, that thing is of itself the one without predecessor, so the formula says the same as the later one. What the abbreviated row lacks is only the mention of a start; induction from *every* thing would be contradictory [S50]. On page 121, r20–r22 a curly bracket after (Ex) runs to the end."),
("K17", "J 5", "**So the correction goes through as written:** first element, successor and induction speak of the same x.", "c29:L44,L59,L60: right, but it makes explicit what follows anyway", S,
 "**So page 121 goes through as written:** first element, successor and induction speak of the same x. It makes the start explicit and corrects no error."),
("K18", "Slips, 120 r16-r17", "| 120 r16–r17 | first thing not bound throughout | real [answer Q85]; corrected by him on page 121 [answer Q87] |", "c29:L43-L45, X67", W,
 "| 120 r16–r17 [S50] | the start of the induction is not named | an abbreviation, no error of content [answer Q85]; explicit on page 121 [answer Q87] |"),
("K19", "Slips, 108 r03", "| 108 r03 | bracket after (z) | real; (z) must reach over the whole equivalence |", "c26:L22, X23: as bracketed the scheme gives the set of all things that do not contain themselves", S,
 "| 108 r03 [S44] | bracket after (z) | real, and not harmless: as bracketed the axiom is contradictory; (z) must reach over the whole equivalence |"),
("K20", "Slips, 022 r14", "| 022 r14 with r18–r20 | \"or also A→¬¬A\" beside the claim of dependence of I 2 | real, a looseness; see C2 |", "c06:L22,L23, X03, X04: two faults, not one", W,
 "| 022 r14 with r18–r21 [S05] | \"or also A→¬¬A\" beside the claim of dependence of I 2 | real, a looseness; see C2 |\n| 022 r20 [S04] | only one dependence claimed | wrong: I 3 depends as well; see C2 |"),
("K21", "Slips, 115 r06, r14", "| 115 r06, r14 | brackets | trivial |", "c28:L08,L09,L16: r06 is no formula as it stands, the letter for the predicate is missing", W,
 "| 115 r06 [S46] | a bare variable where the first conjunct should stand | real; r05 announces what is meant |\n| 115 r14 [S47] | a bracket | trivial |"),
]
rows = []
for k, sec, old, shows, ver, new in COR:
    assert t.count(old) == 1, (k, t.count(old))
    t = t.replace(old, new)
    one = lambda s: re.sub(r"\s*\n+\s*", " / ", s)
    rows.append([f"{sec} ({k})", one(old), shows, ver, one(new)])
rows.append(["Slips table as a whole (K22)", "22 rows", "slips.tsv: 55 faults, among them conditions on pp. 37, 47, 58, 69, 71, 79, 106, 124 and missing brackets on pp. 23, 40, 61, 72, 74, 96, 104, 105, 122", S, "the table lists the faults seen from the whole; the full list is slips.tsv, and the rows missing here are added below the table"])
with open("corrections.tsv", "w", encoding="utf8") as o:
    for r in rows: assert not any("\t" in c for c in r); o.write("\t".join(r) + "\n")
# anchors: (text, tags)
TAG = """
that of predicates of *one* subject (c02, page 005, r01–r04)|R002
only for true antecedent and false consequent|R003 R004
the first distributive law in full (c02, page 006, r12–r14)|R005 R006
two* distributive laws [doubt Q40]|R007
apply the distributive laws (c02, page 007, r08–r18)|R010 R011
is a disjunction of "field" conjunctions (page 008, r01–r20)|R013 R014
contain every variable in every member (c03, page 009)|R021
contains a variable together with its negation.|R018
distributing (page 010, r12–r13) [doubt Q42, Q43]|R025
consists of the missing members (page 010, r14–r18)|R026
is identically true (page 012, r02–r16)|R028
there belongs a principle of inference (r21) [doubt Q46]|R029
and the example goes through|R030
right-angled [doubt Q47]|R032
as A&B→C (c04, page 014, r10–r12) [doubt Q48]|R033
with the dual form (c04, page 015, r01–r11)|R035 S01
apply the inference schema (r13–r17)|R036
the third is dispensable|R037 R038
by the single formula (¬B→¬A)→(A→B) (c04, page 016, r10–r11) [doubt Q3]|R039
[T] Rules are sound (c05, page 017)|R042
from A and A|(B|C) infer C|R043
one gets both 𝔄 and 𝔅 (c05, page 018, r03–r18)|R044
one gets K and 𝔉 (page 019, r05–page 020, r06)|R045 S02
from one axiom one gets any finite number of given formulas|R046
the steps of page 019 yield K and this formula from it|R041
every identical formula is derivable. [R] c05 lists|R047
S I with rules for the connectives, S II and S III for → and ¬|R049 R050 R051
(K, the chain formula, Peirce's formula)|R052
* **I** 1 A→(B→A)|R053
that each formula be independent of the others|R055
I 3 also depends on the others|R057 S04
I 2 follows from the rest (c06)|R056
and refutes I 2 (I recomputed this)|S05
is an *eigentliche Implikationsformel*, a formula of implication proper (c06, page 023, r05–r14)|R058 S06
The formulas derivable from I are exactly these|R059 R060
gives no new formula in → alone (page 024, r05–r11)|R061
V does, for instance Peirce's formula|R062
[T] I–V yield all identical formulas (r13–r15; claimed)|R063
are not derivable from I–IV (r19–r28)|R064
on the basis of I (c07, page 026, r15–r33)|R067
V 2 and A→¬¬A can be exchanged|R066 R068 S07
II 3 can be replaced by A→(B→A&B) [doubt Q10]|R070
I 1 then becomes dispensable (page 028, r01–r08)|R071
are equivalent (r14–r22)|R073
there cannot be a stronger "or" beside the given one|R074
and the schema preserves this (c07, page 029)|R075
are enough (c08, page 030, r01)|R076
always take the distinguished value (c08, page 030, r02–r05)|R077
is added to the full system, every formula becomes derivable|R078 S08
there are only two classes of deductively equal formulas|R170
* For ∨: **yes** (c10, page 041, r02)|R101 S14
A rule with one more side premise would do (r03–r08)|R102
but II 3 fails for A=w, B=a, C=b, and the distributive laws fail for a, b, c|R103
with the two laws A∨¬A and A&¬A→f (page 041, r23–page 042, r01)|R104
With V, II 3 becomes derivable (page 042, r02–r03)|R105
yet II 3 still fails (r04–r14)|R106
So "in this respect there is no duality" (r19)|R107
The result needs group IV to be absent|S15
against the material −(p & −q) (page 042, r20–r24) [doubt Q54]|R108
if and only if it contains a cycle|R080 S09
which adds a superfluous element to the antecedent|R081
by the antecedents of minor premises|R082
or absorbed into the syllogism with the help of trivial minors|R084 R085 R086
can be given the same antecedent (c09, page 034)|R087
and one chain. **Place|-
an *eigentliche* formula of implication|R089 S10
so that all majors are axioms|R090
which gives one linear chain|R091
*Aristotelian* and *Goclenian*|R109 R110
on the example abcdghi→s|R111
by adding elements to the antecedent. Two theorems|-
by adding elements to the antecedent|R092
an independent inabundant axiom system exists|R093 S12
abundant sentences can be avoided in proofs of inabundant ones|R094
by A, A→B; the second axiom is abundant|R095 S13
*and* what the immediate inference gives [doubt Q17]|R096
any one can be left out if later ones are kept|R097
but not a₀…a₄→a₅ (page 039, r01–r19)|R098
from London follows (page 040, r01–r08)|R099
by giving up *abundance*? (r09–r14) [doubt Q20]|R100
+(A&B), +(A&¬B) (c11, page 046)|R113 R114
these to six (c12, page 047)|R116
which he does not say|S16
*barbara* and *darii* (page 048)|R117 S17
From these 15 moods follow by substitution and conversion|R118 R119 R120 R121 R122 S18
Aristotle's 19 (pages 048–050)|R115 R123
reduces everything to four rules (page 050, r25–page 051, r16)|R124 R125
is not the same letter (page 052, r01–r04)|R127
are taken from identical formulas (page 053, r16–page 054, r12)|R130
the rule is first and a formula corresponds to it (page 054, r09–r12)|R131
their simplified forms, and equality|R132 R133
Theorem: Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d)|R134
a and b must be exchanged as well|S19
but not one in the antecedent and not a negated one [doubt Q21]|R136
* (x)A(x)→A(a); rule: from 𝔄→𝔅(a) infer 𝔄→(x)𝔅(x)|R138 S20
from 𝔅(a)→𝔄 infer (Ex)𝔅(x)→𝔄|R142 S21
renaming; substitution without collisions|R140 R148
by a derivation of 0=1 (c15, page 060, r10–r19)|R143 S22
*Barbara* and *darii* are derived on page 061|R144 R145 S23
exchange of like quantifiers on page 062|R147
The schema holds with any other free variable and any other bound one|R154 S25
follows 𝔅~ℭ (page 066, r06) [doubt Q61]|R152
are taken from 𝔄(a)→𝔄(a) (page 067, r18) [doubt Q63]|R157
(x)A(x)→(Ex)A(x) is derivable|R159
(A→(Ex)B(x))→(Ex)(A→B(x)) is derived|R161
if 𝔄~𝔅 is derivable (c17, pages 070–071)|R167
by one into which it is transformable|R168 S28
Signs may be prefixed on both sides of an implication|R165 R166
and likewise A and ¬A (page 071, r15–r26)|R169 S29
*provided the axioms have no free variables* (page 090, r17–r18, and page 092, r17)|R214
quantifiers across &, ∨, →|R171 R172 R173 R174 R175 R176 S30
distribution of (x) over & and (Ex) over ∨|R178 R179 S31
being chosen because it can be dualised|R164 S27
∃x∃y over a disjunction|R181
¬∀x∃y𝔄 ~ ∃x¬∃y𝔄 [doubt Q65]|R183
by two ways of treating one example|R187
Important formulas on pages 077–078|R189 R190 R191 R194
six rules on page 079|R195
bring every formula to the normal form needs renaming as well|R196 S32
and transitivity is derived|R197
with which both are incident (page 081, r14) [doubt Q25]|R198
so 𝔄 and ¬𝔄 are not both derivable|R199
(1) Every derivable formula is so for every k (page 084, r02–r06) [doubt Q26]|R202
(2) What holds for k+1 holds for k (r07–r20)|R203
a relation that is irreflexive and transitive has a thing without successor|R205
its consequent false (page 087)|R206
of the number series (page 088, r03–r05)|R208
"identical in the finite" and "derivable" are known to be different|R207
(x)Φ(x) has *one* determinate value (c21, page 088, r09–r16) [doubt Q70]|R209
with & as intersection, ∨ as union|R210
𝔉 is valid exactly if ¬𝔉 is not satisfiable|R211
*can* always be put for the given ones (r17) [doubt Q72]|R215
lack x=y→(x=z→y=z)|R213 S33
| one-place predicates | reduction to ∀…∀∃|R226
| ∃∀ | Ackermann, see below|R230
is so in a domain of|-
are deductively equal, provided the letter A does not occur in 𝔄 [answer Q28]|R222
to the form ∃…∃∀…∀ for provability|R224 S35
dually to ∀…∀∃…∃ for satisfiability|R225
is not stated here, but on page 100|S36
it is so in a finite or countable one|R228
is a slip for "erfüllbar"|S37
with k letters, 2ᵏ things are enough (page 100, r09 ff.)|R229
this reduces the case to the one-place calculus|R230
that four is the exact bound|R231
that of r14 for at most two|R232
with the axioms of equality written out for the predicates that occur|R233
The page leaves this as a question to the class (r11–r13)|R234
the basic predicates being left variable [doubt Q29]|R235
is every formula valid in this sense provable? Open|R236
intersection proved from it|R237
; infinity; numbers as 0, (0), ((0)), …|R238 S38
as intersection of all sets with the property 𝔈|R239
induction (page 104, r19–r23)|R240 S39
every number differs from its successor|R241
by a basic relation Φ(a,b,c)|R243 S41
functions as sets of pairs|R244 S42
**Recursion theorem** (page 106)|R246
as the condition 𝔄(x,y,z) (page 107, r03) [doubt Q79]|R247
order, fractions, Dedekind cut (page 107)|R248 R249
replacement (page 108, r01–r04)|R250 S44
Groups: I sets (0, adjunction, union, power set, infinity)|R251
II pairs; III construction of Γ-things|R252 R253
belongs to a set (separation)|R254
belongs to a set (replacement)|R255 S45
the pair as the set {{x},{0,{y}}}|R256
identity by extensionality|R257
two further axioms made redundant|R258
one without and one with it (page 112, r12–r20)|R259
A occurring nowhere else, and back; likewise for (EX)|R260
one then gets (X)𝔄(X)→𝔄(A)|R261
Page 115 repeats the rules of page 079|R262 S46
adds exchange with individual quantifiers|R263 S47
says "our earlier lemma holds again"|R264
reflexivity, substitution and the equivalence with = are proved (c28, page 116)|R265 R266
passes to successors; induction and Z(a)&Sq(a,b)→Z(b) (page 117)|R267 R268
satisfiable (EX)(EY)𝔉(X,Y)|R269
Deductive equality becomes equivalence and can be dispensed with|R270
that is, the contradiction, are equivalent)|R273
in which everything has a successor; D2|R277
there is a one-to-one mapping on a proper part|R278
So page 121 goes through as written|R281
*Function*|R283
*existence of the sum* [doubt Q86]|R284
*Order* and at most countable order (page 122)|R286 S53
order, cut, continuity (c30, pages 122–124)|R291 S54
*chain* and, "herewith" [doubt Q90], "at most countable" (page 125)|R292 R293
Relations of predicates on page 123|R288
is it already provable on the first?|R276
so that it can be expressed without identity|R279
announces the equivalence of the definitions of infinity|R280
Dedekind's introduction of "<" by chains|S55
| 030 r13 |S08
| 031 r13–r16 |S09
| 035 r20 |S10
| 041–042 |S15
| 048 r18 |S17
| 056 r19 |S19
| 060 r06 |S21
| 060 r13–r15 |S22
| 071 r26 |S29
| 090 r06–r10 |S33
| 097 r05 |S36
| 099 r21 |S37
| 104 r10 |S38
| 105 r05 |R242 S40
| 105 r12 |S41
| 111 (IV 2) |S45
| 121 r22 |S53
| 124 r01 |S54
"""
bad = []; used = set(re.findall(r"\bR\d{3}\b", t))
for l in TAG.strip().split("\n"):
    a, _, tags = l.rpartition("|")
    if tags == "-": continue
    n = t.count(a)
    if n != 1: bad.append((n, a)); continue
    i = t.index(a) + len(a.rstrip()); g = "[" + ", ".join(tags.split()) + "]"
    t = t[:i] + " " + g + t[i:]
print("anchors not placed", len(bad)); print("\n".join(map(str, bad)))
slips = [l.rstrip("\n").split("\t") for l in open("slips.tsv", encoding="utf8")]; res = {l.split("\t")[0] for l in open("results.tsv", encoding="utf8")}
i = t.index("## The writer's slips, seen from the whole"); have = set(re.findall(r"S\d\d", t[i:]))
j = t.index("\n\n", t.rindex("| 124 r01 "))
new = [f"| {s[2].zfill(3) if s[2].isdigit() else s[2]} {s[3]} [{s[0]}] | {s[5].replace('|', chr(92) + '|')} | {s[4]}; {s[6].replace('|', chr(92) + '|')} |" for s in slips if s[0] not in have]
t = t[:j] + "\n\nAdded by the calculation (formulas in the syntax of the checker; full list in slips.tsv):\n\n| place | what stands there | kind; what would be right |\n|---|---|---|\n" + "\n".join(new) + t[j:]
t = t.replace("commentary on the whole lecture, second version", "commentary on the whole lecture, third version")
k = t.index("## Plan of the lecture")
t = t[:k] + "**What is new in the third version.** Thirty readers have since computed what the pages claim. [R017] refers to a line of results.tsv, [S03] to a fault of the paper in slips.tsv, X03 to a line of cross.tsv. The text is changed only where corrections.tsv requires it; what the calculation changed is told at the end. \"Proved\", \"tested up to n\" and \"sampled\" are kept apart in results.tsv; a number behind a sentence does not by itself say that the sentence is proved.\n\n" + t[k:]
t = t.rstrip("\n") + "\n\n" + open("checks/lecture_end.md", encoding="utf8").read()
R = set(re.findall(r"\bR\d{3}\b", t)); Sx = set(re.findall(r"\bS\d\d\b", t))
print("unknown numbers", (R - res), Sx - {s[0] for s in slips}); print("results cited", len(R), "of", len(res), "| slips cited", len(Sx & {s[0] for s in slips}), "of", len(slips))
q = lambda s: set(re.findall(r"\[(?:doubt|answer) Q[^\]]*\]", s)); print("marks lost", q(src) - q(t)); print("headings kept", [h for h in re.findall(r"^#+ .*", src, re.M)[1:] if h not in t])
print("words in the last section", len(open("checks/lecture_end.md", encoding="utf8").read().split()), "| corrections", len(rows))
open("lecture_v3.md", "w", encoding="utf8").write(t)
