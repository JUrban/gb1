# An offline search tool for a new scholar trial

Run from `advice/adviser/75-parallels` with Python 3.12. The kit is for the public 1929/30 experiment only. Its files stay outside Git. We did not change H62's rules or give its readers additional material.

## Prepare once on the host

I selected historical logic and arithmetic works relevant to these objections. These editions are search aids. The selection says nothing about which edition Bernays owned or used.

| Project Gutenberg text | Indexed units |
|---|---|
| [Whitehead and Russell, Principia Mathematica I](https://www.gutenberg.org/ebooks/78050) | 661 nonempty printed pages through 666 |
| [Russell, Introduction to Mathematical Philosophy](https://www.gutenberg.org/ebooks/41654) | pp. 1–205 |
| [Dedekind, Essays on the Theory of Numbers](https://www.gutenberg.org/ebooks/21016), Beman translation | numbered paragraphs 1–172 of the second essay |
| [Frege, Die Grundlagen der Arithmetik](https://www.gutenberg.org/ebooks/48312) | §§1–109 |
| [Couturat, The Algebra of Logic](https://www.gutenberg.org/ebooks/10836) | §§1–60 |

Place the original files listed in [books75.py](books75.py) together in a fresh directory. For example, where downloading these editions is permitted, run the following once. The builder checks SHA-256 before parsing. Gutenberg can update a file, especially the Frege plain text. Review any change before making a new snapshot.

```bash
set -eu
work=$(mktemp -d)
mkdir "$work/books"
python -B -c 'from books75 import SOURCES
for rel, _ in SOURCES.values():
    print(rel)' > "$work/paths"
while read -r rel; do
    curl -fsSL "https://www.gutenberg.org/$rel" -o "$work/books/${rel##*/}"
    sleep 2
done < "$work/paths"
python -I -B prepare75.py --books "$work/books" --out "$work/kit"
```

All following commands work without network access. The kit contains just `query.py` and `corpus.json`. The latter contains the public T/M rows and the book texts, including a view of TeX for formula checks. No logs, answers, tables, proposals from the reader, or referee reports go in the kit.

## At an objection

A host can generate a packet from the first four fields of a pending log entry. The line number is one-based. These commands exercise an actual stop and a supplied step.

```bash
data=../../../annotations/scholar_loop/ms2930
cut -f1-4 "$data/units/c23/page097/loop.tsv" > "$work/pending.tsv"
python -I -B "$work/kit/query.py" --log "$work/pending.tsv" --page 97 --key 5
python -I -B "$work/kit/query.py" --steps "$data/argue/g05/steps.tsv" --page 88 --key S12
```

For interactive use, a **new** trial can explicitly allow the supplied local program in its reader brief. Place the kit inside the permitted reader folder. A reader needs no repository access. Use `--page` for every page targeted by the question and `--row` to add immediate context from a single page. Omit `--row` to search a conjectured formula alone.

```bash
(
cd "$work/kit"
python -I -B query.py --page 79 --row r16 --ask 'Bindung or Bildung der Negation?'
python -I -B query.py --page 97 --ask '$(Ex) A(x) \vee (Ex) B(x)$'
python -I -B query.py --open Bernays:74
python -I -B query.py --laws
python -I -B query.py --open Principia:p.154
python -I -B query.py --page 121 --page 124 --book Russell --ask 'reflexive inductive multiplicative axiom'
python -I -B query.py --open Russell:p.128
python -I -B query.py --page 121 --page 124 --book Dedekind --ask 'simply infinite system chain'
python -I -B query.py --page 121 --page 124 --book Dedekind --ask 'number less than number greater'
python -I -B query.py --open 'Dedekind:§89'
)
```

The last three word queries were chosen by hand following the initial book leads. The Russell query returns pp. 126, 127 and 128. The Dedekind queries return §72 first and §89 second respectively. Book snippets omit math images and simplify TeX. Use `--open` to see the larger unit with available formula markup, then check the source. Never execute the TeX.

Suggested instruction for the new trial:

> Whenever the argument stops, write the competing readings or the missing step before looking for help. Record what you expect to see if each is right. Search both the manuscript and the books. Try the next worked example, an equivalent formula, or an older term from the first hit. Cite exact rows or numbered propositions. Try to make the step fail. Label separately what the page says, what a parallel supports and what you supplied. Go back to the image before changing any word. If both readings work or neither fits the marks, leave the question open.

## Reproduce the study

```bash
python -I -B test_parallel75.py -q
python -I -B replay75.py --books "$work/books" --out "$work/packets" > "$work/results.txt"
python -I -B scope75.py >> "$work/results.txt"
diff -u results.txt "$work/results.txt"
python -I -B "$work/kit/query.py" --log "$work/pending.tsv" --page 97 --key 5 > "$work/check.md"
diff -u "$work/packets/097.5.md" "$work/check.md"
```

Omit `--out` for just the measurements. The private output comprises 641 objection files (page and log line), seven agenda files and 89 proof step files. The split between initial and follow-up searches matters.

* **Initial.** The host calls `edition_rows` only on allowed pages and takes block D rows marked T (expert) or M (machine). It omits untranscribed placeholders. There are 2,497 rows. Search uses windows of four available rows, 2,140 in total. The five books yield 3,652 windows of up to 110 words at stride 75 within each unit. BM25 with unigrams and adjacent pairs, a small bilingual dictionary, question terms weighted twice the local terms, counts capped at two per component. The manuscript also uses TeX symbol four-grams at 0.28 weight. Complete marked strikes are stripped within a matched string. Page scores use the best window. Target pages never appear in ranked results. Global term statistics include all eligible pages.
* **Scoring.** The unit log query uses the question and rows within one of each named row. Only the scorer reads explicit citations in the answer. Count the first eligible page other than the target or one named in the question, deduplicating by source page, row and cited page. A dash in the rank table means outside the first ten. The agenda runs use section (b) of `open_v3.md` plus the named titles and statements from the original results table. Those can contain hints. The additional step queries use the assertion and unnamed principle for each supplied step or nonempty principle field. These are exploratory leads from an existing proof, excluded from citation scoring.
* **Exploratory.** Interleave the question ranking, proximity and row ranking, skipping duplicates. Display added German terminology matches separately. When a quantifier question or context occurs, inspect the next two page numbers for consecutive rows with disjunctions and a drop from at least two existential signs to one. If seen, try the two-branch formula and display the contrasting laws. Distribution vocabulary also triggers the latter. The limited parser checks the patterns of two unary predicates in numbered displays in *Principia*. It finds four propositions, three repeated in the summary. None of these follow-ups is credited in the initial ranks.
