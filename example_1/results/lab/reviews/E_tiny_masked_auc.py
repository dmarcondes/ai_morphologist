# E_tiny_masked_auc.py (reviewer E): AUCs of the masked statistic (other paint +3 px excluded) for tiny strokes vs their controls.
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/lab/reviews')
from E_tiny_analyse_lib import auc_ci, excess
OUT = '/tmp/reviewE/tiny'; RADII = (0, 1, 2, 3, 5)
S = pd.read_csv(f'{OUT}/strokes.csv'); C = pd.read_csv(f'{OUT}/controls.csv'); M = pd.read_csv(f'{OUT}/tiny_masked.csv')
key = ['w', 'im', 'lab']; T = S[S.diam < 0.2].merge(M, on=key)
print('check (isolated strokes, masked == unmasked):', np.allclose(T[T.dother_px >= 99].t7loc_m3, T[T.dother_px >= 99].t7loc_r3, atol=0.01))
C = C.merge(T[key + ['recent', 'inreg_any', 'dother_px', 'area']], on=key)
for st in ('t7loc', 'zloc'):
    print(f'\n{st}, masked (pixels within 3 px of other paint excluded): AUC [CI] / frac > ctl p95; n strokes with no valid pixel shown')
    print('| subset | n | ' + ' | '.join(f'r={r}' for r in RADII) + ' |'); print('|---|---|' + '---|'*len(RADII))
    for nm, f in [('all tiny', lambda d: d.w == d.w), ('recent, inside region', lambda d: (d.recent == 1) & (d.inreg_any == 1)),
                  ('recent, outside region', lambda d: (d.recent == 1) & (d.inreg_any == 0)), ('prior', lambda d: d.recent == 0),
                  ('next to other paint (<=6 px)', lambda d: d.dother_px < 99)]:
        s = T[f(T)]; cc = C[f(C)]; cells = []
        for r in RADII:
            ss = s[np.isfinite(s[f'{st}_m{r}'])].copy(); ss[f'{st}_r{r}'] = ss[f'{st}_m{r}']
            a, lo, hi = auc_ci(ss, cc, f'{st}_r{r}', B=500); e = excess(ss, cc, f'{st}_r{r}')
            cells.append(f'{a:.2f} [{lo:.2f},{hi:.2f}] / {e:.2f} (n={len(ss)})')
        print(f'| {nm} | {len(s)} | ' + ' | '.join(cells) + ' |')
