"""Reviewer M round 3, task 1 (P1 under no pattern) and task 2 (P1 under a pattern), through the model's own chain.
python3 reviews/m3_spacing_null.py null|lattice"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, m3_spacing_lib as S
M = S.M; LP = M.PARAMS['spacing']; SH = (512, 640); H, W = SH
HQ = {'p10': 11.956, 'p50': 15.26, 'p90': 29.8}   # 2 x median anchor radius over the 189 dev frames with a main group (m3_spacing_lib.run)

def chain(pts, h):
    """as model.spacing: main group, cv, P1; returns (size or 0, P1 or None)"""
    if len(pts) < LP['min_anchors']: return 0, None
    mg = M._main_group(pts, LP)
    if mg is None: return 0, None
    nn = M._nn(pts[mg]); cv = float(nn.std() / max(nn.mean(), 1e-9))
    return int(mg.sum()), M.pattern_probability(int(mg.sum()), cv, h, SH, LP['pattern'])

def hardcore(n, h, rng):
    Q = []
    while len(Q) < n:
        c = rng.random(2) * [H, W]
        if all(np.hypot(*(c - q)) >= h for q in Q): Q.append(c)
    return np.array(Q)

def summary(res):
    sz = np.array([a for a, _ in res]); p = np.array([b if b is not None else np.nan for _, b in res]); has = sz > 0; q = p[has]
    l1 = np.log(np.maximum(1 - q, 1e-300)) if has.any() else np.array([np.nan])
    return dict(share=has.mean(), size=np.median(sz[has]) if has.any() else np.nan, mean=np.nanmean(q) if has.any() else np.nan,
                gt5=(q > 0.5).mean() if has.any() else np.nan, gt9=(q > 0.9).mean() if has.any() else np.nan,
                l1med=np.median(l1), l1p5=np.percentile(l1, 5), umean=np.where(has, p, 0.0).mean(),
                ugt5=np.where(has, p, 0.0).__gt__(0.5).mean(), ugt9=np.where(has, p, 0.0).__gt__(0.9).mean())

def null():
    rows = ['## Task 1: P1 under no pattern (`reviews/m3_spacing_null.py null`; 2000 draws; hard-core uniform in 512x640)', '',
            'h = 2 x median anchor radius: dev median %.2f, 10%% %.2f, 90%% %.2f px (189 frames with a main group)' % (HQ['p50'], HQ['p10'], HQ['p90']), '',
            '| h | n | share with main group | median size | mean P1 (given group) | P1>0.5 | P1>0.9 | ln(1-P1) median | ln(1-P1) 5% | uncond. mean P1 | uncond. P1>0.5 | uncond. P1>0.9 |', '|' + '---|' * 12]
    for hk in ('p50', 'p10', 'p90'):
        h = HQ[hk]
        for n in (4, 5, 6, 8, 10, 12, 16, 20, 25):
            rng = np.random.default_rng(7 * n + int(h)); s = summary([chain(hardcore(n, h, rng), h) for _ in range(2000)])
            rows.append('| %s=%.1f | %d | %.3f | %.0f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f |' % (hk, h, n, s['share'], s['size'], s['mean'], s['gt5'], s['gt9'], s['l1med'], s['l1p5'], s['umean'], s['ugt5'], s['ugt9']))
            print(rows[-1], flush=True)
    open(S.OUTD + '/t1.md', 'w').write('\n'.join(rows) + '\n')

def lattice_pts(kind, s, jit, thin, rng):
    if kind == 'square':
        oy, ox = rng.random(2) * s; yy, xx = np.mgrid[oy - s:H + s:s, ox - s:W + s:s]; P = np.column_stack([yy.ravel(), xx.ravel()])
    else:
        dy = s * np.sqrt(3) / 2; oy, ox = rng.random() * dy, rng.random() * s; P = []
        for i, yv in enumerate(np.arange(oy - dy, H + dy, dy)):
            xs = np.arange(ox - s + (s / 2) * (i % 2), W + s, s); P += [(yv, xv) for xv in xs]
        P = np.array(P)
    P = P + rng.normal(0, jit * s, P.shape); P = P[(P[:, 0] >= 0) & (P[:, 0] < H) & (P[:, 1] >= 0) & (P[:, 1] < W)]
    return P[rng.random(len(P)) >= thin]

def lattice():
    h = HQ['p50']
    rows = ['## Task 2: P1 under a pattern (`reviews/m3_spacing_null.py lattice`; 500 draws/cell; random phase; h = %.2f)' % h, '',
            '| lattice | spacing | jitter sd | thinning | mean n | share with group | median size | mean P1 (given group) | P1>0.5 (given group) | uncond. mean P1 |', '|' + '---|' * 10]
    for kind in ('square', 'hex'):
        for s in (60, 90, 130):
            for jit in (0.05, 0.10, 0.20, 0.30):
                for thin in (0.0, 0.3, 0.5):
                    rng = np.random.default_rng(int(s * 1000 + jit * 100 + thin * 10) + (0 if kind == 'square' else 7)); res = []; ns = []
                    for _ in range(500):
                        P = lattice_pts(kind, s, jit, thin, rng); ns.append(len(P)); res.append(chain(P, h))
                    q = summary(res)
                    rows.append('| %s | %d | %.2f | %.1f | %.1f | %.3f | %.0f | %.3f | %.3f | %.3f |' % (kind, s, jit, thin, np.mean(ns), q['share'], q['size'], q['mean'], q['gt5'], q['umean']))
                    print(rows[-1], flush=True)
    open(S.OUTD + '/t2.md', 'w').write('\n'.join(rows) + '\n')

if __name__ == '__main__':
    {'null': null, 'lattice': lattice}[sys.argv[1]]()
