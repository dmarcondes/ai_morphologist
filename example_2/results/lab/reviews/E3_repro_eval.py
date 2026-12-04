"""E3 items 2-5: own evaluator (reviews/E3_repro_lib.py) on the organiser's outputs of round 3 and round 2.
Comparison with organiser summary.json / errors_by_frame.csv / ERRORS_VS_round_2.csv, with work/lib/evalmines.py
(loaded by path, for comparison only), per-session splits, recall by class, empty frames, the threshold table of
FINAL_REPORT §6.2 and the lab's account of the 142 answers on no box."""
import os, sys, csv, json, importlib.util
from collections import Counter
import numpy as np


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


L = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'E3_repro_lib.py'), 'e3lib')
R = L.ROOT
EM = load(os.path.join(R, 'work', 'lib', 'evalmines.py'), 'e3_evalmines_cmp')
FIDS = L.FIDS
CLASSES = ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal']


def read_csv(p):
    return {r['frame']: r for r in csv.DictReader(open(p))}


def tri(E): return '%d / %d / %d' % tuple(E.sum(0))


def sess_split(E):
    S = np.array([L.session_by_id(f) for f in FIDS])
    return '  '.join('%s %d/%d/%d' % ((s,) + tuple(E[S == s].sum(0))) for s in L.SESS)


def lab_eval(get, thr=None):
    E = np.zeros((217, 3), int)
    for i, f in enumerate(FIDS):
        m, t = get(f); b, c = L.target(f)
        r = EM.count(m, t if thr is None else thr, b, c); E[i] = [r['ap_miss'], r['at_miss'], r['fa']]
    return E


def frame_compare(E, D, org, label):
    bad = []
    for i, f in enumerate(FIDS):
        r = org[f]
        want = [int(r['ap_missed']), int(r['at_missed']), int(r['false_mines'])]
        extra = [int(r['answer_points']), int(r['mines_ap']), int(r['mines_at'])]
        got_extra = [D[f]['n_ans'], D[f]['n_ap'], D[f]['n_at']]
        if list(E[i]) != want or extra != got_extra: bad.append((f, list(E[i]), want, got_extra, extra))
    print('  %s vs organiser errors_by_frame.csv: frames differing %d' % (label, len(bad)))
    for b in bad[:10]: print('     ', b)
    return bad


def report_round(rnd):
    print('=' * 100); print('ROUND', rnd)
    get = lambda f: L.organiser(rnd, f)
    summ = json.load(open(os.path.join(R, 'organiser_runs', rnd, 'summary.json')))
    e = summ['errors (three kinds, never added together)']
    print('organiser summary.json: %d / %d / %d, answer points %d, thresholds %s' % (e['anti-personnel mines not found'], e['anti-tank mines not found'],
          e['answer points that found no mine'], summ['answer_points'], summ['thresholds_used']))
    thr = sorted({L.organiser(rnd, f)[1] for f in FIDS}); print('thresholds in outputs:', thr)
    org = read_csv(os.path.join(R, 'organiser_runs', rnd, 'errors_by_frame.csv'))
    print('organiser errors_by_frame.csv sums: %d / %d / %d ; answer points %d ; answered=False frames %s ; crash True %s' % (
        sum(int(r['ap_missed']) for r in org.values()), sum(int(r['at_missed']) for r in org.values()), sum(int(r['false_mines']) for r in org.values()),
        sum(int(r['answer_points']) for r in org.values()), [f for f, r in org.items() if r['answered'] != 'True'], [f for f, r in org.items() if r['crash'] != 'False']))
    res = {}
    for key, kw in [('greedy euclid (centre tie)', dict(method='greedy', mode='euclid', tie='centre')),
                    ('greedy euclid (edge tie)', dict(method='greedy', mode='euclid', tie='edge')),
                    ('greedy square (centre tie)', dict(method='greedy', mode='square', tie='centre')),
                    ('maxmatch euclid AP-pref', dict(method='max', mode='euclid', prefer='ap')),
                    ('maxmatch euclid AT-pref', dict(method='max', mode='euclid', prefer='at')),
                    ('maxmatch square AP-pref', dict(method='max', mode='square', prefer='ap'))]:
        E, D = L.per_frame(get, **kw); res[key] = (E, D)
        print('%-30s %s   [%s]   answer points %d' % (key, tri(E), sess_split(E), sum(d['n_ans'] for d in D.values())))
        frame_compare(E, D, org, key)
    El = lab_eval(get); print('%-30s %s   [%s]' % ('work/lib/evalmines.py', tri(El), sess_split(El)))
    Eg = res['greedy euclid (centre tie)'][0]
    print('  frames where evalmines differs from own greedy euclid: %d' % int((El != Eg).any(1).sum()))
    # does the tolerance reading matter? point-box pairs findable in one reading and not the other (answers only)
    npair = 0; nfr = 0
    for f in FIDS:
        m, t = get(f); m = m[m[:, 2] >= t]; b, _ = L.target(f)
        d = (L.can_find(m, b, mode='square') != L.can_find(m, b, mode='euclid')).sum()
        npair += int(d); nfr += int(d > 0)
    print('  answer-point/box pairs findable under square +-2 but not Euclidean 2 px: %d (in %d frames)' % (npair, nfr))
    npa = 0
    for f in FIDS:
        m, t = get(f); b, _ = L.target(f)
        npa += int((L.can_find(m, b, mode='square') != L.can_find(m, b, mode='euclid')).sum())
    print('  same, over ALL output rows (any score): %d pairs' % npa)
    E0, _ = L.per_frame(get, tol=0.0); E1, _ = L.per_frame(get, tol=1.0)
    print('  without the 2 px margin (inside the box only): %s ; with 1 px: %s' % (tri(E0), tri(E1)))
    # greedy vs maximum matching
    for key in ['maxmatch euclid AP-pref', 'maxmatch euclid AT-pref']:
        Em = res[key][0]; dfr = [FIDS[i] for i in np.nonzero((Em != Eg).any(1))[0]]
        print('  %s differs from greedy in %d frames %s' % (key, len(dfr), dfr[:12]))
    return res, get, org


# ---------------------------------------------------------------- round 3
res3, get3, org3 = report_round('round_3')
E3, D3 = res3['greedy euclid (centre tie)']
print('\n--- item 3: sessions')
bad = [(f, L.meta(f)['time_of_day'], L.session_by_id(f)) for f in FIDS if L.meta(f)['time_of_day'] != L.session_by_id(f)]
print('frames whose frame.json time_of_day differs from the id ranges: %d %s' % (len(bad), bad[:5]))
print('frames per session (frame.json): %s ; months %s' % (dict(Counter(L.meta(f)['time_of_day'] for f in FIDS)), dict(Counter(L.meta(f)['month'] for f in FIDS))))
print('final per session (own greedy euclid): %s' % sess_split(E3))


def recall(D):
    n = Counter(); k = Counter()
    for f in FIDS:
        _, c = L.target(f)
        for j, cl in enumerate(c):
            n[cl] += 1; k[cl] += int(D[f]['taken'][j])
    return ' '.join('%s %d/%d=%.3f' % (cl, k[cl], n[cl], k[cl] / n[cl]) for cl in CLASSES)


print('recall by class (own greedy euclid): %s' % recall(D3))
emp = [f for f in FIDS if D3[f]['n_ans'] == 0]
for f in emp:
    _, c = L.target(f); m, t = get3(f)
    print('  no answer at threshold: %s (%s) boxes %d %s ; rows in output %d, max score %.3f' % (f, L.session_by_id(f), len(c), dict(Counter(c)), len(m), m[:, 2].max() if len(m) else float('nan')))
print('frames with no answer: %d' % len(emp))
print('frames with no box: %d %s' % (sum(len(L.target(f)[1]) == 0 for f in FIDS), [f for f in FIDS if len(L.target(f)[1]) == 0][:20]))

print('\n--- item 4: threshold table (own greedy euclid; evalmines in brackets when different)')
for t in [3, 2, 1.5, 1, 0.5, 0, -0.5, -1]:
    E, D = L.per_frame(get3, thr=t)
    El = lab_eval(get3, thr=t); Es, _ = L.per_frame(get3, thr=t, mode='square'); Emx, _ = L.per_frame(get3, thr=t, method='max')
    s = '%+5.1f  %4d %4d %4d  sum %4d' % ((t,) + tuple(E.sum(0)) + (E.sum(),))
    if (El != E).any(): s += '   [evalmines %s]' % tri(El)
    if (Es != E).any(): s += '   [square %s]' % tri(Es)
    s += '   [maxmatch %s]' % tri(Emx)
    print(s)

print('\n--- item 4b: account file work/r3/tables/account_final_r3_answers.tsv')
acc = list(csv.DictReader(open(os.path.join(R, 'work/r3/tables/account_final_r3_answers.tsv')), delimiter='\t'))
mine_fa = []
for f in FIDS:
    d = D3[f]
    for i in np.nonzero(d['assign'] < 0)[0]: mine_fa.append((f, float(d['kept'][i, 0]), float(d['kept'][i, 1]), float(d['kept'][i, 2])))
A = Counter((r['frame'], float(r['y']), float(r['x'])) for r in acc); B = Counter((f, y, x) for f, y, x, _ in mine_fa)
print('account rows %d ; own false answers %d ; in account not own %d ; own not in account %d ; duplicated keys account %d' % (
    len(acc), len(mine_fa), sum((A - B).values()), sum((B - A).values()), sum(v - 1 for v in A.values() if v > 1)))
sc = {(f, y, x): s for f, y, x, s in mine_fa}
print('max |score(account) - score(organiser)| on matched rows: %.4f' % max(abs(float(r['score']) - sc.get((r['frame'], float(r['y']), float(r['x'])), np.nan)) for r in acc))
cat = Counter(r['category'] for r in acc); print('categories:', dict(cat))
print('by first letter (a = mine without box, b = no site, c = unregistered):', dict(Counter(r['category'][0] for r in acc)))
print('account sessions:', dict(Counter(r['sess'] for r in acc)), ' account frame vs session ok:', all(L.session_by_id(r['frame']) == r['sess'] for r in acc))

print('\n--- final5 lab run (dev.npz), own evaluator')
d5 = np.load(os.path.join(R, 'work/r3/runs/final5/dev.npz'))
E5, _ = L.per_frame(lambda f: (d5[f], float(d5[f + '_thr'])))
print('final5: %s [%s] ; frames differing from organiser round_3: %d' % (tri(E5), sess_split(E5), int((E5 != E3).any(1).sum())))

# ---------------------------------------------------------------- round 2
res2, get2, org2 = report_round('round_2')
E2, D2 = res2['greedy euclid (centre tie)']
print('round 2 per session: %s' % sess_split(E2)); print('round 2 recall by class: %s' % recall(D2))
print('round 2 frames with no answer: %s' % [f for f in FIDS if D2[f]['n_ans'] == 0])
ev = read_csv(os.path.join(R, 'organiser_runs/round_3/ERRORS_VS_round_2.csv'))
bad = []; changed = []
for i, f in enumerate(FIDS):
    r = ev[f]
    w2 = [int(r['ap_missed_round_2']), int(r['at_missed_round_2']), int(r['false_mines_round_2'])]
    w3 = [int(r['ap_missed_now']), int(r['at_missed_now']), int(r['false_mines_now'])]
    if w2 != list(E2[i]) or w3 != list(E3[i]): bad.append((f, w2, list(E2[i]), w3, list(E3[i])))
    ch = list(E2[i]) != list(E3[i])
    if ch != (r['changed'] == 'True'): bad.append((f, 'changed flag', r['changed'], ch))
    if ch: changed.append(f)
print('ERRORS_VS_round_2.csv vs own counts: mismatching entries %d %s' % (len(bad), bad[:5]))
dd = E3 - E2
print('frames whose triple changed r2 -> r3: %d ; frames with any change by kind AP %d AT %d nobox %d' % (len(changed), int((dd[:, 0] != 0).sum()), int((dd[:, 1] != 0).sum()), int((dd[:, 2] != 0).sum())))
print('sum of per-frame differences r3 - r2: AP %+d AT %+d nobox %+d ; sum of |diff| AP %d AT %d nobox %d' % (tuple(dd.sum(0)) + tuple(np.abs(dd).sum(0))))
print('per session r3 - r2 (sum of three): ' + ' '.join('%s %+d' % (s, int(dd[np.array([L.session_by_id(f) == s for f in FIDS])].sum())) for s in L.SESS))
big = sorted(range(217), key=lambda i: -np.abs(dd[i]).sum())[:12]
print('largest frame changes (frame: r2 -> r3):', '; '.join('%s %s->%s' % (FIDS[i], '/'.join(map(str, E2[i])), '/'.join(map(str, E3[i]))) for i in big))
np.save('/tmp/revE3/repro/E3_r3.npy', E3); np.save('/tmp/revE3/repro/E2_r2.npy', E2)
