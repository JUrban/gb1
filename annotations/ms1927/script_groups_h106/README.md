# The same cuttings before a reader of the other make (H106)

**Both readers, shown no typing, set the same four of the six disputed formulas apart from both known
shapes of the capital; asked for a script, one reader names them German and the other Latin.  By the
registered rule the name stays open and the six rows stay marked as doubtful.**

[H105](../script_groups_h105/README.md) had one reader (`claude-opus-5-6`) sort 25 cuttings by the shape of
one capital with no typed candidate shown.  Here a reader of the other make (`claude-sonnet-5-6`, one
sitting) got the same packet, file for file, and nothing of the first reader's answers.

| | H105 (Opus) | H106 (Sonnet) |
|---|---|---|
| the name in Latin letters by both typists (6) answered `latin` | 5 | 5 |
| single Latin capitals (5) answered `latin` | 5 | 5 |
| single German capitals (6) answered `german` | 6 | 6 |
| repeats (2) answered like their first showing | 2 | 2 |
| gate | met | met |
| groups made before the examples were opened | 3 | 4 |
| items in groups that hold no known item | 6 | 6, **the same six** (4 of the asked, both repeats) |
| the six asked formulas: `german` / `latin` / `cannot tell` | 5 / 0 / 1 | 1 / 4 / 1 |
| of them with certainty 80 or more | 1 `german` | 1 `german`, 1 `latin` |

* **Where the two agree.**  On all 17 known items they give the same answer.  That includes the one known
  item neither answers as known: a formula on another page in which both typists have the name in Latin
  letters; both readers put its capital with the German shape (certainty 95 and 90).  And each reader, not
  told that anything might be corrected, put the same four asked formulas (and their two repeats) into
  groups of their own.
* **Where they differ.**  At those four formulas, when a script has to be named: the first reader `german`
  three times and `cannot tell` once, the second `latin` three times and `cannot tell` once.  Of the other
  two asked formulas, which each reader put with a known shape, one is `german` for both (95 and 82); the
  other is `german` (72) for the first and `latin` (82) for the second.  The first reader's closing message
  describes that one as a struck name in one shape with a replacement above it in the other; if the
  second reader named the struck one, the two do not contradict each other there.  (The second reader's
  notes are in `answers.tsv`; I have not read them, the page being inside a held-back block.)
* **What this says about the earlier rounds.**  With both typings in front of them the two makes had
  chosen the same way round: Opus the German letters ([H99](../arbiter_ink_h99/README.md)), Sonnet the Latin
  ones ([H103](../arbiter_ink_h103/README.md)).  It was not only the typing shown that pulled them apart:
  without any typing each make still names the script it named before, at the capitals that both see are
  not plain.  The first reader's account of these capitals is one script written over the other.  If so,
  both typings are right about a layer, and which layer is the writer's last word is a question of the
  stroke order that neither reader settles.
* **One formula has a plain German capital for both readers** (the asked formula both call `german`).  So the
  writer did use the German form of the name on this page at least once; the question at the others is
  whether it was corrected to that form.
* The known "Latin" formula that both see as German has two typists on one side and two readers of the
  ink, of the same two makes, on the other.  Nothing in the chain looks at the letter style of a formula
  the typists agree on.

**In the edition:** nothing changes (rule 4: open).  The six rows keep the collator's letters, marked as
doubtful with the second reading listed.  For a human reader the question is now narrow: at four capitals
on one page, which of two superposed shapes was written last.

**Read with care.**  One reader of each make.  I have not looked at the page (it lies in a held-back block);
what is said here about the ink is the readers'.  "Known" is by two typists' agreement.  The prompt had
one sentence more than H105's ("make as many groups as the shapes you see call for", which the brief
already says) and asked for a closing message in fixed fields.

**Cost.**  102,041 tokens of Sonnet for 25 items, 30.5 megapixels; stated beforehand: about 100,000.
From the tool log: the examples were first named in the command that wrote the groups file, after the
write, and the groups file was not written again.
