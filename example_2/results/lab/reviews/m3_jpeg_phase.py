"""Reviewer M r3, JPEG task 2 (and shared helpers): phase histograms (y mod p, x mod p) of candidate centres.
Task 2: /tmp/revM3/cand.pkl (delivered candidates, frames as given), peaks outside every target box (box +- 2 px),
per statistic / band / radius; all peaks and those whose own reading is in the top 10% of their list (frame, statistic,
band). chi2 against uniform over the p*p cells, dof p*p-1, largest cell ratio = max count / expected.
  python3 reviews/m3_jpeg_phase.py -> /tmp/revM3/jpeg/task2.md"""
import os, sys, pickle
import numpy as np
from scipy import stats
ROOT = '/lab'; OUT = '/tmp/revM3/jpeg'
FIDS = ['f%04d' % i for i in range(1, 218)]
RADII = np.round(2.0 * 1.25 ** np.arange(13), 2)
def targets(f):
    z = np.load(ROOT + '/data/%s/frame_target.npz' % f, allow_pickle=True); return z['boxes'].astype(float), [str(c) for c in z['classes']]
def inbox(y, x, B, tol=2.0):
    if len(B) == 0: return np.zeros(len(y), bool)
    y = np.asarray(y)[:, None]; x = np.asarray(x)[:, None]
    return ((y >= B[:, 0] - tol) & (y <= B[:, 2] + tol) & (x >= B[:, 1] - tol) & (x <= B[:, 3] + tol)).any(1)
def chi(y, x, p=8):
    y = np.asarray(y).astype(int); x = np.asarray(x).astype(int); n = len(y)
    if n == 0: return dict(n=0, chi2=np.nan, dof=p * p - 1, pval=np.nan, maxr=np.nan, cell=None, H=np.zeros((p, p)))
    H = np.zeros((p, p)); np.add.at(H, (y % p, x % p), 1); e = n / (p * p); c2 = float(((H - e) ** 2 / e).sum())
    i = np.unravel_index(np.argmax(H), H.shape)
    return dict(n=n, chi2=c2, dof=p * p - 1, pval=float(stats.chi2.sf(c2, p * p - 1)), maxr=float(H.max() / e), cell=(int(i[0]), int(i[1])), H=H)
def line(lab, d):
    if d['n'] == 0: return '| %s | 0 | | | | | |' % lab
    return '| %s | %d | %.1f | %d | %.2g | %.2f | %s |' % (lab, d['n'], d['chi2'], d['dof'], d['pval'], d['maxr'], d['cell'])
HDR = '| set | n | chi2 | dof | p | max cell ratio | max cell (y mod p, x mod p) |\n|---|---|---|---|---|---|---|'
def grid(H):
    return '\n'.join('    ' + ' '.join('%5d' % v for v in row) for row in H.astype(int))
if __name__ == '__main__':
    C = pickle.load(open('/tmp/revM3/cand.pkl', 'rb')); rows = []
    for f in FIDS:
        T = C[f]; B, _ = targets(f); ob = ~inbox(T[:, 0], T[:, 1], B); top = np.zeros(len(T), bool)
        for k in (0, 1):
            for b in range(4):
                m = (T[:, 3] == k) & (T[:, 4] == b)
                if m.sum(): own = T[m, 5 + k]; top[np.nonzero(m)[0][own >= np.quantile(own, 0.9)]] = True
        rows.append(np.column_stack([T[:, :5], T[:, 5], T[:, 6], ob, top]))
    A = np.concatenate(rows); L = ['# Task 2: phase of candidate centres outside every box (frames as given; /tmp/revM3/cand.pkl)', '',
                                   'script: reviews/m3_jpeg_phase.py. Cells: (y mod p, x mod p). "top10" = own reading in the top 10% of its list (frame, statistic, band).', '']
    for k, nm, ps in ((0, 'visible V', (8,)), (1, 'thermal Th', (8, 16))):
        for p in ps:
            L += ['## %s, period %d' % (nm, p), '', HDR]
            for sel in ('all', 'top10'):
                for b in range(4):
                    m = (A[:, 3] == k) & (A[:, 4] == b) & (A[:, 7] > 0) & ((A[:, 8] > 0) if sel == 'top10' else True)
                    L.append(line('%s band %d' % (sel, b), chi(A[m, 0], A[m, 1], p)))
                for ri, r in enumerate(RADII):
                    m = (A[:, 3] == k) & (np.abs(A[:, 2] - r) < 1e-3) & (A[:, 7] > 0) & ((A[:, 8] > 0) if sel == 'top10' else True)
                    if m.sum(): L.append(line('%s r=%.2f' % (sel, r), chi(A[m, 0], A[m, 1], p)))
            L.append('')
    for b in range(2):
        m = (A[:, 3] == 0) & (A[:, 4] == b) & (A[:, 7] > 0); L += ['8x8 counts, visible, band %d, all outside boxes (rows y mod 8 = 0..7):' % b, grid(chi(A[m, 0], A[m, 1])['H']), '']
    open(OUT + '/task2.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
