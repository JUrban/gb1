# Which A can we replace?

[The two original comparisons](../37-unlabelled/visual.md) · [predictions](plan.md) · [checks on the photos](outcome.md) · [finite witnesses](checks.json).

**The reader needs to distinguish an actual letter from a place to put a formula.** I would transcribe 114.07 as **𝔄 → 𝔅(A)** and 114.09 as **𝔄 → (X)𝔅(X)**. Keep the two styles of capital A. In the first line the oval shape before the arrow is very different from the crossed letter to its right. On 115.14 I expected nested parentheses in **𝔄(A(a))**. There is a gap and only the inner pair. The existing note is right to give **𝔄 A(a)**. That leaves a distinction between the signs on the page and the notation one might supply when explaining them.

## The link to the earlier lectures

[The machine reading of 114.08](../../../edition/pages/p114.md) suggests *und kommt A nur an der Argumentstelle vor*. Compare [60.09](../../../edition/pages/p060.md) on the lower-case a in the rule for an existential quantifier. There Bernays tests omitting the side condition by putting 1 and 0 in different positions of the symmetry law for equality. Here one can test the temptation to read a plain A to the left of the arrow. Start with A → A. If that first A were allowed to depend on the very letter we bind, we could conclude A → (X)X. The premise is valid but the conclusion fails when A is true and X ranges over both truth values. There are two failures in the 16 pairs of unary Boolean contexts, neither with a constant antecedent.

In **114.12–16** the schema 𝔄(A) can be instantiated from a universal and used to introduce an existential. At **115.10–12** (X)𝔄(X) gives 𝔄(A). Substitute A(a) in that position. Generalise first on the individual and then on the predicate, obtaining **(X)(x)𝔄(X(x))**. At **115.14–15** take the opposite order and get **(x)(X)𝔄(X(x))**. The formula at 115.13 using A → A is a concrete witness. This interpretation needs fresh letters and capture-free substitution. An editor can distinguish the schema from the substitution instance without claiming that the metalanguage is part of the written formula.

The [visual link to 93.17](../../../annotations/align/p093.txt) really covers x)𝔄(. There we have **𝔄(x,x)**, two individual places. In **115.11** the first argument stroke after the match is the crossed capital A with its own argument x. The following lines supply a reason to take the letter type seriously. Among the 256 Boolean tables on two individuals and four predicates, swapping two universals never changes the value. With one universal and one existential, interchanging their order changes it in 50 cases. This is a finite illustration of why the phrase ending on 115.16 is specifically about *Allzeichen*.

## The hard right side of 115.06

Read [74.06](../../../annotations/align/p074.txt) and **both adjoining laws on [76.26–27](../../../annotations/align/p076.txt)** before expanding the formula in [115.06](../../../annotations/align/p115.txt). Bernays had already distributed the universal quantifier across a conjunction and the existential across a disjunction. The words immediately above and below 115.06 do this again. See the [repeated quantifier outline](../39-zahlsein/README.md). My reconstruction of the intended law is

> (X)(𝔄(X) & 𝔅(X)) ∼ ((X)𝔄(X) & (X)𝔅(X)).

On 74.06 even the second small (x) looks compressed. On 115.06 the first quantifier on the right seems to precede an opening bracket and the second X lacks clear enclosing parentheses. The two closes at the end are conspicuous. I would offer this expansion separately. The law and all the neighbouring formulas cannot establish the exact position of those strokes. On two elements each of the two opposite distribution laws fails twice in 16 cases. The failures use complementary singletons.

## Put the bracketed passage where its argument is needed

I read the pencil arrows on [116](../../../edition/pages/p116.md) as instructions to continue the main proof with 10 and come back to 05–09 from 15. Let E(a,b) abbreviate (X)(X(a) → X(b)).

1. From a=b obtain E(a,b). On 116.03 read **X(b)** above the cancellation. At 116.10 instantiate E(a,b) at A. For A(c) substitute **a=c** at 116.12. This gives **E(a,b) → (a=a → a=b)**, so E(a,b) suffices for equality. Now the biconditional of 116.15 can become a definition.
2. Why was a one-way implication enough? The bracketed argument takes the contrapositive, then uses a negative predicate in place of A, yielding the reverse implication. This works when the permitted class allows complementation. With all singleton tests in three elements the relation also singles out the diagonal. With constant predicates alone it accepts all six unequal ordered pairs. A single nonconstant test can even give an asymmetric relation. An intended interpretation of the quantifier matters here.
3. **117.02** announces a similar procedure for Dedekind. Bind A over all predicates in the induction scheme to define Z(a). The [proposed word *Zahlseins*](../39-zahlsein/README.md) follows. As a finite check on the definition alone, for each of the 512 binary relations on three elements, intersect all successor-closed sets containing zero. The result always equals the vertices reachable from zero. On four points with edges 0→1→2 it excludes 3. These finite graphs illustrate the definition and do not claim to satisfy the whole system of number axioms.

[bind.py](bind.py) evaluates these readings on the stated finite domains. It reads no transcriptions and cannot resolve an abbreviation. The calculations also show why one should preserve the disputed literal reading as well as a proposed expansion. At 115.14 they differ.

```bash
python -B -m unittest -v
python -B bind.py | diff -u checks.json -
```

**Short check for the editor.** On the rectified colour originals, compare 114.07 with 114.12, then 115.11 with 115.14. Count just the strokes crossing the capital letters and the opening and closing parentheses. Save that account before introducing the two orders of binding. For 115.06 let a second reader see the distribution laws on 74 and 76 only after the literal reading. No held-out page is needed.
