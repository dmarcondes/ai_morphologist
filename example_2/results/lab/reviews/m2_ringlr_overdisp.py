"""Diagnostic: ring means of the derived terms on background / found / missed rings; overdispersion on background
(variance of the ring mean / variance predicted for independent pixels) and AUC found-vs-background."""
import numpy as np
OUT = '/tmp/revM2/ringlr'; T = np.load(f'{OUT}/vis_pooled.npz')
D = {k: [] for k in ('w', 'psi', 'order', 'set', 'ring', 'r')}
for c in range(3):
    z = np.load(f'{OUT}/pix_{c}.npz')
    for k in D: D[k].append(z[k].astype(np.int64) + c * 10 ** 7 if k == 'ring' else z[k])
D = {k: np.concatenate(v) for k, v in D.items()}
o = D['order']; w = D['w'].astype(float); cp = np.cos(D['psi'])
c1 = np.where(o == 0, np.interp(w, T['w0'], T['c1_0']), np.interp(w, T['w1'], T['c1_1']))
ce = np.where(o == 0, np.interp(w, T['w0'], T['c0e_0']), np.interp(w, T['w1'], T['c0e_1']))
terms = {'REF min(w,5)cos': np.minimum(w, 5) * cp, 'L0 w cos': w * cp, 'H1 c1(w)cos': c1 * cp, 'E e+c0': ce, 'H1E': c1 * cp + ce}
u, inv = np.unique(D['ring'], return_inverse=True); n = np.bincount(inv) / 2; st = np.zeros(len(u), int); st[inv] = D['set']
rr = np.zeros(len(u)); rr[inv] = D['r']
def auc(a, b):
    x = np.concatenate([a, b]); rk = np.argsort(np.argsort(x)) + 1.0
    return (rk[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))
print('| term | bg overdispersion (var ring mean / iid var) | AUC found vs bg | AUC missed vs bg | AUC found vs bg, r<=6 | r>12 |')
print('|---|---|---|---|---|---|')
for name, v in terms.items():
    m = np.bincount(inv, v) / np.bincount(inv)
    bg = st == 2; pv = v[D['set'] == 2].var()
    od = m[bg].var() / np.mean(pv / (2 * n[bg]))   # 2n pixel values per ring (two orders)
    a1 = auc(m[st == 0], m[bg]); a2 = auc(m[st == 1], m[bg])
    s1 = auc(m[(st == 0) & (rr <= 6)], m[bg & (rr <= 6)]); s3 = auc(m[(st == 0) & (rr > 12)], m[bg & (rr > 12)])
    print(f'| {name} | {od:.1f} | {a1:.3f} | {a2:.3f} | {s1:.3f} | {s3:.3f} |')
