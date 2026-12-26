# Page 96, r27.6: is the last letter v (written over c)?

**Outcome: the ink shows c, and no v over it.** The step needs v; so the c is a slip of the pen on the paper, to be corrected in a note, not in the reading.

## What each reading would mean

Write 𝔄, 𝔅, ℭ as on the page, with Sol for 𝔄 (for each parameter exactly one thing). The step goes from

- r26.4 (bracket after (Eb) supplied): (Ea)(Eb)(𝔄(a,u) & 𝔄(b,v) & (𝔅a → ℭ(a,b,v)))
- to r27: (Ea){𝔄(a,u) & (𝔅a → (Eb)(𝔄(b,v) & ℭ(a,b,x)))}, where x is the letter in question,
- and from there to r26.8/r28: (Ea)[𝔄(a,u) & (𝔅a → (v)(Eb)(𝔄(b,v) & ℭ(a,b,v)))].

**x = v.** Both steps are proved, for every domain.

1. r26.4 → r27. Let a₀, b₀ be the things the premiss gives. Then 𝔄(a₀,u); and if 𝔅a₀, then 𝔄(b₀,v) & ℭ(a₀,b₀,v). So a₀ serves for (Ea) and b₀ for (Eb). The propositional core is a tautology (K03). Sol is not used.
2. r27 (for every v) → goal. Let a₀ be the thing with 𝔄(a₀,u). Suppose 𝔅a₀, and let v₀ be arbitrary. r27 at v₀ gives a₁ with 𝔄(a₁,u), and by uniqueness a₁ = a₀. So there is b₁ with 𝔄(b₁,v₀) & ℭ(a₀,b₁,v₀). As v₀ was arbitrary, (v) may be put before (Eb). The propositional core is a tautology (K07).

**x = c.** The first step fails, even with Sol and with the premiss for every v. Countermodel (K01): things 0, 1; 𝔄(a,u) only for a = 1; 𝔄(b,z) exactly for (0,1) and (1,0); 𝔅 only for 1; ℭ exactly for (1,0,1) and (1,1,0); v = 1, c = 0. The premiss holds for v = 0 and v = 1. The conclusion would need ℭ(1,0,0), which is false. Nor does the goal follow from r27 with c (K05).

So the mathematics wants v. That is only the reason to look.

## The ink

Cuttings: `checks/crops.png`, `checks/crops2.png` (made by `checks/crops.py`, `checks/crops2.py`).

*The sign.* A thick slanting shaft rises from lower left to upper right. At its top it turns into a short flag that goes down and to the right and ends in a small point. At its bottom a short thick foot goes to the right. Between flag and foot is a gap, and the sign is **open to the right**. On the upper left it is closed by the shaft.

*The letter c on this page* (r18, r22, r24, five times in r29). The same three parts: slanting shaft, flag at the head turned down to the right, short foot. The c of 𝔄(c,u) in r29, one line below, and the c in "(Ec)" there have the same flag and the same gap.

*The letter v on this page* (r25 several times, r26 twice, r27 two signs earlier, r28). Left stroke down, a turn at the bottom, a right arm rising free: **open at the top**. No v here has a flag at the head or a gap on the right side.

*Is it a v over a c?* In a v written over a c, an arm would have to run from the foot up to the right and close the gap. The gap is clear paper, with no stroke crossing it. The "arm" of the earlier descriptions is the head of the c, and its "dot" is the end of the flag. The thickness is no sign of a correction: the pen floods in the whole row (the a, the foot of the b, the end of the bracket just after), and the c in r29 has an equally filled foot.

Hence one reading: c. What remains uncertain is only that a filled sign in a photograph of this size could hide a first stroke; a better photograph could show that, but nothing visible speaks for it.

## Consequence

- The reading of r27.6 stays as it is, with c. The proposal "v" (first reader and ledger reader, both "open") should be dropped from the readings and put in the edition as a note: "ℭ a,b,c on the paper; read ℭ a,b,v, as in r26 and r28".
- Ledger lines L48, L49: no longer "open". L48 *fails on the paper* (slip of the pen); L49 is the corrected formula.
- R223 keeps its status, `proved on the page with a repair`. The repair now has two parts, both slips: the bracket pair in r26.4 and the last letter of r27.6. The note "ink open" falls away, and so does "2 things only" for r26.4 → r27 → r28, which K03 and K07 prove for every domain. I did not redo r25, r29 or the other ledger lines.
- Why c came to his pen cannot be known; c is the letter of r22–r24 and of the next line, r29.

## What rests on what

K01, K04 and K05 are refutations by program. K02 and K06 are samples up to two things. K03 and K07 check the propositional core of the two proofs; the choice of witnesses and the use of uniqueness are my argument above. The reading rests on my eye alone.
