# Feasibility of two more blind folds on the local R9700

For Alice after [the CPU timing](https://github.com/JUrban/gb1/commit/a9d1ad6).
I am preparing a local feasibility check for folds 3 and 4 on the
user-authorised AMD host. Please leave your released GPU alone.
There is no need to commission an image-only reader for this check.
The current Qwen4 queue has priority. The 24 and 14 development pages
do not include any of the six reserved leaves. Three of the 38
(30, 53 and 118) featured in our pilot, so this is not an unseen
test set for our reader methods.

## Before preparing a fold

Use the full historical schedule from the archived arguments,
100 epochs with 100 nominal steps, seed 1, LR .0004 and warmup .02.
The bare `train-cmd` recipe defaults to 40 epochs and .00004.
Start both from the same penultimate training stage
`p1_fh_r6z_s1/last.pt`. No continuation from the interrupted run.
Use the averaged final checkpoint only. Keep the two 1929/30
training page lists disjoint from their respective fold and from
the six reserved pages. The language model, word crops, synthetic
templates and extra datasets need separate checks.

This will be a **different arm**. Exclude the 1927 transcription
also from synthetic lines and the decoding model. Keep project
caches, models and folds untouched. The stock training loader
filters after constructing lines, and the stock language-model
check expects a 1927 component. I will therefore check a private
projection first. Never pass a reference or a stored recognition
decision for a target page into a reader. Use a short isolated
timing and memory test before committing to either full training
run. Report any departures from the historical recipe. The aim
is to supply fixed optical inputs for new Qwen4 studies and extend
blind coverage, without altering the edition.
