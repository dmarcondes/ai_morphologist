"""E2 independent evaluator, written from PROBLEM.md alone.
python3 -I reviews/E2_repro_eval.py   (run from the lab root)  -> /tmp/revE2/eval_*.txt  and prints a short summary.

Error definition (PROBLEM.md): an answer point (score >= threshold) finds a target if it lies inside the box or
within 2 px of it (Euclidean distance from the point to the box rectangle; box rows [y0,x0,y1,x1] inclusive pixel
indices, so the rectangle is [y0,y1] x [x0,x1] on pixel coordinates). One-to-one. 'When several could find the same
target, the one with the highest score gets it' -> greedy: answers in decreasing score, each takes one still-free
target it can find. Which target an answer takes when it could find several is not specified; variants:
  G_near : the free target at smallest distance to its box (ties: nearest box centre)        [primary]
  G_cent : the free target with the nearest box centre
  G_first: the free target listed first in frame_target.npz
  MBM    : maximum bipartite matching (maximises found targets; score order ignored)
  G_tol0 : G_near with tolerance 0 (point must be inside the box)
  G_half : G_near with boxes taken as pixel areas [y0-0.5, y1+0.5]
AP = ap_*, AT = at_*. Errors: AP not found, AT not found, answer points that found no target.
"""
import os, sys, glob, json, csv
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

ROOT = os.getcwd()
OUT = os.path.join(ROOT, 'organiser_runs/round_2/outputs')


def box_dist(pts, boxes, pad=0.0):
    y0 = boxes[:, 0][None] - pad; x0 = boxes[:, 1][None] - pad; y1 = boxes[:, 2][None] + pad; x1 = boxes[:, 3][None] + pad
    y = pts[:, 0][:, None]; x = pts[:, 1][:, None]
    dy = np.maximum(np.maximum(y0 - y, y - y1), 0.0); dx = np.maximum(np.maximum(x0 - x, x - x1), 0.0)
    return np.hypot(dy, dx)  # (n_pts, n_boxes)


def match(pts, scores, boxes, mode='G_near'):
    """returns array assign[n_pts] = target index or -1"""
    n, m = len(pts), len(boxes)
    assign = -np.ones(n, int)
    if n == 0 or m == 0:
        return assign
    tol = 0.0 if mode == 'G_tol0' else 2.0
    pad = 0.5 if mode == 'G_half' else 0.0
    D = box_dist(pts, boxes, pad)
    C = D <= tol + 1e-9
    if mode == 'MBM':
        g = csr_matrix(C.astype(np.int8))
        r = maximum_bipartite_matching(g, perm_type='column')  # r[i] = column matched to row i, or -1
        return np.asarray(r, int)
    cy = (boxes[:, 0] + boxes[:, 2]) / 2.0; cx = (boxes[:, 1] + boxes[:, 3]) / 2.0
    Dc = np.hypot(pts[:, 0][:, None] - cy[None], pts[:, 1][:, None] - cx[None])
    order = np.argsort(-scores, kind='stable')
    free = np.ones(m, bool)
    for i in order:
        cand = np.nonzero(C[i] & free)[0]
        if len(cand) == 0:
            continue
        if mode in ('G_near', 'G_tol0', 'G_half'):
            j = cand[np.lexsort((Dc[i, cand], D[i, cand]))[0]]
        elif mode == 'G_cent':
            j = cand[np.argmin(Dc[i, cand])]
        elif mode == 'G_first':
            j = cand[0]
        assign[i] = j; free[j] = False
    return assign


def load_frame(fid):
    o = np.load(os.path.join(OUT, fid + '.npz'))
    mines = np.asarray(o['mines'], float).reshape(-1, 3); thr = float(o['threshold'])
    t = np.load(os.path.join(ROOT, 'data', fid, 'frame_target.npz'))
    boxes = np.asarray(t['boxes'], float).reshape(-1, 4); cls = np.asarray(t['classes']).astype(str)
    tod = json.load(open(os.path.join(ROOT, 'data', fid, 'frame.json')))['time_of_day']
    return mines, thr, boxes, cls, tod


def triple(mines, thr, boxes, cls, mode='G_near'):
    keep = mines[:, 2] >= thr
    P = mines[keep]
    a = match(P[:, :2], P[:, 2], boxes, mode)
    found = np.zeros(len(boxes), bool); found[a[a >= 0]] = True
    ap = np.char.startswith(cls, 'ap'); at = np.char.startswith(cls, 'at')
    return int((ap & ~found).sum()), int((at & ~found).sum()), int((a < 0).sum()), len(P), int(ap.sum()), int(at.sum())


if __name__ == '__main__':
    os.makedirs('/tmp/revE2', exist_ok=True)
    fids = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(OUT, '*.npz')))
    org = {r['frame']: r for r in csv.DictReader(open('organiser_runs/round_2/errors_by_frame.csv'))}
    modes = ['G_near', 'G_cent', 'G_first', 'MBM', 'G_tol0', 'G_half']
    tot = {m: np.zeros(6, int) for m in modes}
    per = {m: {} for m in modes}
    band_pts = 0; band_pts_nobox_inside = 0; band_used = 0; n_ans = 0; band_frames = []
    sess = {}; thr_tab = {}
    thrs = [-2, -1, -0.5, 0, 0.5, 1, 2]
    for fid in fids:
        mines, thr, boxes, cls, tod = load_frame(fid)
        for m in modes:
            t = triple(mines, thr, boxes, cls, m); per[m][fid] = t; tot[m] += t
        # tolerance band
        P = mines[mines[:, 2] >= thr]; n_ans += len(P)
        if len(P) and len(boxes):
            D = box_dist(P[:, :2], boxes)
            dmin = D.min(1)
            inb = (dmin > 0) & (dmin <= 2.0)
            band_pts += int(inb.sum())
            a = match(P[:, :2], P[:, 2], boxes, 'G_near')
            used = np.array([a[i] >= 0 and D[i, a[i]] > 0 for i in range(len(P))])
            band_used += int(used.sum())
            if inb.any(): band_frames.append((fid, int(inb.sum()), int(used.sum())))
        # session breakdown
        s = sess.setdefault(tod, np.zeros(7, int)); s[:6] += per['G_near'][fid]; s[6] += 1
        for th in thrs:
            thr_tab.setdefault(th, np.zeros(6, int))
            thr_tab[th] += triple(mines, th, boxes, cls, 'G_near')
    # frame-by-frame comparison with organiser csv
    diffs = {}
    for m in modes:
        d = []
        for fid in fids:
            r = org[fid]; o = (int(r['ap_missed']), int(r['at_missed']), int(r['false_mines']), int(r['answer_points']), int(r['mines_ap']), int(r['mines_at']))
            if tuple(per[m][fid]) != o: d.append((fid, o, per[m][fid]))
        diffs[m] = d
    L = []
    L.append('frames %d, answer points (score>=thr) %d' % (len(fids), n_ans))
    L.append('organiser summary.json: 91 / 62 / 138')
    for m in modes:
        t = tot[m]
        L.append('%-8s AP missed %3d  AT missed %3d  false %3d | answers %d, AP %d, AT %d | frames differing from organiser csv: %d'
                 % (m, t[0], t[1], t[2], t[3], t[4], t[5], len(diffs[m])))
        for fid, o, me in diffs[m][:30]:
            L.append('     %s organiser (ap,at,false,ans,nap,nat)=%s mine=%s' % (fid, o, me))
    L.append('answer points at 0<d<=2 px from the nearest box (outside every box): %d ; of the G_near matches, %d use the tolerance (matched box at d>0)'
             % (band_pts, band_used))
    L.append('frames with band points (fid, n_band, n_matched_via_tolerance): %s' % band_frames)
    L.append('per session (G_near, own threshold): session frames AP_missed/AP AT_missed/AT false/answers')
    for k in ['morning', 'noon', 'afternoon']:
        s = sess[k]; L.append('  %-9s %3d  %3d/%3d  %3d/%4d  %3d/%4d' % (k, s[6], s[0], s[4], s[1], s[5], s[2], s[3]))
    L.append('threshold sweep (G_near, all frames): thr AP_missed AT_missed false answers')
    for th in thrs:
        t = thr_tab[th]; L.append('  %5.1f  %3d  %3d  %4d  %5d' % (th, t[0], t[1], t[2], t[3]))
    txt = '\n'.join(L)
    open('/tmp/revE2/eval_report.txt', 'w').write(txt + '\n')
    print(txt)
