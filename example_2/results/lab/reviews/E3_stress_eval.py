"""E3 stress: evaluator written from PROBLEM.md, applied to the E3 re-runs (/tmp/revE3/stress/out/<set>.pkl) and to the
lab's stored runs (work/r2/runs/final_r3, work/r2/runs/final_r2, work/r3/runs/final_r3).

Rule (PROBLEM.md): answers = rows with score >= threshold; a target is found if an answer point lies inside its box or
within 2 px of it (Euclidean distance from the point to the box rectangle [y0..y1] x [x0..x1] <= 2); one-to-one;
answer points served in decreasing score; a point that can reach several free boxes takes the one it is closest to
(distance to the rectangle, 0 inside; ties by distance to the box centre).
Variant 'lab' (work/lib/evalmines.py): box enlarged by 2 px in each coordinate (Chebyshev), nearest centre.
usage: python3 -B reviews/E3_stress_eval.py > /tmp/revE3/stress/eval.txt
"""
import os, sys, pickle, json
sys.dont_write_bytecode = True
import numpy as np

LAB = '/lab'
OUT = '/tmp/revE3/stress/out'
SES = ['morning', 'noon', 'afternoon']

def session_of(fid):
    i = int(fid[1:]); return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')

_GT = {}
def gt(fid):
    if fid not in _GT:
        t = np.load(os.path.join(LAB, 'data', fid, 'frame_target.npz'), allow_pickle=True)
        _GT[fid] = (np.asarray(t['boxes'], float).reshape(-1, 4), np.array([str(c) for c in t['classes']]))
    return _GT[fid]

def dist_rect(y, x, B):
    dy = np.maximum(np.maximum(B[:, 0] - y, y - B[:, 2]), 0); dx = np.maximum(np.maximum(B[:, 1] - x, x - B[:, 3]), 0)
    return np.hypot(dy, dx), np.maximum(dy, dx)

def match(ans, B, rule='problem', tol=2.0):
    """ans (n,3) thresholded. -> assign (box index or -1 per answer), taken (per box)"""
    assign = -np.ones(len(ans), int); taken = np.zeros(len(B), bool)
    if len(B) == 0: return assign, taken
    cy = (B[:, 0] + B[:, 2]) / 2; cx = (B[:, 1] + B[:, 3]) / 2
    for i in np.argsort(-ans[:, 2], kind='stable'):
        y, x = ans[i, :2]; de, dc = dist_rect(y, x, B)
        dcen = np.hypot(cy - y, cx - x)
        if rule == 'problem':
            ok = (de <= tol) & ~taken
            if not ok.any(): continue
            c = np.where(ok)[0]; j = c[np.lexsort((dcen[c], de[c]))[0]]
        else:
            ok = (dc <= tol) & ~taken
            if not ok.any(): continue
            c = np.where(ok)[0]; j = c[np.argmin(dcen[c])]
        assign[i] = j; taken[j] = True
    return assign, taken

def count(mines, thr, fid, rule='problem', boxes=None, classes=None):
    if boxes is None: boxes, classes = gt(fid)
    m = np.asarray(mines, float).reshape(-1, 3); m = m[m[:, 2] >= thr]
    a, tk = match(m, boxes, rule)
    ap = np.array([c.startswith('ap') for c in classes], bool)
    return dict(ap=int((~tk & ap).sum()), at=int((~tk & ~ap).sum()), fa=int((a < 0).sum()), ans=m, assign=a, taken=tk)

def totals(R, rule='problem'):
    """R: {fid: (mines, thr)} -> dict session -> [ap, at, fa]"""
    t = {s: [0, 0, 0] for s in ['all'] + SES}
    for fid, (m, thr) in R.items():
        c = count(m, thr, fid, rule)
        for s in ('all', session_of(fid)):
            t[s][0] += c['ap']; t[s][1] += c['at']; t[s][2] += c['fa']
    return t

def mine_run(s):
    p = os.path.join(OUT, s + '.pkl')
    if not os.path.exists(p): return None
    d = pickle.load(open(p, 'rb')); return {f: (v['mines'], v['thr']) for f, v in d.items()}, d

def stored(path):
    if not os.path.exists(path): return None
    z = np.load(path); return {f: (z[f], float(z[f + '_thr'])) for f in z.files if not f.endswith('_thr')}

def fmt(t): return '%d / %d / %d' % tuple(t)

def main():
    rows = [('therm_q16', 'r2', 'therm_q16', (86, 53, 226)), ('vis_jpeg', 'r2', 'vis_jpeg', (128, 125, 137)),
            ('cam_20_0', 'r3', 'cam_20_0', (109, 210, 98)), ('vis_green', 'r2', 'vis_green', (100, 67, 170))]
    print('## Main rows (217 frames): AP missed / AT missed / answers on no box, at the operator threshold')
    for s, where, sname, rep in rows:
        L = mine_run(s)
        sp = os.path.join(LAB, 'work', where, 'runs', 'final_r3', sname + '.npz'); S = stored(sp)
        print('\n### %s   (report %d/%d/%d)' % (s, *rep))
        if L is None: print('  E3 re-run missing'); continue
        R, D = L
        errs = [f for f, v in D.items() if v['error']]
        sec = np.array([v['seconds'] for v in D.values()]); thr = sorted(set(v['thr'] for v in D.values()))
        print('  E3 re-run: frames %d, operator errors %d, thresholds %s, seconds median %.1f max %.1f' % (len(R), len(errs), thr, np.median(sec), sec.max()))
        same = [f for f in R if f in S and np.array_equal(R[f][0], S[f][0]) and R[f][1] == S[f][1]]
        print('  rows identical to stored %s: %d of %d frames (stored has %d)' % (os.path.relpath(sp, LAB), len(same), len(R), len(S)))
        diff = sorted(set(R) - set(same))
        if diff: print('  frames differing:', ' '.join(diff[:30]))
        for rule in ('problem', 'lab'):
            t = totals(R, rule)
            print('  E3 re-run, rule %-7s: all %s | morning %s | noon %s | afternoon %s' % (rule, fmt(t['all']), fmt(t['morning']), fmt(t['noon']), fmt(t['afternoon'])))
        t = totals(S, 'problem')
        print('  stored run, rule problem: all %s | morning %s | noon %s | afternoon %s' % (fmt(t['all']), fmt(t['morning']), fmt(t['noon']), fmt(t['afternoon'])))
    # dev reference (stored, not re-run) for the extra-answer analysis
    print('\n### dev (stored work/r2/runs/final_r3/dev.npz, not re-run; report 90/61/142)')
    DEV = stored(os.path.join(LAB, 'work', 'r2', 'runs', 'final_r3', 'dev.npz'))
    for rule in ('problem', 'lab'):
        t = totals(DEV, rule); print('  rule %-7s: all %s | morning %s | noon %s | afternoon %s' % (rule, fmt(t['all']), fmt(t['morning']), fmt(t['noon']), fmt(t['afternoon'])))
    q16_analysis(DEV)

def q16_analysis(DEV):
    sys.path.insert(0, '/tmp/revE3/stress/lab/layout'); import layout_tools as LT
    L = mine_run('therm_q16')
    if L is None: return
    Q = L[0]
    R2 = stored(os.path.join(LAB, 'work', 'r2', 'runs', 'final_r2', 'therm_q16.npz'))
    R2dev = stored(os.path.join(LAB, 'work', 'r2', 'runs', 'final_r2', 'dev.npz'))
    print('\n## therm_q16: answers on no box')
    print('round-2 operator (stored final_r2/therm_q16.npz), rule problem: %s;  round-2 dev: %s' % (fmt(totals(R2)['all']), fmt(totals(R2dev)['all'])))
    per = []
    for fid in sorted(Q):
        cq = count(*Q[fid], fid); cd = count(*DEV[fid], fid); c2 = count(*R2[fid], fid)
        per.append((fid, cq['fa'], cd['fa'], c2['fa'], len(cq['ans']), len(gt(fid)[0])))
    per = np.array(per, dtype=object)
    three = ['f0193', 'f0195', 'f0196']
    print('frames f0193, f0195, f0196: q16 FA / dev FA / round-2 q16 FA / q16 answers / boxes, AT size (layout px):')
    for r in per:
        if r[0] in three: print('  %s  %d / %d / %d / %d / %d  AT size %.1f registered %s' % (*r, LT.frame_at_size(r[0]), LT.registered(r[0])))
    s3 = sum(r[1] for r in per if r[0] in three); s3r2 = sum(r[3] for r in per if r[0] in three); s3d = sum(r[2] for r in per if r[0] in three)
    print('  sum over the three: q16 %d (report 61), round-2 q16 %d (report 15), dev %d' % (s3, s3r2, s3d))
    tot_q = sum(r[1] for r in per); tot_d = sum(r[2] for r in per)
    print('total FA q16 %d, dev %d, difference %+d; outside the three frames: q16 %d, dev %d (%+d)' % (tot_q, tot_d, tot_q - tot_d, tot_q - s3, tot_d - s3d, tot_q - s3 - (tot_d - s3d)))
    d = sorted(per, key=lambda r: -(r[1] - r[2]))
    print('frames with the largest increase q16 FA - dev FA (fid: q16 / dev / AT size):')
    print('  ' + '; '.join('%s: %d/%d/%.0f' % (r[0], r[1], r[2], LT.frame_at_size(r[0])) for r in d[:12]))
    inc = np.array([r[1] - r[2] for r in per])
    print('frames with more FA under q16: %d; fewer: %d; equal: %d' % ((inc > 0).sum(), (inc < 0).sum(), (inc == 0).sum()))
    for s in SES:
        print('  session %-9s FA q16 %d dev %d' % (s, sum(r[1] for r in per if session_of(r[0]) == s), sum(r[2] for r in per if session_of(r[0]) == s)))
    ats = np.array([LT.frame_at_size(f) for f in sorted(Q)])
    print('AT size (px) over the 217 frames: median %.1f, min %.1f; the 3 frames are ranks (smallest first) %s' % (
        np.nanmedian(ats), np.nanmin(ats), [int((ats < LT.frame_at_size(f)).sum()) + 1 for f in three]))
    # properties of the no-box answers
    def fa_props(RUN, fids):
        out = []
        for fid in fids:
            c = count(*RUN[fid], fid); m = c['ans'][c['assign'] < 0]
            B = gt(fid)[0]; A = LT.frame_at_size(fid)
            cl = LT.classify_points(fid, m[:, :2]) if len(m) else None
            for k, (y, x, sc) in enumerate(m):
                dmin = dist_rect(y, x, B)[0].min() if len(B) else np.inf
                out.append((fid, y, x, sc, dmin, dmin / A, cl['site'][k] if cl else -1, cl['dist_at'][k] if cl else np.nan))
        return out
    for lab, fids in (('the 3 frames', three), ('the other 214 frames', [f for f in sorted(Q) if f not in three])):
        for nm, RUN in (('q16', Q), ('dev', DEV)):
            P = fa_props(RUN, fids)
            if not P: print('%s %s: none' % (lab, nm)); continue
            sc = np.array([p[3] for p in P]); dm = np.array([p[4] for p in P]); da = np.array([p[5] for p in P])
            site = np.array([p[6] for p in P]); dsite = np.array([p[7] for p in P], float)
            print('%-22s %-3s: n %3d | score median %.2f, q10 %.2f, q90 %.2f, max %.2f | dist to nearest box px median %.1f, <=10 px %d, <=1 AT %d, >3 AT %d | at an unboxed layout site (0.5 AT) %d, registered pts %d, their dist to nearest layout site (AT) median %.1f' % (
                lab, nm, len(P), np.median(sc), np.quantile(sc, .1), np.quantile(sc, .9), sc.max(), np.median(dm), (dm <= 10).sum(), (da <= 1).sum(), (da > 3).sum(),
                (site >= 0).sum(), np.isfinite(dsite).sum(), np.nanmedian(dsite) if np.isfinite(dsite).any() else np.nan))
            fr = sorted(set(p[0] for p in P)); sc_hi = (sc >= 5).sum()
            print('%-22s %-3s: in %d frames; score >= 5: %d; share of no-box answers with score in [0, 1): %.2f' % (lab, nm, len(fr), sc_hi, np.mean(sc < 1)))
    P = fa_props(Q, three)
    yx = np.array([(p[1], p[2]) for p in P])
    print('3 frames, q16 no-box answers: y range %d..%d (median %d), x range %d..%d (median %d); share with 250<=y<=380 and 190<=x<=370: %.2f' % (
        yx[:, 0].min(), yx[:, 0].max(), np.median(yx[:, 0]), yx[:, 1].min(), yx[:, 1].max(), np.median(yx[:, 1]),
        np.mean((yx[:, 0] >= 250) & (yx[:, 0] <= 380) & (yx[:, 1] >= 190) & (yx[:, 1] <= 370))))
    print('no-box answers in the 3 frames under q16 (fid y x score dist_px dist_AT site):')
    for p in P: print('  %s %5.1f %5.1f %6.2f %6.1f %5.2f %d' % p[:7])
    # same location in dev?  match q16 no-box answers to dev answers (any score) within 3 px
    for fid in three:
        c = count(*Q[fid], fid); m = c['ans'][c['assign'] < 0]; dv = DEV[fid][0]
        cd = count(*DEV[fid], fid)
        near = [np.hypot(dv[:, 0] - y, dv[:, 1] - x).min() <= 3 if len(dv) else False for y, x, _ in m]
        sc_dev = [dv[np.argmin(np.hypot(dv[:, 0] - y, dv[:, 1] - x)), 2] if len(dv) else np.nan for y, x, _ in m]
        print('  %s: %d q16 no-box answers, %d have a dev candidate row within 3 px (dev score of the nearest: median %.2f); dev answers %d, dev no-box %d, boxes %d' % (
            fid, len(m), sum(near), np.nanmedian(sc_dev) if len(m) else np.nan, len(cd['ans']), cd['fa'], len(gt(fid)[0])))

if __name__ == '__main__':
    main()
