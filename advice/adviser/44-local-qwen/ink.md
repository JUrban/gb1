# Small changes to a strip yielded just one extra aligned token

The [prediction](ink-plan.md) was at least three. On this familiar development split, the original raw reading, dictionary reading and up to eight displayed alternatives already contain **380 of 420 reference tokens** at the aligned position. Three more optical views reached **one of the remaining 40**. That is a limit on exact selection from this list. A reader can also use approximate spellings or infer a missing word.

| Page | Strips | Raw replay differs | At least one variant differs | Clean tokens | Already reachable | Additional |
|---|---:|---:|---:|---:|---:|---:|
| 30 | 19 | 0 | 12 | 117 | 108 | 1 |
| 53 | 27 | 2 | 16 | 81 | 72 | 0 |
| 89 | 20 | 3 | 17 | 132 | 118 | 0 |
| 118 | 21 | 0 | 14 | 90 | 82 | 0 |
| **All** | **87** | **5** | **59** | **420** | **380** | **1** |

The 104% width view yielded the hit. The shifted and 96% views added none. The spelling of the extra hit occurred elsewhere in the row's old candidates. An additional diagnostic allows **any** minimum-edit alignment for each reading. Even under that convention the old candidates still reach 380 positions and the new ones add one. This does not measure a word-error improvement. The separate Qwen arm uses all three views as registered.

## Replay

The local unmodified forward pass differed from the saved raw reading by one character on each of five strips, two of them scored. It supplied zero additional aligned hits. The cause of the discrepancy is unknown. Two fresh local executions agreed exactly on all 348 strings, the strip hashes and all four prepared page files. We retain the saved raw for the main and experimental arms. Their first readings still match the archive.

PyTorch 2.16.0+rocm10.2, HIP 7.17.26434, OpenCV 5.1.0, Radeon AI PRO R9700. The checkpoint `models/f2_joint_a1_p1r6z_s1/last.pt` has SHA-256 `c67dabb185ad91430f88cf9f21435f4e78b06514c3a4dfc0342d760f704ff319`. Processing 348 views took 11.83 and 10.22 seconds, including transformation, PNG scratch files, GPU warmup and page writing after model load. Peak tensor allocation 233,792,000 bytes. Keep the whole `RUN` private.

After [preparing the input](README.md) with `prepare.py start`, from the checkout root run

```bash
D=advice/adviser/44-local-qwen
python "$D/ink.py" --base /project --out "$RUN"
python "$D/ink_score.py" --out "$RUN"
(cd "$D" && python -B -m unittest -q test_ink test_score)
# The predeclared extra Qwen arm
python pipeline.py local text --out "$RUN/ink" --jobs 2
# Only after all Qwen arms have finished
python "$D/score.py" --readings "$RUN/readings" --text "$RUN/ink/passes/text/answers" --out "$RUN/ink.json"
```
