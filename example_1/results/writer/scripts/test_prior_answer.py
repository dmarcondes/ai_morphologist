"""Were the groups of the test errors already in the prior exam? A measure from the scored outputs alone.

    python3 -B test_prior_answer.py           -> work/test_prior_answer.txt

The prior images of the test were not given; the operator's answers to them were (test/writer/outputs/<woman>/
<view>_prior.npz: every object with its place and score, and the regions answered on the prior exam). For a group of
the recent image with k members this script finds the one shift, of at most 30 mm in image coordinates, that brings
the largest number m of members within 1 mm of distinct prior objects with S >= -3 (every shift that puts a member on
a prior object is tried). It is not the operator's rule of time: no nipple frame, no registration, no probability,
and the pixel size of the prior image, which is not given, is taken equal to that of the recent image. The same
measure against the prior image of the same view of each of the other 59 women gives what chance does: m0 = the
median, and the share of the 59 with a count at least as large as m.
Groups: every answer region that found none (work/test_errors.pkl), every group on a target that was found, and the
groups that the operator answers without the prior exam and that are absent from the scored answer (removed by a rule
of time). The script also lists, per image, the regions answered on the prior exam."""
import sys, os, json, pickle, math, glob
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import evaluate as EV                      # noqa: E402

REC = os.path.join(WR, 'work', 'test', 'recent'); CASES = os.path.join(WR, 'test', 'cases'); OUTS = os.path.join(WR, 'test', 'writer', 'outputs')
RHO = 1.0; TMAX = 30.0
OUT = open(os.path.join(WR, 'work', 'test_prior_answer.txt'), 'w')


def P(*a):
    s = ' '.join(str(x) for x in a); print(s); OUT.write(s+'\n')


def prior_objects(w, view):
    z = np.load(os.path.join(OUTS, w, view+'_prior.npz')); mc = z['mc']
    return mc[mc[:, 2] >= -3.0][:, :2] if len(mc) else np.zeros((0, 2))


def best_shift(M, Q):
    """M (k,2), Q (n,2) in mm: the largest number of members within RHO of distinct points of Q under one shift |t| <= TMAX."""
    if len(Q) == 0: return 0, None
    tr = cKDTree(Q); best = (0, None)
    for i in range(len(M)):
        for j in tr.query_ball_point(M[i], TMAX):
            t = Q[j]-M[i]; d, nn = tr.query(M+t)
            m = len(set(nn[d <= RHO].tolist()))
            if m > best[0]: best = (m, t)
    return best


def main():
    E = pickle.load(open(os.path.join(WR, 'work', 'test_errors.pkl'), 'rb'))
    women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(OUTS, 'tst*')))
    cases = sorted(os.path.basename(d) for d in glob.glob(os.path.join(CASES, 'tst*')))
    groups = []
    for a in E['false']:
        if a['g'] is not None: groups.append(dict(w=a['w'], n=a['n'], kind='false', mem=a['g']['mem'], score=a['score'], cy=a['cy'], cx=a['cx']))
    for w in cases:
        I = pickle.load(open(os.path.join(REC, w, 'internals.pkl'), 'rb'))
        for n in ('CC_recent', 'MLO_recent'):
            px = I['px'][n]; z = np.load(os.path.join(OUTS, w, n+'.npz')); tm = np.load(os.path.join(CASES, w, n+'_target.npz'))['region_mask']
            nt, nmiss, nfa, ans = EV.image_errors(z['region_labels'], z['region_scores'], float(z['region_threshold']), tm, px)
            zr = np.load(os.path.join(REC, w, n+'.npz')); thr = float(zr['region_threshold'])
            rec = [ndi.center_of_mass(zr['region_labels'] == k+1) for k, s in enumerate(zr['region_scores']) if s > thr]
            Dt = ndi.distance_transform_edt(tm == 0)*px if nt else None
            for g in I[n]['regions']:
                a = next((x for x in ans if math.hypot(x['cy']-g['cy'], x['cx']-g['cx']) <= 3), None)
                notime = any(math.hypot(c[0]-g['cy'], c[1]-g['cx']) <= 3 for c in rec)
                if a is not None and a['hit']: groups.append(dict(w=w, n=n, kind='found', mem=g['mem'], score=a['score'], cy=g['cy'], cx=g['cx']))
                if a is None and notime:
                    dT = float(Dt[int(round(g['cy'])), int(round(g['cx']))]) if nt else np.inf
                    groups.append(dict(w=w, n=n, kind='removed, in a target' if dT <= 2 else 'removed, elsewhere', mem=g['mem'], score=g['score'], cy=g['cy'], cx=g['cx']))
    Q = {(w, v): prior_objects(w, v) for w in women for v in ('CC', 'MLO')}
    P(f'groups of the recent images against the objects of the prior exam (one shift of at most {TMAX:g} mm, within {RHO:g} mm); m of k matched; '
      'm0 = median over the prior images of the other 59 women; p = share of them with at least m')
    rows = []
    for g in sorted(groups, key=lambda g: (g['kind'], g['w'], g['n'], -g['score'])):
        w, n = g['w'], g['n']; v = n.split('_')[0]
        I = pickle.load(open(os.path.join(REC, w, 'internals.pkl'), 'rb')); px = I['px'][n]; M = I[n]['o'][g['mem']][:, :2]*px; k = len(M)
        m, t = best_shift(M, Q[(w, v)]*px)
        ctl = np.array([best_shift(M, Q[(u, v)]*px)[0] for u in women if u != w])
        zp = np.load(os.path.join(OUTS, w, v+'_prior.npz')); thr = float(zp['region_threshold'])
        pr = [(ndi.center_of_mass(zp['region_labels'] == i+1), float(s)) for i, s in enumerate(zp['region_scores']) if s > thr]
        near = None
        if t is not None and pr:
            c = np.array([g['cy'], g['cx']])*px+t
            near = min(((float(np.hypot(*(np.array(cc)*px-c))), s) for cc, s in pr), key=lambda x: x[0])
        g.update(m=m, k=k, m0=float(np.median(ctl)), p=float((ctl >= m).mean()), near=near)
        rows.append(g)
        P(f"  {g['kind']:20s} {w} {v:3s} score {g['score']:6.2f} k {k:2d} m {m:2d} m0 {g['m0']:.0f} p {g['p']:.2f} shift "
          + (f"({t[0]:+.1f}, {t[1]:+.1f}) mm" if t is not None else 'none')
          + (f"; nearest region of the prior answer after the shift: {near[0]:.1f} mm, score {near[1]:.2f}" if near else '; no region in the prior answer'))
    P('')
    for kind in ('false', 'found', 'removed, in a target', 'removed, elsewhere'):
        R = [g for g in rows if g['kind'] == kind]
        if not R: continue
        full = sum(1 for g in R if g['m'] == g['k']); most = sum(1 for g in R if g['m'] >= max(3, math.ceil(2*g['k']/3)))
        sig = sum(1 for g in R if g['p'] <= 0.05); nearreg = sum(1 for g in R if g['near'] and g['near'][0] <= 15)
        P(f"{kind}: {len(R)} groups; all members matched {full}; at least two thirds (and three) matched {most}; m reached by at most 5 % of the other women {sig}; "
          f"a region of the prior answer within 15 mm after the shift {nearreg}; median m/k {np.median([g['m']/g['k'] for g in R]):.2f}")
    pickle.dump(rows, open(os.path.join(WR, 'work', 'test_prior_answer.pkl'), 'wb'))
    P(''); P('regions answered on the prior exam (final scores), per image of the cases:')
    for w in cases:
        s = []
        for v in ('CC', 'MLO'):
            zp = np.load(os.path.join(OUTS, w, v+'_prior.npz')); zr = np.load(os.path.join(OUTS, w, v+'_recent.npz'))
            s.append(f"{v} prior {np.round(zp['region_scores'][zp['region_scores'] > float(zp['region_threshold'])], 2).tolist()} recent "
                     f"{np.round(zr['region_scores'][zr['region_scores'] > float(zr['region_threshold'])], 2).tolist()}")
        P(f'  {w}: ' + '; '.join(s))
    # all 60 women: regions answered on the prior and on the recent exam
    has = {}
    import csv
    for r in csv.DictReader(open(os.path.join(WR, 'test', 'writer', 'errors_by_woman.csv'))): has[r['woman']] = r['has_suspicious_region'] == 'True'
    for sel, name in ((True, 'women with targets'), (False, 'women without targets')):
        npr = nre = wpr = wre = 0
        for w in women:
            if has[w] != sel: continue
            a = b = 0
            for v in ('CC', 'MLO'):
                zp = np.load(os.path.join(OUTS, w, v+'_prior.npz')); zr = np.load(os.path.join(OUTS, w, v+'_recent.npz'))
                a += int((zp['region_scores'] > float(zp['region_threshold'])).sum()); b += int((zr['region_scores'] > float(zr['region_threshold'])).sum())
            npr += a; nre += b; wpr += a > 0; wre += b > 0
        P(f'{name}: regions answered on the prior images {npr} (women with at least one: {wpr} of 30); on the recent images {nre} (women with at least one: {wre})')


if __name__ == '__main__':
    main()
