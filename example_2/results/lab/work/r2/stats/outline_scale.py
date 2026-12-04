"""Task B (C6): can the frame's scale be read from the outlines of the answered objects?
python3 work/r2/stats/outline_scale.py RUN NPROC [outline_step]
answered objects: posterior >= 1/2 (L >= 0) in work/r2/runs/RUN/fit.pkl. Truth (evaluation only): median sqrt(h w) of
the frame's AT boxes (also layout_tools.frame_at_size). Writes work/r2/tables/outline_scale_RUN.tsv and prints tables."""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0, 'work/r2/pipe'); sys.path.insert(0, 'work/r2/stats'); sys.path.insert(0, 'work/r2/layout')
import m3, outline as OL
P = dict(m3.P3)

def one(args):
    f, y, x, r = args
    if len(y) == 0: return f, dict(r_eq=np.zeros(0), elong=np.zeros(0), vis=np.zeros(0), S=np.zeros(0))
    rgb = np.load('data/%s/rgb.npy' % f); o = OL.outlines_for(rgb, y, x, r, P)
    return f, dict(r_eq=o['r_eq'], elong=o['elong'], vis=o['vis'], S=o['S'], curves=o['curves'])

def session(f):
    n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')

def est(d):
    """s_hat = upper quartile of the answered objects' diameters + 4 px (box margin, 2 px a side)"""
    return np.percentile(d, 75) + 4 if len(d) else np.nan

if __name__ == '__main__':
    run = sys.argv[1]; npr = int(sys.argv[2]);
    if len(sys.argv) > 3: P['outline_step'] = int(sys.argv[3])
    F = pickle.load(open('work/r2/runs/%s/fit.pkl' % run, 'rb'))['res']
    jobs = []
    for f in sorted(F):
        r_ = F[f]; a = r_['L'] >= 0; jobs.append((f, r_['y'][a], r_['x'][a], r_['r'][a]))
    with Pool(npr) as p: out = dict(p.map(one, jobs, chunksize=4))
    pickle.dump(dict(jobs=jobs, out=out), open('work/r2/cache/outline_scale_%s.pkl' % run, 'wb'))
    import layout_tools as lt
    rows = []
    for (f, y, x, r) in jobs:
        t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); b = t['boxes']
        at = np.array([str(c).startswith('at') for c in t['classes']], bool)
        s_at = np.median(np.sqrt((b[at, 2] - b[at, 0]) * (b[at, 3] - b[at, 1]))) if at.any() else np.nan
        o = out[f]
        rows.append((f, session(f), len(y), s_at, lt.frame_at_size(f), est(2 * o['r_eq']), est(2 * np.asarray(r)),
                     est(2 * o['r_eq'][o['vis'] >= 0.999]) if len(y) else np.nan,
                     np.median(o['elong']) if len(y) else np.nan))
    with open('work/r2/tables/outline_scale_%s.tsv' % run, 'w') as fh:
        fh.write('frame\tsession\tn_ans\ts_AT_boxes\ts_layout\ts_hat_outline\ts_hat_ring\ts_hat_outline_fullvis\tmed_elong\n')
        for rw in rows: fh.write('\t'.join(str(v) if isinstance(v, (str, int)) else '%.2f' % v for v in rw) + '\n')
    R = rows
    def share(sel, col, truth=3):
        v = [(rw[col] / rw[truth]) for rw in R if sel(rw) and np.isfinite(rw[col]) and np.isfinite(rw[truth])]
        v = np.array(v)
        if len(v) == 0: return '-'
        return '%.2f (n=%d, med ratio %.2f)' % ((np.abs(np.log(v)) < np.log(1.25)).mean(), len(v), np.median(v))
    print('run', run, 'frames', len(R), 'with AT boxes', sum(np.isfinite(rw[3]) for rw in R))
    for name, col in [('outline', 5), ('ring', 6), ('outline, fully visible only', 7)]:
        for tname, tc in [('AT boxes', 3), ('layout', 4)]:
            print('%-28s vs %-8s all: %s' % (name, tname, share(lambda rw: True, col, tc)))
        for s in ['morning', 'noon', 'afternoon']: print('    %-10s %s' % (s, share(lambda rw: rw[1] == s, col)))
        for lo, hi in [(1, 1), (2, 3), (4, 6), (7, 999)]: print('    answers %d-%d: %s' % (lo, hi, share(lambda rw: lo <= rw[2] <= hi, col)))
