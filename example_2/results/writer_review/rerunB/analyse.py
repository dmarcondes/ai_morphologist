"""Comparison of the re-run (mirror) with the stored outputs. Reads only; prints to stdout."""
import os, sys, csv, json, pickle, datetime
import numpy as np
R = '/lab_writer'; M = R + '/writer_review/rerunB'
SW = R + '/writer/work'; MW = M + '/writer/work'
FR = sorted(os.listdir(R + '/data'))
K = ['ap_missed', 'at_missed', 'false']

def errs(d):
    p = os.path.join(d, 'errors.csv')
    if os.path.exists(p):
        rows = list(csv.DictReader(open(p)))
        return {r['frame']: (int(r['ap_missed']), int(r['at_missed']), int(r['false']), int(r['answers'])) for r in rows}
    p = os.path.join(d, 'summary.csv')
    rows = list(csv.DictReader(open(p)))
    return {r['frame']: (int(r['ap_missed']), int(r['at_missed']), int(r['false']), int(r['answers'])) for r in rows}

def mines(d, f):
    p = os.path.join(d, f + '.npz')
    if os.path.exists(p): return np.load(p)['mines']
    p = os.path.join(d, f + '.pkl')
    return np.asarray(pickle.load(open(p, 'rb'))['mines'])

def cmp_mines(a, b):
    nshape = 0; nval = 0; mp = 0.0; ms = 0.0
    for f in FR:
        x, y = mines(a, f), mines(b, f)
        if x.shape != y.shape: nshape += 1; continue
        if len(x) == 0: continue
        dp = float(np.abs(x[:, :2] - y[:, :2]).max()); ds = float(np.abs(x[:, 2] - y[:, 2]).max())
        if max(dp, ds) > 1e-6: nval += 1
        mp = max(mp, dp); ms = max(ms, ds)
    return nshape, nval, mp, ms

def cmp_err(a, b):
    ea, eb = errs(a), errs(b)
    return sum(ea[f] != eb[f] for f in FR), sum(ea[f][:3] != eb[f][:3] for f in FR)

def tot(d):
    e = errs(d); return tuple(int(sum(e[f][i] for f in FR)) for i in range(3))

mode = sys.argv[1]
if mode == 'b':
    for n in sorted(os.listdir(MW)):
        a, b = os.path.join(MW, n), os.path.join(SW, n)
        if not os.path.isdir(a) or not os.path.isdir(b): continue
        ne, ne3 = cmp_err(a, b); ns, nv, mp, ms = cmp_mines(a, b)
        print('%-22s mine %s stored %s | errors.csv rows differing (ap,at,false,answers): %d (ap,at,false only: %d) | mines: shape differs %d, values differ %d, max |dpos| %.3g, max |dscore| %.3g'
              % (n, tot(a), tot(b), ne, ne3, ns, nv, mp, ms))
elif mode == 'c':
    org = R + '/organiser_run'; ebf = {r['frame']: r for r in csv.DictReader(open(org + '/errors_by_frame.csv'))}
    for name, mine, od, ef in (('ev_writer vs organiser_run', MW + '/ev_writer', org + '/outputs', org + '/errors_by_frame.csv'),
                               ('ev_lab vs lab round_3', MW + '/ev_lab', R + '/lab/organiser_runs/round_3/outputs', R + '/lab/organiser_runs/round_3/errors_by_frame.csv')):
        ns, nv, mp, ms = cmp_mines(mine, od); em = errs(mine)
        eo = {r['frame']: (int(r['ap_missed']), int(r['at_missed']), int(r['false_mines']), int(r['answer_points'])) for r in csv.DictReader(open(ef))}
        nd = sum(em[f] != eo[f] for f in FR)
        print('%s: mines shape differs %d frames, values differ %d frames, max |dpos| %.3g, max |dscore| %.3g; per-frame errors (ap,at,false,answers) differ in %d frames; totals mine %s organiser %s'
              % (name, ns, nv, mp, ms, nd, tot(mine), tuple(sum(eo[f][i] for f in FR) for i in range(3))))
    s = json.load(open(org + '/summary.json')); print('organiser summary.json:', s['errors (three kinds, never added together)'], 'answer_points', s['answer_points'],
          '; mine answer points', sum(errs(MW + '/ev_writer')[f][3] for f in FR))
elif mode == 'd':
    sys.path.insert(0, M + '/writer/scripts/lib'); from common import targets
    tod = {f: json.load(open(R + '/data/%s/frame.json' % f))['time_of_day'] for f in FR}
    ap = {}; at = {}; nf = {}
    for f in FR:
        b, c = targets(f); a = sum(x.startswith('ap') for x in c); s = tod[f]
        ap[s] = ap.get(s, 0) + a; at[s] = at.get(s, 0) + len(c) - a; nf[s] = nf.get(s, 0) + 1
    print('frames per session', nf, '| AP boxes', ap, '| AT boxes', at, '| total AP', sum(ap.values()), 'AT', sum(at.values()))
    for n in ['ev_lab', 'ev_writer', 'tr_thermal_constant', 'tr_visible_constant']:
        e = errs(MW + '/' + n); print(n, {s: tuple(sum(e[f][i] for f in FR if tod[f] == s) for i in range(3)) for s in ('morning', 'noon', 'afternoon')}, 'all', tot(MW + '/' + n))
elif mode == 'f':
    dirs = []
    for base, tag in ((SW, 'stored'), (MW, 'mirror')):
        for n in sorted(os.listdir(base)):
            d = os.path.join(base, n)
            if os.path.isdir(d) and n.split('_')[0] in ('ev', 'run', 'tr') and (os.path.exists(d + '/errors.csv') or os.path.exists(d + '/summary.csv')): dirs.append((tag, n, d))
    E = {(t, n): errs(d) for t, n, d in dirs}
    rows = []
    for t, n, d in dirs:
        if t != 'stored': continue
        f0 = 'errors.csv' if os.path.exists(d + '/errors.csv') else 'summary.csv'
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(d, f0))).strftime('%H:%M:%S')
        same = [('%s/%s' % (t2, n2)) for t2, n2, d2 in dirs if (t2, n2) != (t, n) and all(E[(t, n)][f][:3] == E[(t2, n2)][f][:3] for f in FR)]
        near = sorted(((sum(E[(t, n)][f][:3] != E[(t2, n2)][f][:3] for f in FR), '%s/%s' % (t2, n2)) for t2, n2, d2 in dirs if (t2, n2) != (t, n)))[:3]
        rows.append((mt, n, tot(d), f0, same, near))
    for r in sorted(rows): print('%s | %-22s | %s | %s | identical errors to: %s | closest: %s' % r)
elif mode == 'fm':  # mines-level identity for named stored dirs against all mirror dirs and stored dirs
    tgt = sys.argv[2:]
    cands = [(SW, n) for n in sorted(os.listdir(SW)) if os.path.isdir(SW + '/' + n) and n.split('_')[0] in ('ev', 'run', 'tr')] + \
            [(MW, n) for n in sorted(os.listdir(MW)) if os.path.isdir(MW + '/' + n)]
    for t in tgt:
        for b, n in cands:
            if b == SW and n == t: continue
            ns, nv, mp, ms = cmp_mines(SW + '/' + t, b + '/' + n)
            if ns + nv <= 20: print('%s ~ %s/%s: shape differs %d, values differ %d, max dpos %.3g, max dscore %.3g' % (t, 'stored' if b == SW else 'mirror', n, ns, nv, mp, ms))
