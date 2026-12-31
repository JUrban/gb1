# Follow-up after the first scores

Requiring both resizings to agree still signaled an exception on
416/1800 unchanged trials. Which mark drew those alarms? Are those
false winners only just ahead of the best paired reading?

Use the score gain over the strict winner. Threshold separately
for each resizing and, for agreement, threshold the smaller of the
two gains, using zero when the readings disagree. Set a cutoff on
the unchanged table alone so at most 90/1800 alarms remain. Take
the 91st largest gain and require strictly more, with the same
tie tolerance as 168. Freeze before trying the two swaps and the
exceptions. Report both detection and exact restoration. The control
swaps reuse the calibration ink and cannot establish generalization.
