# Predictions before scoring

At 2560f517, with [this script](predict111.py) added. SHA-256 over
the exact bytes from `python -B predict111.py`, including the newline.

```
11ef31cdea3f9c76a0cf641b0cdaffb25dee5bc54f86c34f48cefbb9233f0e75
```

167 predictions, 43,041 bytes. Each local or distant result is ordered
as whole-copy vote then nearest-formula vote. A dash means no decision.
No per-question prediction file in Git. No outcome, answer or control
key joined yet.

## Exploratory script check

After the main study and before joining these letter votes at e4418078,
`python -B letter111.py` produced 11,970 bytes, including its newline.
Each triple holds letter counts, unanimous evidence and pooled script
counts in that order.

```
f0e005d84854fee1cebf5b12b98caed39d4121846f9c1962bca87f0d7e36f921
```
