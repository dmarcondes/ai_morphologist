"""Evaluation helpers for the outline runs (targets/layouts used for evaluation only).
python3 work/r2/stats/outline_eval.py RUN [RUN ...]  -> border recall and site misses vs c4_P"""
import sys, os, csv, numpy as np
sys.path.insert(0, 'work/lib'); sys.path.insert(0, 'work/r2/layout')
import evalmines, layout_tools as lt
SITES = [201, 109, 301, 112, 204, 320]

def border_recall(run):
    d = np.load('work/r2/runs/%s/dev.npz' % run); n = k = 0; nap = kap = 0
    for f in sorted(x for x in d.files if not x.endswith('_thr')):
        t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); b = t['boxes']
        if len(b) == 0: continue
        c = evalmines.count(d[f], 0.0, b, t['classes'])
        bd = (b[:, 0] <= 1) | (b[:, 1] <= 1) | (b[:, 2] >= 510) | (b[:, 3] >= 638)
        n += bd.sum(); k += (c['taken'] & bd).sum()
    return int(k), int(n)

def site_misses(acc):
    out = {}
    for row in csv.DictReader(open(acc + '_objects.tsv'), delimiter='\t'):
        if row['site'] not in ('', '-') and row['site'].lstrip('-').isdigit() and int(row['site']) in SITES:
            out[int(row['site'])] = (int(row['n_missed']), int(row['n_boxes']))
    return out

if __name__ == '__main__':
    for run in sys.argv[1:]:
        acc = 'work/r2/tables/account_%s' % run if run != 'c4_P' else 'work/r2/tables/account_vis2_ref_c4_P'
        k, n = border_recall(run); sm = site_misses(acc) if os.path.exists(acc + '_objects.tsv') else {}
        print('%-10s border recall %d/%d = %.2f | site misses %s' % (run, k, n, k / max(n, 1),
              ' '.join('%d:%s' % (s, sm.get(s, ('?',))[0]) for s in SITES)))
