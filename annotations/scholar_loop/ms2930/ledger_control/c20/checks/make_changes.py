import os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def w(p, rows): open(os.path.join(B, p, "changes.tsv"), "w").write("".join("\t".join(r) + "\n" for r in rows))
w("page081", [("r14.1", "doubt", r"$(x)(y)({\it Pu}(x)\,\&\,{\it Pu}(y) \seq (Ez)({\it Inc}(x,z)\,\&\,{\it Inc}(y,z)))$", "98",
  "second predicate is the same P with a small u as the first, without the open looped G of the row above; in the quantifier a z with two level strokes, no crossing as in x; two closing brackets at the end", "L17")])
w("page083", [
 ("r07.2", "doubt", r"beispiel: $(Ex)(y)A(x,y) \to (y)(Ex)A(x,y)$", "97", "after the colon a struck (x), then the formula in clear ordinary signs, last bracket at the edge of the leaf; the row note says it was not transcribed", "L31, L32"),
 ("r12.1", "change", r"$\overline{A_1 \& A_2} \sim \overline{A_1} \vee \overline{A_2}$", "98", "under the long bar a looped & with a tail to the right; on the right side of the same row a plain open v", "L36"),
 ("r17.1", "doubt", r"$A_1\,\&\,A_2 \seq A_1$", "97", "between the letters the looped & with crossing tail, as in the struck formula to its left; no open v", "L40"),
 ("r18.1", "doubt", r"$A_1\,\&\,A_2 \seq A_2$", "97", "same looped & as in the row above", "L41")])
