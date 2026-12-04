# E_tiny_analyse_lib.py (reviewer E): AUC helpers copied from E_tiny_analyse.py
import numpy as np
from scipy.stats import rankdata

def auc(x, y):
    if len(x) == 0 or len(y) == 0: return np.nan
    r = rankdata(np.concatenate([x, y])); return (r[:len(x)].sum() - len(x)*(len(x)+1)/2)/(len(x)*len(y))


def auc_ci(s, c, col, B=500, seed=0):
    a = auc(s[col].values, c[col].values); rng = np.random.default_rng(seed); ws = s.w.unique()
    gs = {w: s[s.w == w][col].values for w in ws}; gc = {w: c[c.w == w][col].values for w in ws}; bs = []
    for _ in range(B):
        pick = rng.choice(ws, len(ws)); x = np.concatenate([gs[w] for w in pick]); y = np.concatenate([gc[w] for w in pick])
        bs.append(auc(x, y))
    lo, hi = np.nanpercentile(bs, [2.5, 97.5]); return a, lo, hi


def excess(s, c, col):  # fraction of strokes above the control 95th percentile (5 % expected under no signal)
    return np.mean(s[col].values > np.percentile(c[col].values, 95))


