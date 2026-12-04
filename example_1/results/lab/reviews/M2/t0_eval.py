# Reviewer M2 (T0 task): copy of work/scripts/r2_eval.py; only change: imports reviews/M2/t0_evalreg.py (copy of work/lab/evalreg.py).
# r2_eval.py dir [ref_dir] : evaluation of outputs <dir>/<w>.pkl (format of final_run.py / r2_run.py) as in PROBLEM.md:
# (last argument 'fast': without the stroke statistics) four error counts, every error with its place and score, regions on priors, calcification statistics (strokes found by size,
# answers on and away from paint). With ref_dir: the regions that differ from the reference run.
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/lab/reviews/M2')
from t0_evalreg import evaluate, targets
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
def load(d): return {w: pickle.load(open(f'{d}/{w}.pkl', 'rb')) for w in WOMEN}
def answers(R): return {(w, im): [r for r in R[w][im]['regs'] if r[2] >= R[w][im]['region_threshold']] for w in WOMEN for im in IM}
def status(w, im, ans):
    """per answer region: index of the target it finds (or -1); per target: found."""
    n, dts = targets(w, im); st = []
    for (cy, cx, sc) in ans:
        d = [dt[int(round(cy)), int(round(cx))] for dt in dts]
        st.append(int(np.argmin(d)) if n and min(d) <= 2.0 else -1)
    return n, st
def summary(R, verbose=True):
    ans = answers(R); e = evaluate({k: v for k, v in ans.items() if 'recent' in k[1]}, WOMEN)
    npri = sum(len(v) for k, v in ans.items() if 'prior' in k[1])
    line = f"{e['regions_missed']} missed / {e['regions_false']} false / {len(e['women_missed'])} women missed {e['women_missed']} / {len(e['women_false'])} false women {e['women_false']} / {npri} regions on priors"
    if verbose:
        print(line)
        for w in WOMEN:
            for im in IM[:2]:
                n, st = status(w, im, ans[(w, im)])
                if n > len(set(s for s in st if s >= 0)): print(f'  MISS  {w} {im}: {n-len(set(s for s in st if s >= 0))} of {n} targets')
                seen = set()
                for (cy, cx, sc), s in sorted(zip(ans[(w, im)], st), key=lambda t: -t[0][2]):
                    if s < 0 or s in seen: print(f'  FALSE {w} {im} ({cy:.0f},{cx:.0f}) score {sc:.2f}')
                    seen.add(s)
    return line, ans, e
def mcstats(R):
    ns = np.zeros(4, int); nf = np.zeros(4, int); nin = 0; nout = 0; bins = [0, 0.3, 1.0, 1.5, 99]
    for w in WOMEN:
        for im in IM:
            o = R[w][im]; mc = np.asarray(o['mc']).reshape(-1, 3); mc = mc[mc[:, 2] >= o['mc_threshold']]
            tg = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
            sl, n = ndi.label(tg['mc_mask'] > 0, structure=np.ones((3, 3)))
            if n:
                d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True); near = np.where(d <= 4, sl[idx[0], idx[1]], 0)
                st = near[np.clip(np.round(mc[:, 0]).astype(int), 0, sl.shape[0]-1), np.clip(np.round(mc[:, 1]).astype(int), 0, sl.shape[1]-1)]
                dia = 2*np.sqrt(np.bincount(sl.ravel())[1:]/np.pi)*px; cl = np.digitize(dia, bins)-1
                hit = np.zeros(n+1, bool); hit[st[st > 0]] = True
                for c in range(4): ns[c] += (cl == c).sum(); nf[c] += hit[1:][cl == c].sum()
                nin += int((st > 0).sum()); nout += int((st == 0).sum())
            else: nout += len(mc)
    print('strokes found by diameter (mm) <0.3: %d/%d | 0.3-1: %d/%d | 1-1.5: %d/%d | >=1.5: %d/%d | answers on paint %d, away %d' % (nf[0], ns[0], nf[1], ns[1], nf[2], ns[2], nf[3], ns[3], nin, nout))
if __name__ == '__main__':
    fast = 'fast' in sys.argv; sys.argv = [a for a in sys.argv if a != 'fast']       # fast: regions only (the stroke statistics take minutes)
    R = load(sys.argv[1]); line, ans, e = summary(R)
    if not fast: mcstats(R)
    t = np.array([R[w]['time'] for w in WOMEN]); print('time per woman (s): median %.0f max %.0f' % (np.median(t), t.max()))
    if len(sys.argv) > 2:
        A0 = answers(load(sys.argv[2]))
        for k in sorted(ans):
            a = {(round(r[0]/30), round(r[1]/30)): r for r in ans[k]}; b = {(round(r[0]/30), round(r[1]/30)): r for r in A0[k]}
            for q in a.keys()-b.keys(): print(f'  + {k[0]} {k[1]} ({a[q][0]:.0f},{a[q][1]:.0f}) {a[q][2]:.2f}')
            for q in b.keys()-a.keys(): print(f'  - {k[0]} {k[1]} ({b[q][0]:.0f},{b[q][1]:.0f}) {b[q][2]:.2f}')
