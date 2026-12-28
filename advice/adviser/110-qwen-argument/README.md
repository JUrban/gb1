# Qwen reads the argument with two sets of empty controls

28 December, before inference, through 7f2ec8bd. I reproduced the
[study 101](../101-controls/README.md) counts. A simple layout rule
reached 96.4% balanced accuracy on the original H91 task and 52.7%
on the revised task. How many times can Qwen both restore a deleted
formula and leave a similar empty place alone?

## Protocol

* Use the original H91 and revised 101 displays with their identical
  brief. One local Qwen4 Q5_K_M call per question, using the supplied
  page section including any supplied rows before and after. Keep other
  numbers visible. Ask for the role in the argument, a test of a rival
  reading or no omission, and one decision in the task's notation.
  The original H91 scholar had the full packet. These calls are
  independent and page-local.
* The researcher knows the published outcomes. No call sees the
  other version, the existence of the comparison, a key, a prior answer,
  a photograph or a reference transcription. Shuffle all 128 calls,
  temperature zero, 2,048 reasoning tokens. Keep repeated inputs as
  distinct calls. No retries for invalid responses. Count these
  separately and score as abstentions. Preserve the private hand-ins
  and replay all calls offline before scoring.
* Use the 101 evaluator on the new hand-in. Primary outcome is both
  correct on the eight matched pairs. For each packet report exact,
  wrong formula, false empty and abstentions on all 28 formula controls.
  Report empty-control results separately. Compare the same 28 formulas
  by original ID with gains and losses. Report response types only on
  the 28 unresolved marks. The two sets of eight empty places are
  different locations. Never score them as if they were repeated.
* I expect fewer correct empty calls on the revised display and at
  most three complete paired successes there. I would like to see at
  least ten of the 28 masked formulas recovered and no more than one
  false empty on those formulas before testing this reader against ink.
  H91's 20 exact restorations set a useful target. Differences can
  reflect model, scope and protocol. This is a development comparison
  on imperfect readings. No edition changes.
