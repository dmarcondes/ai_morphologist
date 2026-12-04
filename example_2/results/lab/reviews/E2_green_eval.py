"""E2 green evaluator, written from PROBLEM.md. python3 -I reviews/E2_green_eval.py [variants] (from the lab root)
Reads /tmp/revE2/green/out/<variant>/<fid>.npy; writes /tmp/revE2/green/eval_perframe.tsv and prints totals.
Rule: answers = rows with score >= threshold (0). A point finds a target if its Euclidean distance to the box rectangle
[y0,y1]x[x0,x1] (inclusive pixel indices) is <= 2. One-to-one, greedy in decreasing score; an answer that could find
several free targets takes the one at the smallest box distance (ties: nearest box centre).
Errors: AP (ap_*) not found, AT (at_*) not found, answers that found no target."""
import os, sys, json
import numpy as np
ROOT = os.getcwd(); OUT = '/tmp/revE2/green/out'; THR = 0.0

def match(pts, sc, boxes):
    n, m = len(pts), len(boxes); asg = -np.ones(n, int)
    if n == 0 or m == 0: return asg
    y = pts[:, 0][:, None]; x = pts[:, 1][:, None]
    dy = np.maximum(np.maximum(boxes[:, 0][None] - y, y - boxes[:, 2][None]), 0.0)
    dx = np.maximum(np.maximum(boxes[:, 1][None] - x, x - boxes[:, 3][None]), 0.0)
    D = np.hypot(dy, dx); C = D <= 2.0 + 1e-9
    Dc = np.hypot(y - (boxes[:, 0] + boxes[:, 2])[None] / 2, x - (boxes[:, 1] + boxes[:, 3])[None] / 2)
    free = np.ones(m, bool)
    for i in np.argsort(-sc, kind='stable'):
        c = np.nonzero(C[i] & free)[0]
        if len(c): j = c[np.lexsort((Dc[i, c], D[i, c]))[0]]; asg[i] = j; free[j] = False
    return asg

def frame_errors(out, boxes, classes):
    a = out[out[:, 2] >= THR]; asg = match(a[:, :2], a[:, 2], boxes)
    found = np.zeros(len(boxes), bool); found[asg[asg >= 0]] = True
    ap = np.array([c.startswith('ap') for c in classes], bool)
    return int((~found & ap).sum()), int((~found & ~ap).sum()), int((asg < 0).sum()), len(a)

if __name__ == '__main__':
    vs = sys.argv[1].split(',') if len(sys.argv) > 1 else ['orig', 'E', 'A', 'B', 'C', 'D']
    fids = sorted(d for d in os.listdir(os.path.join(ROOT, 'data')) if d.startswith('f'))
    rows = []
    for fid in fids:
        t = np.load(os.path.join(ROOT, 'data', fid, 'frame_target.npz'), allow_pickle=True)
        b = np.asarray(t['boxes'], float).reshape(-1, 4); cl = [str(c) for c in t['classes']]
        r = [fid]
        for v in vs:
            p = os.path.join(OUT, v, fid + '.npy')
            r += list(frame_errors(np.load(p), b, cl)) if os.path.exists(p) else [None] * 4
        rows.append(r)
    with open('/tmp/revE2/green/eval_perframe.tsv', 'w') as f:
        f.write('fid\t' + '\t'.join('%s_%s' % (v, k) for v in vs for k in ('apm', 'atm', 'fa', 'nans')) + '\n')
        for r in rows: f.write('\t'.join(str(x) for x in r) + '\n')
    for i, v in enumerate(vs):
        ok = [r for r in rows if r[1 + 4 * i] is not None]
        s = np.array([r[1 + 4 * i:5 + 4 * i] for r in ok]).sum(0) if ok else None
        print(v, 'frames', len(ok), 'APmiss/ATmiss/false/answers', s)
