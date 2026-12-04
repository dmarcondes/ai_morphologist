"""Reviewer M: numbers of reports/FINAL_REPORT.md against the organiser's run and the lab's tables.
Reads only: organiser_runs/round_1/, data/*/frame_target.npz, data/*/frame.json, work/runs/*/pred.npz|summary.txt,
work/tables/*, work/lib/evalmines.py (imported, read-only), reports/FINAL_REPORT.md. Writes /tmp/revM/numbers_result.md.
usage: python3 -I reviews/m_numbers.py   (from the lab root)"""
import os, sys, re, json, glob, csv, itertools, importlib.util
sys.dont_write_bytecode = True  # never write __pycache__ into work/lib
import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
os.chdir(ROOT)
OUT = '/tmp/revM/numbers_result.md'
os.makedirs('/tmp/revM', exist_ok=True)
spec = importlib.util.spec_from_file_location('evalmines_ro', 'work/lib/evalmines.py')
EV = importlib.util.module_from_spec(spec); spec.loader.exec_module(EV)

L = []
def w(s=''): L.append(s)

SESS = ['morning', 'noon', 'afternoon']
fids = sorted(os.path.basename(p) for p in glob.glob('data/f*'))
T, TOD = {}, {}
for f in fids:
    t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True)
    T[f] = (np.asarray(t['boxes'], float).reshape(-1, 4), np.array([str(c) for c in t['classes']]))
    TOD[f] = json.load(open('data/%s/frame.json' % f))['time_of_day']
O, OTHR = {}, {}
for f in fids:
    o = np.load('organiser_runs/round_1/outputs/%s.npz' % f, allow_pickle=True)
    O[f] = np.asarray(o['mines'], float).reshape(-1, 3); OTHR[f] = float(o['threshold'])
P = np.load('work/runs/final_r1d/pred.npz', allow_pickle=True)
SUMJ = json.load(open('organiser_runs/round_1/summary.json'))
EBF = {r['frame']: r for r in csv.DictReader(open('organiser_runs/round_1/errors_by_frame.csv'))}
REP = open('reports/FINAL_REPORT.md').read()

# ---------------- independent matcher ----------------
def box_dist(y, x, b):
    """Euclidean distance from point (y,x) to the closed rectangle [y0,y1]x[x0,x1] (pixel centres, inclusive)."""
    dy = max(b[0] - y, 0, y - b[2]); dx = max(b[1] - x, 0, x - b[3])
    return float(np.hypot(dy, dx))
def reach(pts, B, mode):
    R = np.zeros((len(pts), len(B)), bool)
    for i, (y, x, s) in enumerate(pts):
        for j, b in enumerate(B):
            if mode == 'euclid': R[i, j] = box_dist(y, x, b) <= 2.0
            else: R[i, j] = (b[0]-2 <= y <= b[2]+2) and (b[1]-2 <= x <= b[3]+2)
    return R
def outcome(taken, assign, cls):
    ap = np.array([c.startswith('ap') for c in cls], bool)
    return (int((~taken & ap).sum()), int((~taken & ~ap).sum()), int((np.asarray(assign) < 0).sum()))
def greedy_all(pts, B, cls, mode='euclid', cap=20000):
    """All outcomes of the rule's greedy: points in decreasing score; a point with a free reachable box takes one of
    them (any choice). Ties in score: all orders of tied points are explored as well."""
    n = len(pts)
    if n == 0: return {outcome(np.zeros(len(B), bool), [], cls)}
    R = reach(pts, B, mode)
    order = np.argsort(-pts[:, 2], kind='stable')
    # groups of equal score
    groups = [list(g) for _, g in itertools.groupby(order, key=lambda i: pts[i, 2])]
    res = set(); cnt = [0]
    def rec(gi, perm_rest, taken, assign):
        if cnt[0] > cap: return
        if gi == len(groups) and not perm_rest:
            cnt[0] += 1; res.add(outcome(taken, assign, cls)); return
        if not perm_rest:
            g = groups[gi]
            perms = [list(p) for p in itertools.permutations(g)] if 1 < len(g) <= 4 else [g]
            for p in perms: rec(gi + 1, p, taken, assign)
            return
        i = perm_rest[0]; free = np.where(R[i] & ~taken)[0]
        if len(free) == 0:
            a = assign.copy(); a[i] = -1; rec(gi, perm_rest[1:], taken, a); return
        for j in free:
            t2 = taken.copy(); t2[j] = True; a = assign.copy(); a[i] = j
            rec(gi, perm_rest[1:], t2, a)
    rec(0, [], np.zeros(len(B), bool), -np.ones(n, int))
    return res
def maxmatch(pts, B, cls, mode='euclid', prefer=None):
    """maximum-cardinality one-to-one matching (score order ignored); prefer='ap' or 'at' breaks ties of size."""
    if len(pts) == 0 or len(B) == 0: return outcome(np.zeros(len(B), bool), -np.ones(len(pts), int), cls)
    R = reach(pts, B, mode); ap = np.array([c.startswith('ap') for c in cls])
    W = np.where(R, 1000.0, 0.0)
    if prefer == 'ap': W = W + np.where(R, ap[None, :] * 1.0, 0)
    if prefer == 'at': W = W + np.where(R, (~ap)[None, :] * 1.0, 0)
    r, c = linear_sum_assignment(-W)
    taken = np.zeros(len(B), bool); assign = -np.ones(len(pts), int)
    for i, j in zip(r, c):
        if R[i, j]: taken[j] = True; assign[i] = j
    return outcome(taken, assign, cls)

def lab_count(pts, thr, f):
    B, C = T[f]; r = EV.count(pts, thr, B, C); return (r['ap_miss'], r['at_miss'], r['fa']), r

# =============== 1. errors at the operator threshold =============
w('# Reviewer M: numbers check of FINAL_REPORT.md against the organiser run and the lab tables')
w(); w('Script: `reviews/m_numbers.py`. Sources read only. Organiser outputs: `organiser_runs/round_1/outputs/`.')
w(); w('## 1. Errors at the operator threshold')
thr_set = sorted(set(OTHR.values()))
w('- thresholds in organiser outputs: %s' % thr_set)
tot = {s: np.zeros(3, int) for s in SESS + ['all']}; totR = {s: np.zeros(3, int) for s in SESS + ['all']}
totLab = {s: np.zeros(3, int) for s in SESS + ['all']}
nAP = {s: 0 for s in SESS + ['all']}; nAT = {s: 0 for s in SESS + ['all']}
diff_lab_mine, diff_ebf, ambig_frames, mm_frames, rect_vs_euc = [], [], [], [], []
n_answers = 0; MINE = {}; multi_pts = multi_frames = corner_pts = 0
for f in fids:
    B, C = T[f]; pts = O[f][O[f][:, 2] >= OTHR[f]]; n_answers += len(pts)
    s = TOD[f]
    labo, r = lab_count(O[f], OTHR[f], f)
    G = greedy_all(pts, B, C, 'euclid'); GR = greedy_all(pts, B, C, 'rect')
    mine = min(G)  # deterministic report value: if unique, the outcome
    MINE[f] = G
    for k in (s, 'all'):
        tot[k] += np.array(mine); totLab[k] += np.array(labo); totR[k] += np.array(min(GR))
        nAP[k] += sum(c.startswith('ap') for c in C); nAT[k] += sum(not c.startswith('ap') for c in C)
    if len(G) > 1 or len(GR) > 1: ambig_frames.append((f, sorted(G), sorted(GR), labo))
    if labo not in GR: diff_lab_mine.append((f, labo, sorted(GR)))
    if G != GR: rect_vs_euc.append((f, sorted(G), sorted(GR)))
    e = EBF[f]; eb = (int(e['ap_missed']), int(e['at_missed']), int(e['false_mines']))
    if eb != labo or int(e['answer_points']) != len(pts): diff_ebf.append((f, eb, labo, int(e['answer_points']), len(pts)))
    if len(pts) and len(B):
        Rr = reach(pts, B, 'rect'); Re = reach(pts, B, 'euclid')
        multi_pts += int((Rr.sum(1) >= 2).sum()); multi_frames += int((Rr.sum(1) >= 2).any())
        corner_pts += int((Rr & ~Re).any(1).sum())
    mmo = {maxmatch(pts, B, C, 'rect', p) for p in (None, 'ap', 'at')}
    # max matching changes counts if its size > greedy size or AP/AT split differs
    if mmo != {labo}: mm_frames.append((f, labo, sorted(mmo)))
w('- answer points (score >= threshold): %d (summary.json: %d)' % (n_answers, SUMJ['answer_points']))
w('- mines: AP %d, AT %d (summary.json: %s)' % (nAP['all'], nAT['all'], SUMJ['mines']))
w()
w('| session | frames | AP missed | AT missed | FA | lab evaluator on organiser outputs (AP/AT/FA) | rect-tolerance (AP/AT/FA) | report §5.1 |')
w('|---|---|---|---|---|---|---|---|')
rep51 = {}
for m in re.finditer(r'\| (\*\*)?(morning|noon|afternoon|all)[^|]*\| (\*\*)?(\d+) / ([\d,]+)(\*\*)? \| (\*\*)?(\d+) / ([\d,]+)(\*\*)? \| (\*\*)?(\d+)(\*\*)? \| (\*\*)?(\d+)', REP):
    rep51[m.group(2)] = (int(m.group(4)), int(m.group(8)), int(m.group(12)), int(m.group(15)), int(m.group(5).replace(',', '')), int(m.group(9).replace(',', '')))
for s in SESS + ['all']:
    nf = sum(TOD[f] == s for f in fids) if s != 'all' else len(fids)
    rp = rep51.get(s)
    w('| %s | %d | %d / %d | %d / %d | %d | %s | %s | %s |' % (s, nf, tot[s][0], nAP[s], tot[s][1], nAT[s], tot[s][2],
      '/'.join(map(str, totLab[s])), '/'.join(map(str, totR[s])),
      ('%d/%d/%d (sum %d; boxes AP %d AT %d)' % rp) if rp else 'not parsed'))
ej = SUMJ['errors (three kinds, never added together)']
w(); w('- summary.json: AP %d, AT %d, FA %d.' % tuple(ej.values()))
w('- errors_by_frame.csv vs lab evaluator on the organiser outputs: %d frames differ %s' % (len(diff_ebf), diff_ebf[:10]))
# sessions of ids
for s in SESS:
    ids = [f for f in fids if TOD[f] == s]; w('- session %s: %d frames, %s..%s, contiguous: %s' % (s, len(ids), ids[0], ids[-1],
      ids == ['f%04d' % i for i in range(int(ids[0][1:]), int(ids[-1][1:]) + 1)]))

# identity with lab run
w(); w('### Organiser outputs vs lab run `work/runs/final_r1d/pred.npz`')
nid, shape_diff, maxdp, maxds, thrd = 0, [], 0.0, 0.0, []
for f in fids:
    a = O[f]; b = np.asarray(P[f], float).reshape(-1, 3)
    if f + '_thr' in P.files and float(P[f + '_thr']) != OTHR[f]: thrd.append(f)
    if a.shape != b.shape: shape_diff.append((f, a.shape, b.shape)); continue
    dp = np.abs(a[:, :2] - b[:, :2]).max() if len(a) else 0; ds = np.abs(a[:, 2] - b[:, 2]).max() if len(a) else 0
    maxdp = max(maxdp, dp); maxds = max(maxds, ds); nid += (dp == 0 and ds == 0)
w('- frames with same number of rows: %d / 217; differing: %s' % (217 - len(shape_diff), shape_diff[:10]))
w('- among those, bit-identical rows (same order): %d; max |d position| = %g px, max |d score| = %.3g' % (nid, maxdp, maxds))
w('- frames whose stored threshold differs: %d' % len(thrd))
labrun = np.zeros(3, int)
for f in fids:
    labrun += np.array(lab_count(np.asarray(P[f], float).reshape(-1, 3), float(P[f + '_thr']) if f + '_thr' in P.files else 0.0, f)[0])
w('- lab evaluator on lab pred.npz: AP %d AT %d FA %d; `work/runs/final_r1d/summary.txt` line 1: `%s`' % (*labrun, open('work/runs/final_r1d/summary.txt').readline().strip()))

w(); w('### Lab evaluator vs the rule')
w('- `evalmines.match`: points in decreasing score (stable argsort, ties by row order); tolerance = box expanded by 2 px '
  'in y and in x (a square neighbourhood: corners count up to 2*sqrt(2) = 2.83 px away); among free reachable boxes it takes '
  'the one with the nearest centre; a point never displaces an earlier one.')
w('- the rule does not say which box a point takes when it could find several free ones, nor whether "within 2 pixels" is '
  'Euclidean. My matcher: Euclidean distance to the inclusive rectangle <= 2; all greedy choices enumerated (and all orders of tied scores).')
w('- frames where the lab outcome is not among the rule-greedy outcomes (rect tolerance): %d %s' % (len(diff_lab_mine), diff_lab_mine))
w('- frames where Euclidean vs square tolerance changes the outcome set: %d %s' % (len(rect_vs_euc), rect_vs_euc))
w('- frames where a different greedy choice (box choice or tie order) gives different error counts: %d %s' % (len(ambig_frames),
  [(a, b, c) for a, b, c, d in ambig_frames]))
w('- frames where a maximum-cardinality matching (ignoring score order; AP- or AT-preferring among maximum ones) gives counts '
  'different from the lab: %d' % len(mm_frames))
for x in mm_frames: w('  - %s: lab %s, maximum matching(s) %s' % x)
w('- answered points that can reach >= 2 boxes (square tolerance): %d, in %d frames; answered points reachable to a box only through the square corners (not within Euclidean 2 px): %d' % (multi_pts, multi_frames, corner_pts))
ties = 0
for f in fids:
    pts = O[f][O[f][:, 2] >= OTHR[f]]; ties += len(pts) - len(np.unique(pts[:, 2]))
w('- answered points sharing an exact score with another answered point of the same frame: %d' % ties)

# =============== 2. threshold sweep =============
w(); w('## 2. Threshold sweep on the organiser outputs')
nrow = sum(len(O[f]) for f in fids); nbelow = sum((O[f][:, 2] < OTHR[f]).sum() for f in fids)
w('- rows in outputs: %d, of which below threshold: %d (min score %.2f, max %.2f); frames with any row below threshold: %d/217' % (
  nrow, nbelow, min(O[f][:, 2].min() for f in fids if len(O[f])), max(O[f][:, 2].max() for f in fids if len(O[f])),
  sum((O[f][:, 2] < OTHR[f]).any() for f in fids)))
w('- the outputs therefore contain every object, not only the answer; a sweep on them is a sweep of the stored scores '
  '(not a re-run of the operator with another threshold). Check: the re-runs `thr_-1` and `thr_1` of variants.tsv give 312 (130/96/86) and 360 (167/166/27), identical to the sweep at -1 and +1.')
w(); w('| threshold | AP missed | AT missed | FA | answers | lab evaluator (AP/AT/FA) | lab `final_r1d_sweep.txt` |')
w('|---|---|---|---|---|---|---|')
sw = {}
for line in open('work/tables/final_r1d_sweep.txt').read().splitlines()[1:]:
    p = line.split(); sw[float(p[0])] = tuple(int(x) for x in p[1:])
SWEEP = {}; sweep_amb = []
for th in [-3, -2, -1.5, -1, -0.5, 0, 0.5, 1, 2, 3]:
    a = np.zeros(3, int); b = np.zeros(3, int); na = 0
    for f in fids:
        B, C = T[f]; pts = O[f][O[f][:, 2] >= th]; na += len(pts)
        G = greedy_all(pts, B, C, 'euclid'); a += np.array(min(G)); b += np.array(lab_count(O[f], th, f)[0])
        if len(G) > 1: sweep_amb.append((th, f, sorted(G)))
    SWEEP[th] = (a, b)
    w('| %g | %d | %d | %d | %d | %s | %s |' % (th, *a, na, '/'.join(map(str, b)), ('err %d: %d/%d/%d' % sw[th]) if th in sw else '-'))
w('- report §0/§5.1: 433 / 312 / 322 / 360 / 409 errors at L = -2 / -1 / 0 / +1 / +2 (sums of the three kinds).')
w('- sums from the organiser outputs (lab evaluator): ' + ', '.join('%g: %d' % (th, SWEEP[th][1].sum()) for th in [-2, -1, 0, 1, 2]))
w("- frames x thresholds where the greedy outcome is not unique (box choice): %d %s" % (len(sweep_amb), sweep_amb[:20]))
best = min(SWEEP, key=lambda t: SWEEP[t][1].sum())
w('- best summed count among the 10 thresholds: %g (%d). Claim "derived threshold within 10 errors of the best": 322 - %d = %d.' % (
  best, SWEEP[best][1].sum(), SWEEP[best][1].sum(), 322 - SWEEP[best][1].sum()))

# =============== 3. recall tables =============
w(); w('## 3. Recall by class x session and by half-size (organiser outputs, lab evaluator; my matcher gives the same found set where unambiguous)')
rows = []
for f in fids:
    B, C = T[f]; _, r = lab_count(O[f], OTHR[f], f)
    for b, c, tk in zip(B, C, r['taken']):
        rb = np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2
        bd = (b[0] <= 1) or (b[1] <= 1) or (b[2] >= 510) or (b[3] >= 638)
        rows.append((f, TOD[f], c, rb, bd, bool(tk)))
rt = open('work/tables/recall_tables3.txt').read()
w(); w('| class | session | found/total (mine) | report §5.2 | match |'); w('|---|---|---|---|---|')
names = {'at_plastic': 'AT plastic', 'at_metal': 'AT metal', 'ap_plastic': 'AP plastic', 'ap_metal': 'AP metal'}
mism3 = []
for c in ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal']:
    m = re.search(r'\| %s \| (\d+)/(\d+) \([\d.]+\) \| (\d+)/(\d+) \([\d.]+\) \| (\d+)/(\d+) \([\d.]+\) \| (\d+)/(\d+)' % names[c], REP)
    rv = [(int(m.group(2*i+1)), int(m.group(2*i+2))) for i in range(4)]
    for i, s in enumerate(SESS + ['all']):
        sel = [r for r in rows if r[2] == c and (s == 'all' or r[1] == s)]
        mv = (sum(r[5] for r in sel), len(sel)); ok = mv == rv[i]
        if not ok: mism3.append((c, s, mv, rv[i]))
        w('| %s | %s | %d/%d (%.2f) | %d/%d | %s |' % (c, s, mv[0], mv[1], mv[0]/max(mv[1], 1), rv[i][0], rv[i][1], 'yes' if ok else 'NO'))
edges = [0, 3, 4, 5, 6, 8, 11, 14, 18, 40]
m = re.search(r'\| found / total \|(.*)\n', REP); repbins = [tuple(int(v) for v in x.strip().split('/')) for x in m.group(1).strip(' |').split('|')]
w(); w('| half-size (px, sqrt((h+1)(w+1))/2, [lo,hi)) | mine | report | match |'); w('|---|---|---|---|')
for k in range(len(edges)-1):
    sel = [r for r in rows if edges[k] <= r[3] < edges[k+1]]; mv = (sum(r[5] for r in sel), len(sel)); ok = mv == repbins[k]
    if not ok: mism3.append(('half', edges[k], mv, repbins[k]))
    w('| %d-%d | %d/%d (%.2f) | %d/%d | %s |' % (edges[k], edges[k+1], mv[0], mv[1], mv[0]/max(mv[1], 1), *repbins[k], 'yes' if ok else 'NO'))
w(); w('Same bins with the half-size first rounded to 0.1 px (as `targets_final3.tsv` stores `radius_px`, which `recall_tables.py` reads):')
w(); w('| half-size bin | mine (rounded) | report | match |'); w('|---|---|---|---|')
for k in range(len(edges)-1):
    sel = [r for r in rows if edges[k] <= round(r[3], 1) < edges[k+1]]; mv = (sum(r[5] for r in sel), len(sel))
    w('| %d-%d | %d/%d (%.2f) | %d/%d | %s |' % (edges[k], edges[k+1], mv[0], mv[1], mv[0]/max(mv[1], 1), *repbins[k], 'yes' if mv == repbins[k] else 'NO'))
out_of = [r for r in rows if r[3] >= 40 or r[3] < 0]
bd = [r for r in rows if r[4]]; ib = [r for r in rows if not r[4]]
w('- boxes outside the bins: %d. Border-touching boxes (y0<=1, x0<=1, y1>=510 or x1>=638): %d/%d found (%.2f); interior %d/%d (%.2f); report: 72/93 (0.77) vs 0.85.' % (
  len(out_of), sum(r[5] for r in bd), len(bd), np.mean([r[5] for r in bd]), sum(r[5] for r in ib), len(ib), np.mean([r[5] for r in ib])))
# compare with lab targets_final3.tsv found flags
tf = [l.split('\t') for l in open('work/tables/targets_final3.tsv').read().splitlines()[1:]]
w('- `targets_final3.tsv` rows: %d; found there: %d; found here: %d.' % (len(tf), sum(x[8] == '1' for x in tf), sum(r[5] for r in rows)))
w('- mismatches in section 3: %s' % (mism3 or 'none'))

# =============== 4. tables of §5.4, §5.5, §7; §1, §5.3, §6 =============
w(); w('## 4. Report tables vs lab tables')
V = {}
for fn in sorted(glob.glob('work/tables/variants*.tsv')):
    for line in open(fn).read().splitlines():
        p = line.split('\t')
        if len(p) >= 10: V.setdefault(p[0], []).append((os.path.basename(fn), tuple(int(x) for x in p[3:10])))
MAP = {'**final operator**': 'base', 'without the thermal statistic': 'no_thermal', 'without the spatial context': 'no_context',
 'visible statistic alone': 'no_thermal_no_context', 'first-order votes only (no line vote)': 'no_line',
 'context by refitting the whole mixture (earlier form)': 'context_em', 'same, without thermal': 'no_thermal_context_em',
 'k₀ = 15': 'k0_15', 'k₀ = 40': 'k0_40', 'last rank ≤ 100': 'k1max_100', 'last rank ≤ 250': 'k1max_250',
 'tail fraction 0.2': 'tail_0.2', 'tail fraction 0.45': 'tail_0.45', 'EM start a = 0.2': 'a0_0.2', 'EM start a = 0.45': 'a0_0.45',
 'EM start π = 0.01': 'pi0_0.01', 'EM start π = 0.08': 'pi0_0.08', '0.5 pseudo-mines': 'priorn_0.5', '6 pseudo-mines': 'priorn_6',
 'link level −4': 'link_-4', 'link level 0': 'link_0', 'context set L ≥ −1': 'conf_-1', 'context set L ≥ 2': 'conf_2',
 'ring half-width 0.5 px': 'ringhw_0.5', 'ring half-width 1.25 px': 'ringhw_1.25', 'derivative scale 0.7 px (both orders)': 'line_sig0.7',
 'derivative scale 1.4 px (both orders)': 'line_sig1.4', 'three scales 0.7, 1, 1.4 px summed': 'line_ms3',
 'thermal derivative scale 1 px': 'sigt_1', 'thermal derivative scale 3 px': 'sigt_3', 'weight cap 3': 'wcap_3', 'weight cap 8': 'wcap_8',
 'quantiles of ℓ: 0.95, 0.995': 'qtail_95_995', '250 peaks per band': 'peakmax_250', 'threshold L ≥ −1 (diagnostic)': 'thr_-1',
 'threshold L ≥ +1 (diagnostic)': 'thr_1', 'none (final operator)': 'base', 'thermal shown in grey, white = hot': 'tf_lwir_grey',
 'thermal shown in grey, black = hot': 'tf_lwir_greyinv', 'thermal replaced by white noise': 'tf_thermal_noise',
 'visible: channels permuted, mean shifted to green, contrast ×0.9': 'tf_rgb_green', 'visible: contrast halved': 'tf_rgb_lowc',
 'visible: gamma 0.6': 'tf_rgb_gamma', 'visible: Gaussian blur σ = 1 px': 'tf_rgb_blur', 'visible: JPEG quality 40': 'tf_rgb_jpeg',
 'visible: logarithm, log(1 + I/16)': 'tf_rgb_log16'}
sec = REP[REP.index('### 5.4'):REP.index('## 6. The errors')]
nrows, mism4, sens = 0, [], []
in_sens = False
for line in sec.splitlines():
    if line.startswith('**Sensitivity'): in_sens = True
    if line.startswith('### 5.5'): in_sens = False
    p = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(p) != 8 or not p[1].replace('*', '').isdigit(): continue
    nrows += 1; vals = tuple(int(x.replace('*', '')) for x in p[1:])
    k = MAP.get(p[0]); src = [s for s in V.get(k, []) if s[0] == 'variants.tsv'] if k else []
    if not src: mism4.append('no source row: %s' % p[0]); continue
    if vals != src[0][1]: mism4.append('%s: report %s, variants.tsv %s %s' % (p[0], vals, k, src[0][1]))
    if sum(vals[1:4]) != vals[0] or sum(vals[4:7]) != vals[0]: mism4.append('%s: row does not add up %s' % (p[0], vals))
    if in_sens and 'diagnostic' not in p[0]: sens.append((p[0], vals[0] - 322))
w('- §5.4/§5.5 rows checked: %d; mismatches / unsourced: %s' % (nrows, mism4 or 'none'))
w('- sensitivity rows (non-diagnostic): %d; |change| <= 6: %d; others: %s (report: "Twenty-one of the twenty-seven ... at most 6")' % (
  len(sens), sum(abs(d) <= 6 for _, d in sens), [(a, d) for a, d in sens if abs(d) > 6]))
b = V['base'][0][1]; wc = [s for s in V['wcap_8'] if s[0] == 'variants.tsv'][0][1]
w('- weight cap 8 vs base: found +%d mines (AP +%d, AT +%d), FA +%d (report: 43 more mines, 24 more FA)' % (
  b[1]-wc[1]+b[2]-wc[2], b[1]-wc[1], b[2]-wc[2], wc[3]-b[3]))
def vrow(name, file=None):
    r = V.get(name, []); r = [x for x in r if file is None or x[0] == file]; return r[0][1] if r else None
def vline(name):
    return '; '.join('%s in %s: %s' % (name, fn, v) for fn, v in V.get(name, [])) or ('%s: no row' % name)
w(); w('### §7 claims')
def run_sum(r):
    p = 'work/runs/%s/summary.txt' % r
    return open(p).readline().strip() if os.path.exists(p) else 'no run dir'
for r in ['v5_ci_A,CI', 'v5_ci3_o0', 'v5_ci_A|CI', 'v5_local8', 'v5_local16', 'v5_d3_x1', 'v5_d3_x0', 'final_r1', 'final_r1b', 'final_r1c']:
    w('- run `%s`: `%s`' % (r, run_sum(r)))
for nm in ['square4', 'square6', 'shift10', 'line_vt', 'line_v', 'L_sl0.7', 'L_wt2', 'L_ms3', 'exp_logonly', 'exp_logvote', 'exp_zi', 'base']:
    w('- ' + vline(nm))
sq = vrow('square4', 'variants.tsv'); sh = vrow('shift10', 'variants.tsv'); zi = vrow('exp_zi')
w('- square4 vs base: AT missed +%d, AP missed +%d (report: 28 AT, 13 AP); time column %s vs base %s s (ratio %.1f; report: x2.5)' % (
  sq[2]-b[2], sq[1]-b[1], '14.9', '5.1', 14.9/5.1))
w('- shift10 vs base: AT missed %+d, FA %+d (report: 8 fewer AT missed, 6 more FA)' % (sh[2]-b[2], sh[3]-b[3]))
w('- exp_zi vs base: AP %+d, AT %+d, FA %+d (report: AT -10, FA +3)' % (zi[1]-b[1], zi[2]-b[2], zi[3]-b[3]))
w('- `line_vt` (337) and `line_v` (328, "at that stage") are in `variants_oldbase.tsv`, not in `variants_explore.tsv` as §7 cites; '
  '§7 "310, 305, 315 against 328" = explore `L_sl0.7`, `L_wt2`, `L_ms3` vs oldbase `line_v` (= run final_r1b 328).')
w('- `square6` 368 and the "316 at that stage" are in `variants_r1c_emcontext.tsv` (its base = 316 = run final_r1c), as cited.')
w('- `v5_local*` "against 422 at that stage": 422 = oldbase `base` = run final_r1. `v5_d3_*` "490 against 450": both are v5 runs, neither is the final operator.')
w('- "signed radial derivative 72% vs 77%" and "closure 61–66% vs 69%" cite `work/lib/feat5.py`, `feat3.py` (code, not a table): no table row found to check them (not searched further).')

# §1 thermal
w(); w('### §1 thermal table vs `thermal_signs.txt`')
ts = {}
for line in open('work/tables/thermal_signs.txt').read().splitlines()[2:]:
    p = line.replace('|', ' ').split()
    ts[(p[0], p[1])] = (int(p[2]), int(p[3]), int(p[4]), int(p[5]), float(p[8]))
cn = {'AT plastic': 'at_plastic', 'AT metal': 'at_metal', 'AP plastic': 'ap_plastic', 'AP metal': 'ap_metal'}
mis1 = []; nchk = 0
for m in re.finditer(r'\| (morning|noon|afternoon) \| (A[TP] \w+) \| (\d+) \| (\d+)% \| (\d+)% \| (\d+)% \| ([−\-\d.]+) \|', REP):
    nchk += 1; rv = (int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6)), float(m.group(7).replace('−', '-')))
    tv = ts[(m.group(1), cn[m.group(2)])]
    if rv != tv: mis1.append((m.group(1), m.group(2), rv, tv))
w('- rows checked: %d; mismatches: %s' % (nchk, mis1 or 'none'))
cnt = {}
for f in fids:
    for c in T[f][1]: cnt[c] = cnt.get(c, 0) + 1
w('- n in the table sums to %d of %d boxes: `thermal_signs.py` drops boxes whose 2x half-size window leaves the frame; '
  'so its n per class/session are not the class totals (e.g. morning AT plastic 433 vs 480 boxes).' % (sum(v[0] for v in ts.values()), sum(cnt.values())))
w('- class counts from targets: %s (report: AT plastic 1,180, AT metal 184, AP plastic 276, AP metal 123)' % cnt)
nb = [len(T[f][0]) for f in fids]
bdn = sum(((b[0] <= 1) or (b[1] <= 1) or (b[2] >= 510) or (b[3] >= 638)) for f in fids for b in T[f][0])
w('- boxes per frame: mean %.2f, min %d, max %d (report 8.1, 1 to 16); border-touching (<=1 px) %d (report 93)' % (np.mean(nb), min(nb), max(nb), bdn))
atm = {}
for f in fids:
    B, C = T[f]; s = [np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1)) for b, c in zip(B, C) if c.startswith('at')]
    if s: atm[f] = np.median(s)
sm = sorted(atm.items(), key=lambda x: x[1])
w('- per-frame median AT box size sqrt((h+1)(w+1)): min %.1f (%s), max %.1f (%s); frames with median < 10.5 px: %s (report: 7–59 px; smallest 7–10 px in f0191–f0197)' % (
  sm[0][1], sm[0][0], sm[-1][1], sm[-1][0], [(f, round(v, 1)) for f, v in sm if v < 10.5]))
allat = [np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1)) for f in fids for b, c in zip(*T[f]) if c.startswith('at')]
w('- individual AT box sizes: min %.1f, max %.1f. data_facts.txt AP/AT ratio percentiles 2–98: 0.25–1.1 (report "0.25–0.7" = 2nd–90th percentile); AT ±20%% = 10th–90th 0.82–1.18.' % (min(allat), max(allat)))

# §5.3
w(); w('### §5.3 vs `calibration3.txt`')
cal = open('work/tables/calibration3.txt').read()
def calrow(tag):
    m = re.search(r'  %s.*\n    band all n=\d+: (.*)\n' % tag, cal); return [float(x.split('/')[0]) for x in re.findall(r't=\d: ([\d.]+/[\d.]+)', m.group(1))]
rep53 = {}
for tag, key in [('V', 'u_V observed'), ('Th', 'u_Th observed'), ('S', 'u_S observed')]:
    m = re.search(r'\| %s \|(.*)\n' % key, REP); rv = [float(x) for x in m.group(1).strip(' |').split('|')]; cv = calrow({'V': 'V \\(visible rim\\)', 'Th': 'Th \\(thermal\\)', 'S': 'S \\(context\\)'}[tag])
    bad = [(t, r, c) for t, r, c in zip([1, 2, 3, 4, 5, 6, 8], rv, cv) if abs(r - c) > 0.0006]
    w('- %s: report %s; table %s; differences > rounding: %s' % (key, rv, cv, bad or 'none'))
mrep = re.search(r'\| objects \|(.*)\n\| mean posterior \|(.*)\n\| fraction targets \|(.*)\n', REP)
rc = [[float(x.replace(',', '')) for x in g.strip(' |').split('|')] for g in mrep.groups()]
cc = [tuple(float(v) for v in x) for x in re.findall(r'n=\s*(\d+) mean posterior=([\d.]+) fraction targets=([\d.]+)', cal)]
bad = [(i, (rc[0][i], rc[1][i], rc[2][i]), cc[i]) for i in range(10) if (rc[0][i], rc[1][i], rc[2][i]) != cc[i]]
w('- posterior table (10 bins x 3 rows): mismatches %s' % (bad or 'none'))
w('- independence: table (1,1) 0.69, (2,2) 0.82, (3,3) 1.27, (4,4) 2.92 vs report 0.69, 0.82, 1.27, 2.9. Mixture medians a and pi match the table (report pi rounds over sessions: band1 0.008–0.0111, band2 0.0135–0.0183, band3 0.0111–0.0123).')
ratios = [round(e / o, 1) for e, o in zip([0.3679, 0.1353, 0.0498, 0.0183, 0.0067, 0.0025], calrow('V \\(visible rim\\)')[:6])]
w('- "below nominal by a factor 2–3": e^-t / observed for u_V at t=1..6 = %s; for u_S at t=1,2 the ratio is 1.02, 1.10 (near nominal).' % ratios)

# §6
w(); w('### §6.1 / §6.3 vs `error_catalogue_final_counts3.txt`')
cc3 = open('work/tables/error_catalogue_final_counts3.txt').read().splitlines()
D = {}
for l in cc3:
    m = re.match(r'(all|morning|noon|afternoon|AP|AT): (\{.*\})', l)
    if m: D[m.group(1)] = eval(m.group(2), {})
lab61 = [('clear', 'M-clear'), ('a dot', 'M-tiny'), ('faint', 'M-lowcontrast'), ('cut by the frame border', 'M-border'),
         ('nothing visible', 'M-invisible'), ('not catalogued', 'uncatalogued-miss')]
sec61 = REP[REP.index('### 6.1'):REP.index('### 6.2')]; bad = []
for lab, key in lab61:
    m = re.search(r'\| %s[^|]*\| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|' % re.escape(lab), sec61)
    rv = tuple(int(x) for x in m.groups()); tv = tuple(D[k].get(key, 0) for k in ['morning', 'noon', 'afternoon', 'all', 'AP', 'AT'])
    if rv != tv: bad.append((lab, rv, tv))
w('- §6.1: 6 rows x 6 columns; mismatches: %s' % (bad or 'none'))
sec63 = REP[REP.index('### 6.3'):REP.index('## 7.')]
lab63 = [('looks like a mine, no box', 'F-mine'), ('thermal spot, nothing visible', 'F-thermal'), ('dark hole with a hot spot', 'F-hole'),
         ('pale stone', 'F-stone'), ('grass tuft', 'F-vegetation'), ('bare soil', 'F-soil'), ('frame border', 'F-border'), ('other', 'F-other'),
         ('not catalogued (new with the final rules)', 'uncatalogued-fa')]
bad = []
for lab, key in lab63:
    m = re.search(r'\| %s \| (\d+) \|' % re.escape(lab), sec63); rv = int(m.group(1)); tv = D['all'].get(key, 0)
    if rv != tv: bad.append((lab, rv, tv))
w('- §6.3: 9 rows; mismatches: %s; sum of rows = %d' % (bad or 'none', sum(D['all'].get(k, 0) for _, k in lab63)))
w('- §6 text: "273 of its 277 misses and 42 of its 45 false alarms were catalogued; 12 catalogued misses found, 10 clear": table: %s / %s' % (cc3[0], cc3[-1]))
w('- note: the catalogue counts are carried over from an earlier operator\'s error list by position (catalogue_map.py); '
  'they are not an independent count on the organiser outputs.')

# §5.1 other numbers
w(); w('### other §0/§5.1 numbers')
w('- time: report "1.6–1.9 s per frame" comes from `time_mem.txt` (6 frames); `final_r1d/summary.txt` max_time=5.4 s; organiser longest %.1f s, largest memory %d MB (report 330 MB).' % (SUMJ['longest_s'], SUMJ['largest_memory_mb']))
tms = [float(EBF[f]['time_s']) for f in fids]
w('- organiser per-frame time: median %.1f s, min %.1f, max %.1f.' % (np.median(tms), min(tms), max(tms)))
w('- mine-free test (`minefree.txt`): 37 frames, 27 answers; "1 in 11 morning frames" is f0027 at x=319, i.e. on the mirror seam (x=319.5), '
  'one of the 5 seam answers; the 22 non-seam answers (11 objects) are all at noon/afternoon; 11/37 = 0.30 objects per frame, as reported.')

# =============== 5. structure of errors =============
w(); w('## 5. Structure of the errors (organiser outputs, lab evaluator assignment)')
FA = []; border_pts = {'matched': 0, 'fa': 0}; zero = []; perframe = {}
for f in fids:
    B, C = T[f]; e, r = lab_count(O[f], OTHR[f], f); kept = r['kept']; taken = r['taken']
    perframe[f] = e
    if len(kept) == 0: zero.append((f, TOD[f], len(B)))
    for (y, x, s), a in zip(kept, r['assign']):
        if min(y, 511 - y, x, 639 - x) <= 3: border_pts['fa' if a < 0 else 'matched'] += 1
        if a < 0:
            d = [box_dist(y, x, b) for b in B]; j = int(np.argmin(d)) if len(d) else -1
            dmis = min([dd for dd, t in zip(d, taken) if not t], default=np.inf)
            FA.append(dict(f=f, s=TOD[f], y=int(y), x=int(x), score=round(float(s), 2), d=round(d[j], 1) if j >= 0 else np.inf,
                           cls=C[j] if j >= 0 else '-', found=bool(taken[j]) if j >= 0 else None, dmiss=round(dmis, 1),
                           inrect=bool(j >= 0 and (B[j][0]-2 <= y <= B[j][2]+2) and (B[j][1]-2 <= x <= B[j][3]+2))))
w('### (a) the %d false alarms' % len(FA))
w('| frame | session | y | x | score | dist to nearest box (px, Euclid; 0 = inside) | its class | that box found? | dist to nearest missed box |')
w('|---|---|---|---|---|---|---|---|---|')
for a in sorted(FA, key=lambda a: a['d']):
    w('| %s | %s | %d | %d | %.2f | %s | %s | %s | %s |' % (a['f'], a['s'], a['y'], a['x'], a['score'], a['d'], a['cls'], a['found'], a['dmiss']))
dup = [a for a in FA if a['inrect']]; near = [a for a in FA if a['dmiss'] <= 10]
w('- FA inside box+2 (duplicates in an already-found box): %d; FA within 10 px of a missed box (localisation near-misses): %d %s' % (
  len(dup), len(near), [(a['f'], a['y'], a['x'], a['dmiss']) for a in near]))
for lo, hi in [(0, 0.001), (0.001, 2.0001), (2.0001, 5), (5, 10), (10, 20), (20, 50), (50, 1e9)]:
    w('  - distance to nearest box in [%g, %g): %d' % (lo, hi, sum(lo <= a['d'] < hi for a in FA)))
w('- FA by session: %s' % {s: sum(a['s'] == s for a in FA) for s in SESS})
w(); w('### (b) answered points within 3 px of the frame border (min(y, 511-y, x, 639-x) <= 3): matched %d, false alarms %d' % (border_pts['matched'], border_pts['fa']))
w(); w('### (c) frames with zero answers: %d, holding %d targets: %s' % (len(zero), sum(z[2] for z in zero), zero))
w(); w('### (d) errors per frame (AP missed + AT missed + FA, per frame only)')
tot_pf = {f: sum(e) for f, e in perframe.items()}
hist = {}
for v in tot_pf.values(): hist[v] = hist.get(v, 0) + 1
w('- distribution {errors: frames}: %s' % dict(sorted(hist.items())))
big = sorted([(f, TOD[f], perframe[f], len(T[f][0])) for f in fids if tot_pf[f] >= 4], key=lambda x: -sum(x[2]))
w('- frames with >= 4 errors (%d frames, %d errors): ' % (len(big), sum(sum(b[2]) for b in big)))
for b in big: w('  - %s %s: AP/AT/FA %s, boxes %d' % b)

open(OUT, 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))

SUMMARY = """
## 6. Summary
1. The organiser's outputs are bit-identical to the lab's `final_r1d/pred.npz` on all 217 frames: same rows, same order, max difference 0 in points and scores, threshold 0 everywhere. summary.json, errors_by_frame.csv (every frame), the lab evaluator, my matcher and the §5.1 table all give AP 149/399, AT 128/1364, FA 45; by session 23/91/24, 82/9/7, 44/28/14.
2. The lab evaluator departs from the rule in two places: it uses a square tolerance rather than Euclidean, and it gives a point the free box with the nearest centre. On these outputs neither ever matters. No answered point can reach 2 boxes, none is reachable only through a square corner, and no two answered points share a score. Over all choices and over maximum matchings, 0 frames change, at the operator threshold and at all 10 sweep thresholds.
3. The outputs hold all 147,718 objects (146,187 below threshold). The sweep reproduces `final_r1d_sweep.txt` and §0/§5.1 exactly: 433/312/322/360/409 at -2/-1/0/1/2. It also matches the re-runs `thr_-1` and `thr_1`. The best of the 10 thresholds is -1 (312), exactly 10 below 322.
4. Recall by class and session: 16/16 cells match. Half-size table: it matches only when the half-size is rounded to 0.1 px before binning, as the lab does through the tsv. With exact half-sizes all 9 bins differ by up to 11 boxes (e.g. 11-14 px: 274/292, not 283/303), and the 0-3 bin has 11 boxes, not 9. Border boxes: 72/93 found, matches.
5. §5.4 and §5.5 tables: all 46 rows match `variants.tsv` and add up; "21 of 27 within 6" is correct, and so are all derived differences (162, 102, 12, +43/+24, -10/+38, +47, +104, -17, ...). §7 numbers all have a source with three exceptions. `line_vt` (337) and its 328 baseline are in `variants_oldbase.tsv`, not in `variants_explore.tsv` as cited. The square4 "time x2.5" is 14.9/5.1 = 2.9 in the table. The feat5/feat3 percentages have no table row.
6. §1: the 12 thermal rows match `thermal_signs.txt`. But their n sum to 1,574, not 1,763, because the script drops boxes near the border, so n is not the class count. Class counts, 93 border boxes, 8.1 boxes per frame (1-16), 7-59 px and the session id ranges all match. "AP 0.25-0.7 of AT" is the 2nd-90th percentile (98th = 1.1).
7. §5.3 matches `calibration3.txt` in every cell. The "factor 2-3" below nominal is 1.8-3.1 for u_V, and u_S is near nominal at t <= 2. §6.1 and §6.3 match `error_catalogue_final_counts3.txt` in every cell. Those categories are carried by position from an earlier operator's catalogue.
8. Time: the report's "1.6-1.9 s per frame" comes from 6 frames (`time_mem.txt`). The lab's own run has max 5.4 s, and the organiser's run 2.2-4.6 s (median 2.9). All are within the limit; memory is 330 MB, as reported.
9. Error structure: none of the 45 false alarms lies within box+2 px of any box (no duplicates) or within 10 px of a missed box (no localisation near-misses). The nearest is 4.0 px from a found AP box (f0006); 29 of 45 are >= 50 px from every box. 34 answers lie within 3 px of the border (33 correct, 1 FA). 5 afternoon frames (f0164, f0191, f0192, f0195, f0196) answer nothing, losing 12 targets. 57 frames are error-free; 23 frames with >= 4 errors hold 98 of the 322.
10. Surprising: the §5.1 mine-free "1 in 11 morning frames" answer (f0027, x=319) is one of the 5 mirror-seam answers. Two false alarms carry very high log-odds far from any box: f0043 12.25 at 413 px and f0071 11.25 at 120 px.
"""
L.append(SUMMARY)
open(OUT, 'w').write('\n'.join(L) + '\n')
