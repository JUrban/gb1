# Before scoring the new search

[Plan](plan.md) at 5ea4b473 after d65a3127. Built the new predictions
from the original displays. Replays with PYTHONHASHSEED 1 and 2 gave
the same 54,000 bytes for 167 H92 and 60 H93 items. The SHA-256 digest
of the output of `python -B predict117.py` including the newline is

```
d795a6134d3c1a4ad14e4ed263fc4077f41c4a0f3ed63bfcd8b5ed76aa6eb52d
```

The original 111 output also matches [its digest](../111-arbiter/frozen.md).
The new predictions include the full-candidate comparison before cutting,
for diagnosing support from extra signs. A mixed result over optimal cuts
is a pass. This is a new comparison on familiar archives.
