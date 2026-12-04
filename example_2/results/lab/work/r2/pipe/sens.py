"""Sensitivity of the final configuration to its constants: each row changes one constant, refits every dev frame
from the cached candidate tables, applies the spacing law, and reports the triple (sensors only | final).
  python3 work/r2/pipe/sens.py CACHE PRIOR.pkl LAYOUT.pkl OUT [nproc] [base k=v ...]"""
import os, sys, json, pickle, copy, numpy as np, multiprocessing as mp
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.path.insert(0, 'work/r2/pipe'); import m3, run3, layout
cache, pf, lf, outn = sys.argv[1:5]; nproc = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 4
base = {}
for a in sys.argv[5:]:
    if '=' in a: k, v = a.split('=', 1); base[k] = json.loads(v)
C = pickle.load(open('work/r2/cache/%s.pkl' % cache, 'rb')); PR = pickle.load(open(pf, 'rb')); LH = pickle.load(open(lf, 'rb'))
def scale_prior(f): return dict(a=[(1 + (s - 1) * f, r * f) for s, r in PR['a']], q=[(1 + (x - 1) * f, 1 + (y - 1) * f) for x, y in PR['q']])
ROWS = [('final configuration', {}, {}, 1.0),
        ('tail = top 20% of the list', dict(tail_frac=0.2), {}, 1.0), ('tail = top 40%', dict(tail_frac=0.4), {}, 1.0),
        ('tail at least 25 values', dict(tail_min=25), {}, 1.0), ('tail at least 60 values', dict(tail_min=60), {}, 1.0),
        ('largest 50% of the excesses censored', dict(tail_keep=0.5), {}, 1.0), ('largest 10% censored', dict(tail_keep=0.9), {}, 1.0),
        ('s_ref = 1.5', dict(s_ref=1.5), {}, 1.0), ('s_ref = 3', dict(s_ref=3.0), {}, 1.0),
        ('link at log-odds -1', dict(link=-1.0), {}, 1.0), ('link at log-odds -3', dict(link=-3.0), {}, 1.0),
        ('band pseudo-count 0.1', dict(band_smooth=0.1), {}, 1.0), ('band pseudo-count 1', dict(band_smooth=1.0), {}, 1.0),
        ('priors of a, q at half weight', {}, {}, 0.5), ('priors of a, q at double weight', {}, {}, 2.0), ('priors of a, q at one tenth', {}, {}, 0.1),
        ('2 candidates per mine in the prior of lambda', dict(mines_rate=0.399 / 2), {}, 1.0), ('5 candidates per mine', dict(mines_rate=0.399 / 5), {}, 1.0),
        ('prior of lambda on mines (unit error of the first version)', dict(mines_rate=0.399), {}, 1.0),
        ('thermal q free across bands (no order constraint)', dict(_bandq=(False, False)), {}, 1.0),
        ('spacing: at least 3 anchors', {}, dict(min_anchors=3), 1.0), ('spacing: at least 6 anchors', {}, dict(min_anchors=6), 1.0),
        ('spacing: regularity cv < 0.4', {}, dict(cv_max=0.4), 1.0), ('spacing: cv < 0.6', {}, dict(cv_max=0.6), 1.0),
        ('spacing: one pass (no growth)', {}, dict(_grow=False), 1.0), ('spacing: growth without removal', {}, dict(demote=False), 1.0),
        ('spacing: one law for all objects (that of answered mines)', {}, dict(miss=LH['ans']), 1.0)]
def job(i):
    nm, po, lo, pf_ = ROWS[i]; P = dict(C['P']); P.update(base); P.update({k: v for k, v in po.items() if not k.startswith('_')})
    prior = scale_prior(pf_); bq = po.get('_bandq'); lp = dict(layout.LP); lp.update(LH); lp.update({k: v for k, v in lo.items() if not k.startswith('_')})
    res = {f: m3.fit_cand(O, P, prior, bq, 1, True) for f, O in C['objs'].items()}
    t1 = run3.evaluate(res, full=False)[0].split('\n')[0]
    res2 = {f: dict(r, L=layout.apply(r['y'], r['x'], r['L'], (512, 640), lp, lo.get('_grow', True))[0]) for f, r in res.items()}
    t2 = run3.evaluate(res2, full=False)[0].split('\n')[:2]
    return nm, t1.split('  morn')[0].replace('TRIPLE ', ''), t2[0].replace('TRIPLE ', ''), t2[1]
if __name__ == '__main__':
    with mp.get_context('fork').Pool(nproc) as p: R = p.map(job, range(len(ROWS)), chunksize=1)
    with open('work/r2/tables/sens_%s.txt' % outn, 'w') as fh:
        for r in R:
            s = '%-62s | %s | %s | %s' % r; print(s[:250]); fh.write(s + '\n')
