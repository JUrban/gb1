# Comparison with the public Transkribus model — prepared, not yet run

Date: 2026-12-23.  **No result yet: nothing has been recognised by Transkribus.**  On hold by
the owner's decision of the same day; it needs a Transkribus account.  This page
says what was tried, why it stopped, and what is ready.

## The model

`Gabelsberger_natural` (model id 119053, PyLaia; MultiHTR project, University of Freiburg):
about 430,000 words / 30,700 lines of Gabelsberger shorthand by other writers (Faulhaber's
diaries, Council of Ministers minutes of 1900, Carl Schmitt's diaries, private papers); 13.4 %
character error rate on its own validation set.  It runs only inside Transkribus; neither the
model nor its training data are published elsewhere (searched again today).

## What was tried

| route | outcome |
|---|---|
| the "Try this model" box on the model's public page (no account; five tries per visitor; shows half of a page's lines, at most ten) | its endpoint answers requests that do not come from Transkribus's own web page with `403 Origin not allowed`.  One upload of page 25 was attempted before that was known; the connection was closed during the handshake and nothing was received by the server as far as can be told.  The restriction was not worked around: no forged origin, and the box was not driven through an automated browser either (considered, and not done). |
| programmatic access with an account | prepared (`scripts/transkribus_compare.py run`); needs an account.  Current documentation says API access needs the "Scholar" plan or above, an older help page says the server's REST interface is open to every account; which holds for a free account can only be seen by trying. |
| by hand in the web app with a free account (50 credits a month; this needs 6–12) | possible at any time; the export is scored with `scripts/transkribus_compare.py score DIR`. |

No account was created: that needs an e-mail address, a confirmation, and acceptance of the
provider's terms by the person who answers for the material.  Two clauses of those terms
matter here (read on 2026-12-23): uploads are licensed to the provider "for the purpose of
providing and improving our Products and Services" (§ 6.2.2), and the uploader warrants
holding the necessary rights (§ 6.2.3, § 6.3.1).

## What is ready

* `data/transkribus/upload/`: the six test pages (25, 45, 64, 85, 91, 113) as JPEG, also as
  `pages.zip` (3.4 MB), and PAGE XML with our line regions.
* `scripts/transkribus_compare.py score DIR`: reads PAGE XML, assigns Transkribus's lines to
  ours, scores both systems alike.  Its self-test writes our own reading as PAGE XML and
  must get our own figures back — it does (99 lines, 711 words).
* The protocol, fixed before any output exists (`notes/NOTEBOOK.md`): lines with an exactly
  placed expert transcription on the six test pages; both systems lower-cased, ß→ss,
  punctuation stripped, formula placeholders dropped; word error rate, character error rate,
  word recall, and recall on word types our recogniser never saw in training; Transkribus
  without and with its language model, as its page recommends.

Our recogniser under exactly this scoring (the row the Transkribus figures will stand next to):

| system | WER | CER | word recall | recall on 86 words unseen in our training |
|---|---|---|---|---|
| ours (trained on 109 other pages of this hand) | 0.305 | 0.155 | 0.717 | 0.279 |
| Transkribus `Gabelsberger_natural`, no language model | – | – | – | – |
| Transkribus `Gabelsberger_natural`, with language model | – | – | – | – |

Stated in advance: ours should be far ahead overall, because it knows this writer; the open
question is the last column — whether a model trained on other writers reads words that
ours has never met.

## What can be said without running it

Only published figures, on different material, so this is context and not a comparison:

| | training material | error on its own held-out material |
|---|---|---|
| `Gabelsberger_natural` | ≈ 430,000 words, several writers | 13.4 % CER on its validation set (same writers as its training) |
| ours | ≈ 7,000 words of this one writer, plus dictionary outlines | 19.0 % CER raw, 15.6 % after lexicon and language model (six unseen pages of the same writer) |

Both figures are for writers the model knows.  What matters for this manuscript is the other
case, a model meeting a hand it was not trained on; the model's authors say results on other
manuscripts "vary in quality", and a study of the same project reports that general
Gabelsberger models transfer poorly to new hands (noted in `notes/NOTEBOOK.md`, prior art).
How poorly, on Bernays's hand, is exactly what the run would show.

## To run it

Either put the account's e-mail and password into `/project/.transkribus.env` (two lines,
`TRANSKRIBUS_USER=…`, `TRANSKRIBUS_PASSWORD=…`; the file is not in git) and run
`python scripts/transkribus_compare.py run`; or, in the web app, upload `pages.zip`, run text
recognition with the public model "Gabelsberger_natural", export as PAGE XML, unpack into a
folder below `data/transkribus/` and run `python scripts/transkribus_compare.py score FOLDER`.
