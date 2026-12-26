# Does double counting account for the failure?

26 December, after the [negative test](omission.md), before this
rerun. Keep the four existing panels and all exclusions. Remove
relative thickness (retain ink share), then as a reciprocal
control remove ink share (retain relative thickness). Keep every
other operation identical to test the redundancy. The primary
sensitivity result is mean optional right-edge loss without relative
thickness. If the loss improves but is still worse than log 2,
the redundancy cannot be a sufficient account.

As a second, more exploratory sensitivity, test a multivariate
normal on the three features including ink share. Whiten both
classes with the same base covariance, using 90% empirical
covariance and 10% of its diagonal, variance floor 0.0001, and
repeat the very same fixed and optional predictions. No fit to
held-out responses and no change of the H39 reader. Publish both
edges and all four endings even if no prediction beats equal odds.

## Result

The redundancy matters, but removing it **does not rescue the
prediction**. On the right, removing relative thickness lowered
the optional model's loss from .7975 to .7313. It still lost to
equal probabilities (.6931) and to the fixed change (.7097).

| Retained features | Right fixed | Right optional | Left fixed | Left optional |
|---|---:|---:|---:|---:|
| Share | .7097 | .7313 | .6980 | .7291 |
| Relative thickness | .7098 | .7328 | .6983 | .7311 |
| Share, shared covariance | .7150 | .7592 | .6957 | .6955 |

With share retained the four right-edge optional losses are .7403
for s, .7220 for n, .7156 for e and .7475 for r. Even the best is
above .6931. Accounting for covariance within the training bases
pushes r to .9027. Keep this model out of the H39 vote.

The scorer reconstructs [the original result](omission.json) before
each analysis. Two runs reproduced the [full table](sensitivity.json).
The covariance check transforms base, extension and query using
the same training-only Cholesky factor. No new reader calls.

```bash
python -B -m unittest -q test_omission test_sensitivity
python -B sensitivity.py "$EXPERT_GALLERY" | cmp sensitivity.json -
```
