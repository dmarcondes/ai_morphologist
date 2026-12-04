# Referee: does the per-frame thermal-visible offset (read from work/tables/reg_offset.txt) scale with mine size? (item 6)
import numpy as np, re
from scipy.stats import spearmanr
L = '/lab'; rows = []
for line in open(f'{L}/work/tables/reg_offset.txt'):
    m = re.match(r'\s+(f\d{4})\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(\d+)\s+\(spread: ([\d.]+)\)', line)
    if m:
        f = m.group(1); z = np.load(f'{L}/data/{f}/frame_target.npz'); b = z['boxes'].astype(float); c = np.array([str(x) for x in z['classes']])
        s = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)); at = np.char.startswith(c, 'at')
        rows.append((f, float(m.group(2)), float(m.group(3)), float(m.group(5)), np.median(s[at])))
R = np.array([r[1:] for r in rows]); mag = np.hypot(R[:, 0], R[:, 1]); size = R[:, 3]
print('frames', len(R)); print('frame | offset dy dx | |offset| | within-frame spread | median AT size | AT radius/3')
for r, mg in zip(rows, mag): print(f'{r[0]} {r[1]:5.1f} {r[2]:5.1f} {mg:5.1f} {r[3]:4.1f} {r[4]:5.1f} {r[4]/2/3:4.1f}')
rho, p = spearmanr(mag, size); print(f'Spearman(|common offset|, median AT size) = {rho:.2f} (p={p:.2f}); |offset|/AT size median {np.median(mag/size):.2f}')
rho, p = spearmanr(R[:, 2], size); print(f'Spearman(spread, median AT size) = {rho:.2f} (p={p:.2f})')
print('frames where |common offset| > h of the band holding the AT radius:', sum(1 for mg, s in zip(mag, size) if mg > max(1, round({0:2.5,1:4.88,2:9.54,3:23.28}[int(np.digitize(s/2,[3.5,6.82,13.33]))]/3))))
