"""E1 repro: tasks 1, 2, 5 (output comparison, independent evaluation, truncation check). Read-only on the lab."""
import json, csv, sys, importlib.util
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
LAB = '/lab'
OUT = '/tmp/revE_repro/compare.json'
ids = [f'f{i:04d}' for i in range(1, 218)]

def sess_of(i):
    n = int(i[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')

def dist_box(y, x, b, pad=0.0):
    """Euclidean distance from point (y,x) to rectangle [y0-pad,y1+pad]x[x0-pad,x1+pad] (0 if inside)."""
    dy = np.maximum.reduce([b[:, 0] - pad - y, np.zeros(len(b)), y - b[:, 2] - pad])
    dx = np.maximum.reduce([b[:, 1] - pad - x, np.zeros(len(b)), x - b[:, 3] - pad])
    return np.hypot(dy, dx)

def greedy(pts, boxes, tol=2.0, pad=0.0):
    assign = -np.ones(len(pts), int); taken = np.zeros(len(boxes), bool)
    if len(boxes) == 0: return assign, taken
    cy = (boxes[:, 0] + boxes[:, 2]) / 2; cx = (boxes[:, 1] + boxes[:, 3]) / 2
    for i in np.argsort(-pts[:, 2], kind='stable'):
        y, x = pts[i, :2]
        ok = (dist_box(y, x, boxes, pad) <= tol) & ~taken
        if ok.any():
            c = np.nonzero(ok)[0]; j = c[np.argmin((cy[c] - y) ** 2 + (cx[c] - x) ** 2)]
            assign[i] = j; taken[j] = True
    return assign, taken

def optimal(pts, boxes, tol=2.0):
    assign = -np.ones(len(pts), int); taken = np.zeros(len(boxes), bool)
    if len(boxes) == 0 or len(pts) == 0: return assign, taken
    A = np.array([dist_box(p[0], p[1], boxes) <= tol for p in pts], dtype=np.int8)
    m = maximum_bipartite_matching(csr_matrix(A), perm_type='column')  # for each row (point) matched column or -1
    assign = np.asarray(m); taken[assign[assign >= 0]] = True
    return assign, taken

def counts(assign, taken, ap):
    return dict(ap_miss=int((~taken & ap).sum()), at_miss=int((~taken & ~ap).sum()), fa=int((assign < 0).sum()))

spec = importlib.util.spec_from_file_location('lab_evalmines', f'{LAB}/work/lib/evalmines.py')
em = importlib.util.module_from_spec(spec); spec.loader.exec_module(em)

pred = np.load(f'{LAB}/work/runs/final_r1d/pred.npz', allow_pickle=True)
orgcsv = {r['frame']: r for r in csv.DictReader(open(f'{LAB}/organiser_runs/round_1/errors_by_frame.csv'))}
res = dict(frames={}, notes=[])
for i in ids:
    o = np.load(f'{LAB}/organiser_runs/round_1/outputs/{i}.npz')
    M = np.asarray(o['mines'], float).reshape(-1, 3); thr = float(o['threshold'])
    L = np.asarray(pred[i], float).reshape(-1, 3); lthr = float(pred[i + '_thr'])
    fj = json.load(open(f'{LAB}/data/{i}/frame.json'))
    t = np.load(f'{LAB}/data/{i}/frame_target.npz', allow_pickle=True)
    boxes = np.asarray(t['boxes'], float).reshape(-1, 4); ap = np.array([str(c).startswith('ap') for c in t['classes']], bool)
    r = dict(session_json=fj['time_of_day'], session_id=sess_of(i), thr=thr, lab_thr=lthr, n_rows=len(M), lab_n_rows=len(L))
    # task 1
    Ma = M[M[:, 2] >= thr]; La = L[L[:, 2] >= lthr]
    r['n_ans'] = len(Ma); r['lab_n_ans'] = len(La)
    r['ans_same'] = bool(len(Ma) == len(La) and (len(Ma) == 0 or np.abs(Ma - La).max() <= 1e-6))
    r['full_same'] = bool(M.shape == L.shape and (len(M) == 0 or np.abs(M - L).max() <= 1e-6))
    r['full_maxdiff'] = float(np.abs(M - L).max()) if M.shape == L.shape and len(M) else None
    r['full_bitexact'] = bool(M.shape == L.shape and np.array_equal(M, L))
    # task 5
    r['sorted_desc'] = bool(np.all(np.diff(M[:, 2]) <= 0))
    r['finite'] = bool(np.isfinite(M).all())
    # task 2
    g = counts(*greedy(Ma, boxes), ap); r['mine'] = g
    r['mine_pad05'] = counts(*greedy(Ma, boxes, pad=0.5), ap)
    r['optimal'] = counts(*optimal(Ma, boxes), ap)
    c = em.count(M, thr, boxes, t['classes']); r['lab_eval'] = dict(ap_miss=c['ap_miss'], at_miss=c['at_miss'], fa=c['fa'])
    oc = orgcsv[i]; r['org'] = dict(ap_miss=int(oc['ap_missed']), at_miss=int(oc['at_missed']), fa=int(oc['false_mines']))
    r['org_n'] = dict(ap=int(oc['mines_ap']), at=int(oc['mines_at']), ans=int(oc['answer_points']), crash=oc['crash'], answered=oc['answered'])
    r['n_ap'] = int(ap.sum()); r['n_at'] = int((~ap).sum())
    res['frames'][i] = r
json.dump(res, open(OUT, 'w'), indent=1)
print('wrote', OUT)
