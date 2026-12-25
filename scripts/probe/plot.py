import json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D = "/project/data/agents/probe/"; T = json.load(open(D + "tables.json"))
COL = dict(r0="#2a78d6", r1="#eb6834", r2="#1baf7a", r3="#eda100", r4="#e87ba4"); MK = dict(r0="o", r1="s", r2="^", r3="D", r4="v")
NAME = dict(r0="r0 spelling", r1="r1 silent letters out", r2="r2 vowels as V", r3="r3 consonants", r4="r4 = r2, ending off")
P = [("symbol error", "all", "Symbol error (own alphabet), lower is better"), ("key right", "new*", "New words: key exactly right"), ("consonants", "new*", "New words: consonant key right (same question for all)"),
     ("look-up", "new*", "New words: named by look-up, no context"), ("decoder", "new*", "New words: named with trigram context"), ("decoder", "all", "All words: named with trigram context")]
X = {0.0: 0, 0.1: 1, 0.25: 2, 0.5: 3, 1.0: 4}
fig, ax = plt.subplots(2, 3, figsize=(15, 8.6), facecolor="#fcfcfb")
for a, (m, b, t) in zip(ax.flat, P):
    a.set_facecolor("#fcfcfb")
    for s in COL:
        R = sorted((r["size"], r["value"]) for r in T if (r["phase"], r["folds"], r["measure"], r["bin"], r["scheme"]) == ("main", "0+1", m, b, s))
        a.plot([X[z] for z, _ in R], [v for _, v in R], color=COL[s], marker=MK[s], lw=2, ms=8, mec="#fcfcfb", mew=1.5, label=NAME[s])
    a.set_title(t, fontsize=11, loc="left", color="#0b0b0b"); a.set_xticks(range(5), ["0", "99", "248", "496", "993"]); a.set_ylim(0); a.set_ylabel("%", color="#52514e")
    a.grid(axis="y", color="#e6e5e1", lw=.8); a.tick_params(colors="#52514e", length=0); [a.spines[x].set_visible(False) for x in ("top", "right", "left")]
for a in ax[1]: a.set_xlabel("Bernays lines used for training (mean of the two folds; not to scale)", color="#52514e")
h, l = ax[0, 0].get_legend_handles_labels(); fig.legend(h, l, ncol=5, loc="upper center", frameon=False, fontsize=11); fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig(D + "curves.png", dpi=110)
