# Reviewer P, round 2, reply to the rebuttal (commitment L7: the share of new members as evidence). From the lab's records only:
# for every recent group that reached the registered rule (work/r2/k9_log_X1d.txt: k, old, new) the number of its answered members and of
# those promoted by the member rule (work/r2/out_FINAL/wNN.pkl, field 'groups' = (cy, cx, final, k, mu, s, r, answered, mu1, promoted)).
# Question: are the members called "new" the weak ones?
# usage: python -B reviews/P2_reply_new_promoted.py > /tmp/p2/reply_new_promoted.txt
import re, pickle, numpy as np
from scipy.stats import spearmanr
rows = []; w = im = None
for l in open('work/r2/k9_log_X1d.txt'):
    m = re.match(r'(w\d\d) (\w+)\s+registration', l)
    if m: w, im = m.group(1), m.group(2); continue
    m = re.match(r'\s+group \(\s*(\d+),\s*(\d+)\) score\s+([-\d.]+)\s+(TARGET)?\s*\| k\s+(\d+) old\s+(\d+).*\| new\s+(\d+) gone\s+(\d+)', l)
    if not m: continue
    cy, cx, k, old, new = int(m.group(1)), int(m.group(2)), int(m.group(5)), int(m.group(6)), int(m.group(7))
    G = pickle.load(open(f'work/r2/out_FINAL/{w}.pkl', 'rb')).get('groups', {}).get(im, [])
    g = min(G, key=lambda g: abs(g[0]-cy)+abs(g[1]-cx), default=None)
    if g is None or abs(g[0]-cy)+abs(g[1]-cx) > 40: ans = prom = -1
    else: ans, prom = g[7], g[9]
    rows.append((w, im, cy, cx, bool(m.group(4)), k, old, new, ans, prom, 'UNCHANGED' in l))
print('group | in target | k old new | answered members, promoted | dismissed')
for r in rows: print(f'{r[0]} {r[1]:10s} ({r[2]:4d},{r[3]:4d}) {"T" if r[4] else "-"} | k {r[5]:2d} old {r[6]:2d} new {r[7]:2d} | answered {r[8]:2d} promoted {r[9]:2d} | {"dismissed" if r[10] else ""}')
R = [r for r in rows if r[8] > 0]
x = np.array([r[9]/r[8] for r in R]); y = np.array([r[7]/r[5] for r in R]); t = np.array([r[4] for r in R])
for nm, s in (('all', t | ~t), ('in targets', t), ('outside targets', ~t)):
    rho, p = spearmanr(x[s], y[s]) if s.sum() > 3 else (float('nan'), float('nan'))
    print(f'{nm}: n {s.sum()} | median share new {np.median(y[s]):.2f} | median share promoted {np.median(x[s]):.2f} | Spearman(share promoted, share new) {rho:+.2f} (p {p:.2f})')
h = x >= 0.5
print(f'groups with at least half the members promoted: n {h.sum()}, median share new {np.median(y[h]):.2f}; others: n {(~h).sum()}, median share new {np.median(y[~h]):.2f}')
