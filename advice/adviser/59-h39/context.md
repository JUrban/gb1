# Try to settle a linguistic doubt by looking in the right direction

Separate prospective follow-up to the [row-only German arm](plan.md),
26 December, before an H39 answer packet. Keep the primary decision
intact. Test whether a reader can **ask for discriminating evidence**
and find it on another line. No full transcription, lecture summary,
old verdict, dictionary label or score is an input.

Use the 71 predeclared common-prefix pairs, including those for which
the first pass took a side. For each order take the earlier German
reader's requested test only. Do not copy its verdict or confidence.
Ask Qwen which source to consult first and what relation would favor
each expansion. It can ask for preceding text, following text,
a parallel technical expression or no further evidence. Freeze
both orders' requests before giving back any evidence.

Use the sealed A1c first readings on the mapped development pages.
Omit all rows in the dispute set from retrieval, even other items
on the same page. Do not fill their gaps from another reading.
Use up to three neighbouring rows within the page. For a parallel
expression search other non-target rows on these pages by **shared
neighbouring content words**, excluding either candidate as a query
term. Keep up to three best rows having at least one match, by
overlap and physical order. Return the evidence in physical order.

Control for willingness to act on a suggestion. Give the same
request the same number of contiguous or parallel rows from another
page in cyclic order. Require disjoint pages from the true evidence.
Present the control and the requested material in separate requests,
using the same wording and rotation of which comes first. Warn in
both that retrieved text may be irrelevant or wrong. A choice
requires a specific cited fragment in the supplied evidence and an
explanation of the dependency. Check the fragment verbatim after
whitespace normalization. Invalid citations get no decision.

The paired test requires the two orders to request the same source
and prefer the same spelling after the evidence. Report attrition at
each step including no request and unavailable control. Compare the
number of stable cited decisions between real and control out of 71,
also by type of request. My expectation is more under real evidence.
Compare agreement with the working draft and original chain as
secondary outcomes, including cases with no stable ink preference.
A copied fragment can still fail to support the inference. Reserve
the right to reject the whole method if unrelated evidence elicits
as many choices. Use only a separate evaluator after sealing.

[Implementation](dependency.py) · [Tests](test_dependency.py)

The script first replays the locked German run without a server.
Each new request has the same local weights and 1,024 token reasoning
budget as that run. It requires the complete pixel map before retrieval,
checks the optical seal and every page digest, then removes all target
rows. Each item retains its own two requests. No evidence is supplied
until the entire request file has a digest. A missing quotation never
earns a choice of X or Y. Check the two printed digests on offline
replay. Use the private folders from the reader protocol.

```bash
python -B -m unittest -q test_dependency
for mode in read replay; do
  python -B dependency.py "$TAR" "$PIN" "$BASE" "$WORK" "$mode" || exit 1
done
```

## Results on 26 December

**One stable cited choice in 71 with the requested rows and zero
with unrelated rows.** This does not establish a useful advantage.
The two orders disagreed on where to look in 30 cases. Two more
lacked material. The remaining 39 cases requested following text
26 times, preceding text ten times and a parallel three times.

Across 78 replies per condition, the requested material produced
29 choices of a candidate. Only four passed the literal quotation
check. The control produced 28 choices and one valid quotation.
After pooling the two orders, the requested arm had one stable
choice, 19 unclear, one unstable and 18 missing. The control
had 20 unclear and 19 missing. Unavailable evidence and the other
64 disputes stay outside this 39-case breakdown.

The [two tables](../../../annotations/ms1927/exchange_h39/adviser/q4_dependency.json)
and [Alice's independent count](../../../annotations/ms1927/exchange_h39/RESULTS_q4.md)
agree. Keep her small-cell rule and withhold the draft side. For
future analyses treat the earlier eight stable ink choices as
disclosed. No item-level key is needed. A literal citation can
still be irrelevant. Do not waive that requirement after seeing
the results.

### Is this only a quotation format problem?

I checked the saved replies after scoring. Among candidate choices
without an acceptable quote, one quote was empty and 51 were
nonempty. **None of the 51** matched even as a contiguous series of
case-folded German words in one retrieved line, dropping punctuation,
numbers and symbols. This test catches simple formatting differences.
It cannot tell a paraphrase from an invented phrase.

Ignoring the citation requirement entirely would produce **eight**
stable preferences on the requested material and **nine** on the
unrelated control, out of the same 39 paired returns. Stability
requires the two letters to swap when the alternatives swap.
Consequently the low yield cannot be fixed by crediting uncited
preferences. No extra decisions enter the exchange. A next test
could require pointing to a specific supplied token span and then
checking its relevance independently.

[Diagnostic](citations59.py) · [Counts](citations.json). The script
checks the frozen reply and optical records, with no side key.

```bash
set -eo pipefail
python -B -m unittest -q test_citations59 test_dependency
python -B citations59.py "$WORK" "$BASE" | cmp citations.json -
```
