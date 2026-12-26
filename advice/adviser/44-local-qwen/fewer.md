# Does Qwen need the entire list of nine?

The lossless [prompt formats](compact.md) missed the token goal.
This time remove alternatives at the tail of the optical ranking.
The trade is explicit. Shorter prompts could lose real corrections
or free the reader from distracting hypotheses.

## Before measuring the prefixes

For each cap 2 through 8, including first, keep the same raw trace,
page context, row IDs, decoder order, original instruction including
the default and candidate numbers. Trim both the displayed list and
the legal outputs to that prefix. Change nothing else. Reconstruct the
original body exactly at cap 9. On the [same three panels](compact.md)
measure first-request token counts using the actual server template,
all page limits and the fraction of previously chosen lines still
available after spacing repair. No new generation on these panels
during selection.

On the 25 development pages of fold 2 also compute two diagnostic
counts. First, count the minimum attainable errors with the key
restricted to these shorter lists. Second, keep the existing
CPU choices wherever available and otherwise take first. This
is a comparison of opportunities. A new response can change
even when all its previous choices are still available.

I expect a cap of six to preserve at least 95% of previously
delivered choices overall. Consider the smallest cap satisfying
all these conditions together.

* At least 20% fewer prompt tokens and at least 95% of previously
  selected lines available **in each panel**, including unscored
  targets. No overflow or longer page.
* At least 80% of 104 attainable savings from first on fold 2,
  and at most three errors above the previous 299 in the fallback
  calculation.

Only if one qualifies, run that cap on the same fold 2 packet on
CPU after the instruction ablation. Use a fresh cache, the original
forward prompt and client, physical order, one call per page with
the same limit, retry and fallback. Require all 25 pages frozen
and replayed before scoring. A positive engineering result needs
at least 15 errors saved over first, at most three extra against
the 299, at least 20% fewer prompt tokens counting retries, no
failed requests and at least a 15% drop from the original 2,088.4
seconds of sequential reading. A resumed run disqualifies timing.
This is selection on development data and a different time window,
so even success would need a GPU replication. Keep the existing
GPU comparisons fixed.
