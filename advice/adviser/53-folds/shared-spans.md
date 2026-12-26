# Which Qwen corrections survive a change in neighbouring evidence?

## Plan before either optical reading or any new Qwen answers

The [context trial](neighbours.md) changes the alternatives on other
rows while preserving the target's evidence. Here is a separate
accuracy question on the same saved answers. Can we retain an agreed
insertion, deletion or multiword correction while declining a change
elsewhere in that row? Earlier [whole-option work](../44-local-qwen/shared-words.md)
added isolated substitutions to an existing strict reading. This
time start at optical and use the two strict readings symmetrically.

### Rule

1. Take every detector row in the two development folds. Split
   the optical, full and first-neighbour strict strings on whitespace.
   Keep case, punctuation, numbers and formula markers. Use each
   arm's actual optical fallback on failures.
2. Align optical separately to each strict string with unit costs
   for word insertion, deletion and substitution. An optical token
   can be an anchor only if every minimum-cost alignment to the full
   string pairs it with the same identical token at the same index
   in that string, and likewise for the other strict string. The
   indices in the two outputs can differ. Use all such anchors, with
   row start and end as boundaries. Count the words of a span
   strictly between anchors, allowing an empty span.
3. Accept the strict span only when the two token sequences agree
   exactly and neither that sequence nor the corresponding optical
   span contains a formula marker. Keep all other optical spans.
   Keep each real anchor once. A two-way disagreement never chooses
   one Qwen answer by confidence or plausibility. A repeated word
   with alternative optimal positions cannot split a span.
4. For a simpler control apply the same rule using just row start
   and end. Also compare with unchanged optical and each original
   strict arm. Count proposals that differ between the span and row
   rules, the scored subset of those proposals and the word savings
   and losses there. Report how many accepted edits came from
   identical prompt bodies. These are repeated calls to the same
   model, and either agreement or disagreement can reflect runtime
   variation.

### Decision

Retain the original context trial and its criteria unchanged. Run
this secondary analysis only after both sealed paired folds replay
and reproduce the primary counts. Assemble all rows and hash both
derived readings **before** joining the references for this analysis.
Use the same 35 nonpilot pages as primary, the two nonpilot fold
parts, all 38 pages and pilot overlap separately. Score all the
same hand-aligned rows and retain their denominators. Report paired
gross word savings and losses, improved and worsened pages, and
any formula count change or move under the existing scorer.

This procedure spends both arms' generation cost. I expect fewer
harmful edits, also fewer helpful ones. For a further accuracy
study require a net reduction of at least five errors over each
single arm and at least two over the row control on the 35 pages,
no loss against either single arm on either nonpilot fold, and
zero formula additions, removals or moves relative to optical on
all 38 pages. Count results even if the primary efficiency criterion
fails. No changes to the production chain or either notebook.
