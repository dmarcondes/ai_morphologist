# Reviewer M, round 2. tr_A.py : PART A, the "was there" test of the registered rule (temporal.Pair.group) on the groups that reached it.
# Input: /tmp/M2/run/<w>.pkl (tr_run.py), work/r2/k9_log_X1d.txt and work/r2/out_X1d/<w>.pkl (lab, read only).
# Output (stdout, markdown): reproduction check, per-group table, distances of old members, LR description, reachability summary.
import re, math, pickle
import numpy as np
from tr_lib import *
import groups
RES = temporal.RES; R_LOC = temporal.R_LOC; SIG = 0.84   # k22_mix_x1.txt, 'all': sigma = 0.84 mm
L10 = math.log(10)


def parse_log():
    out = []; cur = None
    for line in open(f'{LAB}/work/r2/k9_log_X1d.txt'):
        m = re.match(r'(w\d\d) (\w+)\s+registration', line)
        if m: cur = (m.group(1), m.group(2)); continue
        m = re.match(r'\s+group \(\s*(\d+),\s*(\d+)\) score\s+([-\d.]+) (TARGET|\s*)\s*\| k\s+(\d+) old\s+(\d+) P_e (\S+) \| new\s+(\d+) gone\s+(\d+) pi (\S+) P_c (\S+) -> (.*)', line)
        if m: out.append(dict(w=cur[0], im=cur[1], cy=int(m.group(1)), cx=int(m.group(2)), score=float(m.group(3)), target=m.group(4).strip() == 'TARGET',
                              k=int(m.group(5)), old=int(m.group(6)), pe=m.group(7), new=int(m.group(8)), gone=int(m.group(9)), dec=m.group(12).strip()))
    return out


def detail(P, c, r, s):
    """everything of Pair.group for D(c, r) at s, with the partners of the members and the variants of lam."""
    R, Q = P.R, P.Q
    dR = np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r
    sR = (R['S'] >= s) & P.inR; tq = np.nonzero(Q['S'] >= temporal.S_TRACE)[0]
    mem = np.nonzero(dR & sR)[0]; k = len(mem)
    part, kind = matched_partner(R['P'][mem], R['rad'][mem], P.Pq[tq], Q['rad'][tq])
    old = part >= 0; n_old = int(old.sum()); pj = np.where(old, tq[np.maximum(part, 0)], -1)
    dq = np.hypot(P.Pq[tq, 0]-c[0], P.Pq[tq, 1]-c[1]); near = dq <= R_LOC; own = dq <= r+RES
    G, cell = temporal.breast_points(Q['geo']); cq = temporal._rot(np.asarray(c, float).reshape(1, 2)-P.reg['t'], -P.reg['alpha'])[0]
    dg = np.hypot(G[:, 0]-cq[0], G[:, 1]-cq[1]); a_loc = cell*(dg <= R_LOC).sum(); a_loc2 = cell*((dg <= R_LOC) & (dg > r+RES)).sum()
    lg = P.lam; ll = near.sum()/a_loc if a_loc > 0 else 0.0
    lx = (near & ~own).sum()/a_loc if a_loc > 0 else 0.0; lx2 = (near & ~own).sum()/a_loc2 if a_loc2 > 0 else 0.0
    rad = R['rad'][mem]; out = dict(k=k, n_old=n_old, lg=lg, ll=ll, lx=lx, lx2=lx2, n_near=int(near.sum()), n_own=int((near & own).sum()),
                                    a_loc=a_loc, mem=mem, pj=pj, kind=kind, own_partners=int(np.isin(pj[old], tq[own]).sum()))
    for tag, lam in (('c', max(lg, ll)), ('x', max(lg, lx)), ('x2', max(lg, lx2))):
        p = 1-np.exp(-lam*np.pi*(RES+rad)**2)
        out['p_'+tag] = p; out['pe_'+tag] = pb_tail(p, n_old) if k else 1.0; out['pall_'+tag] = float(np.prod(p)) if k else 1.0
        nn = [n for n in range(1, k+1) if pb_tail(p, n) <= temporal.ALPHA_E]; out['nneed_'+tag] = nn[0] if nn else None
    d = []; LR = 0.0; LRall = 0.0; nin = 0; nout = 0
    for a, j, kd in zip(mem, pj, kind):
        if j < 0: continue
        raw = float(np.hypot(*(R['P'][a]-P.Pq[j]))); dr = raw-max(R['rad'][a], Q['rad'][j])
        term = -raw*raw/(2*SIG*SIG)-math.log(2*math.pi*lg*SIG*SIG)   # ln[(d/s^2) e^{-d^2/2s^2} / (2 pi lam d)]: d cancels
        LRall += term
        if raw <= RES: LR += term; nin += 1
        else: nout += 1
        d.append(dict(a=int(a), j=int(j), kind=kd, raw=raw, dr=dr, rr=float(R['rad'][a]), rq=float(Q['rad'][j]), Sr=float(R['S'][a]), Sq=float(Q['S'][j]), cr=R['c'][a], cq=Q['c'][j],
                      Ar=float(R['A'][a]), Aq=float(Q['A'][j]), term=term))
    out.update(dist=d, LR=LR, LRall=LRall, n_lr=nin, n_lr_out=nout)
    nd = len(set(pj[old].tolist())); out['n_dist'] = nd; out['pe_dist'] = pb_tail(out['p_c'], nd) if k else 1.0   # each prior trace counted once
    return out


def main():
    LOG = parse_log(); print('## A.1 Reproduction of k9_log_X1d.txt\n')
    rows = []; idx = {}
    for w in WOMEN:
        Rr = run(w); X = pickle.load(open(f'{LAB}/work/r2/out_X1d/{w}.pkl', 'rb'))['log']
        for im in ('CC_recent', 'MLO_recent'):
            cl = [c for c in Rr['calls'] if c['im'] == im]; xl = X.get(im, {}).get('groups', [])
            assert len(cl) == len(xl), (w, im)
            _, near, _ = target_masks(w, im)
            for c, x in zip(cl, xl):
                same = (abs(c['t']['pe']-x[4]['pe']) <= 1e-12*max(1, x[4]['pe']) and c['t']['k'] == x[4]['k'] and c['t']['n_old'] == x[4]['n_old'] and c['un'] == x[3])
                rows.append(dict(w=w, im=im, c=c, x=x, same_pkl=same, target=bool(near[int(round(x[0])), int(round(x[1]))])))
    nd = 0
    print('| # | w | image | group (y,x) | log k | log n_old | log P_e | rerun k | rerun n_old | rerun P_e | rerun P_c | decision | equal to out_X1d pkl |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for i, (L, r) in enumerate(zip(LOG, rows)):
        t = r['c']['t']; ok = (L['w'], L['im'], L['cy'], L['cx'], L['k'], L['old'], L['pe']) == (r['w'], r['im'], int(r['x'][0]), int(r['x'][1]), t['k'], t['n_old'], '%.1e' % t['pe'])
        nd += not ok
        print(f"| {i+1} | {r['w']} | {r['im']} | ({int(r['x'][0])},{int(r['x'][1])}) | {L['k']} | {L['old']} | {L['pe']} | {t['k']} | {t['n_old']} | {t['pe']:.2e} | {t['pc']:.2f} | {'UNCHANGED' if r['c']['un'] else 'kept'} | {r['same_pkl']} |")
    print(f'\nlog lines: {len(LOG)}; rerun groups: {len(rows)}; lines differing in (w, image, centre, k, n_old, P_e to 2 digits): {nd}; '
          f'groups whose rerun (k, n_old, P_e, decision) differ from the stored LOG of out_X1d: {sum(not r["same_pkl"] for r in rows)}\n')
    # ---- per-group table
    D = []
    for i, r in enumerate(rows):
        v = r['im'].split('_')[0]; P = pair(r['w'], v); c = r['c']
        g = detail(P, c['c'], c['r'], c['s']); assert g['k'] == c['t']['k'] and g['n_old'] == c['t']['n_old'] and abs(g['pe_c']-c['t']['pe']) < 1e-12
        g.update(i=i+1, w=r['w'], im=r['im'], cy=int(r['x'][0]), cx=int(r['x'][1]), r=c['r'], s=c['s'], target=r['target'], un=c['un'], nfa=P.reg['nfa']); D.append(g)
    print('## A.2 Per group: densities, chance probabilities, P_e\n')
    print('lam in traces per mm2 (x1000 in the table); p_i = 1-exp(-lam pi (RES+r_i)^2) over the k members; "all old" = product of the p_i (P_e if n_old = k).')
    print('Columns c: lam as coded = max(global, local); x: lam = max(global, local without own traces), local area unchanged; '
          'x2: same but the area of the disc D(c, r+RES) also removed from the local area. "n needed" = smallest n_old with P_e <= 0.01 given the p_i (none: unreachable even with all k old).\n')
    print('| # | w image (y,x) | T | NFA_reg | r mm | s | k | n_old | lam_g | lam_loc | lam_loc ex-own | own traces / traces within R_LOC | p_i min-max (c) | p_i min-max (x) | P_e (c) | P_e (x) | P_e (x2) | all old (c) | all old (x) | all old (x2) | n needed c / x | decision |')
    print('|' + '---|'*22)
    for g in D:
        f = lambda p: f'{p.min():.3f}-{p.max():.3f}' if len(p) else '-'
        print(f"| {g['i']} | {g['w']} {g['im']} ({g['cy']},{g['cx']}) | {'T' if g['target'] else ''} | {g['nfa']:.1e} | {g['r']:.2f} | {g['s']:.1f} | {g['k']} | {g['n_old']} | "
              f"{1e3*g['lg']:.2f} | {1e3*g['ll']:.2f} | {1e3*g['lx']:.2f} | {g['n_own']}/{g['n_near']} | {f(g['p_c'])} | {f(g['p_x'])} | {g['pe_c']:.1e} | {g['pe_x']:.1e} | {g['pe_x2']:.1e} | "
              f"{g['pall_c']:.1e} | {g['pall_x']:.1e} | {g['pall_x2']:.1e} | {g['nneed_c'] or 'none'} / {g['nneed_x'] or 'none'} | {'UNCHANGED' if g['un'] else 'kept'} |")
    print('\n## A.3 Old members: distance to the matched prior trace (recent frame, after registration)\n')
    print('raw = distance of the places (mm); minus radius = raw - max(r_recent, r_prior) as in temporal.matched; kind ext = the member lies inside the extent of a prior body '
          '(raw <= r_prior, matched without the RES test), pair = one-to-one matching with raw - max radius <= RES. LR term = ln[(d/s^2) exp(-d^2/(2 s^2)) / (2 pi lam_g d)] '
          f'= -d^2/(2 s^2) - ln(2 pi lam_g s^2), s = {SIG} mm, d = raw.\n')
    print('| # | w image (y,x) | T | member (recent obj, px y,x, S, A mm2, r mm) | prior trace (obj, px y,x, S, A mm2, r mm) | kind | raw mm | minus radius mm | LR term |')
    print('|---|---|---|---|---|---|---|---|---|')
    for g in D:
        for d in g['dist']:
            print(f"| {g['i']} | {g['w']} {g['im']} ({g['cy']},{g['cx']}) | {'T' if g['target'] else ''} | {d['a']}, ({d['cr'][0]:.0f},{d['cr'][1]:.0f}), {d['Sr']:.2f}, {d['Ar']:.2f}, {d['rr']:.2f} | {d['j']}, ({d['cq'][0]:.0f},{d['cq'][1]:.0f}), {d['Sq']:.2f}, {d['Aq']:.2f}, {d['rq']:.2f} | {d['kind']} | {d['raw']:.2f} | {d['dr']:.2f} | {d['term']:.2f} |")
    print('\n## A.4 Likelihood-ratio description of the old members\n')
    print('LR = sum of the LR terms over old members with raw d <= RES (members matched with raw d > RES, through the extent of a prior body or the radius allowance, '
          'are left out of LR and counted in the column "out"); LR_all = the same sum over all old members, raw d whatever it is.\n')
    print('| # | w image (y,x) | T | k | n_old | lam_g x1000 | n in LR | out | LR | LR_all | own partners in D(c,r+RES) | distinct prior partners | P_e (c) with n_old = distinct partners |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for g in D:
        print(f"| {g['i']} | {g['w']} {g['im']} ({g['cy']},{g['cx']}) | {'T' if g['target'] else ''} | {g['k']} | {g['n_old']} | {1e3*g['lg']:.2f} | {g['n_lr']} | {g['n_lr_out']} | {g['LR']:.2f} | {g['LRall']:.2f} | {g['own_partners']}/{g['n_old']} | {g['n_dist']} | {g['pe_dist']:.1e} |")
    # ---- reachability
    print('\n## A.5 Can P_e <= 0.01 be reached at all (all k members old)?\n')
    print('| k | groups (of 29) | reachable, lam coded | reachable, lam ex-own | reachable, ex-own area removed | of them target |')
    print('|---|---|---|---|---|---|')
    for kk in (3, 4, 5, '6+'):
        sel = [g for g in D if (g['k'] == kk if kk != '6+' else g['k'] >= 6)]
        print(f"| {kk} | {len(sel)} | {sum(g['pall_c'] <= 0.01 for g in sel)} | {sum(g['pall_x'] <= 0.01 for g in sel)} | {sum(g['pall_x2'] <= 0.01 for g in sel)} | {sum(g['target'] for g in sel)} |")
    pickle.dump(D, open('/tmp/M2/A_groups.pkl', 'wb'))
    allcand()


def allcand():
    """every candidate disc of the group test (groups.best_discs: per centre point its best disc, k >= 3, any NFA) in the recent images whose
    pair registers (NFA <= 1); the disc is put into Pair.group at the centre point's place: is P_e <= 0.01 reachable when all its members are old?"""
    T = {}
    for w in WOMEN:
        for v in ('CC', 'MLO'):
            P = pair(w, v)
            if P is None or P.reg['nfa'] > temporal.EPS_GROUP: continue
            R = P.R; o = R['o']; geo = R['geo']; px = run(w)['px'][v+'_recent']; S = R['S']
            Z = geo['d'] >= 6.0; q = geo['q']; off = np.array(geo['off'], float)
            gsel = (S >= -3.0) & (o[:, C['dskin']] >= 6.0); gi = np.nonzero(gsel)[0]
            if len(gi) < 3: continue
            Pm = (o[gsel][:, :2]-off+0.5)*px; areas = groups.disc_areas(Z, q, tuple(groups.RADII)+(groups.RLOC,))
            res = groups.best_discs(Pm, S[gsel], Z, q, areas, local=True)
            for j in np.nonzero(np.isfinite(res[:, 3]) & (res[:, 3] >= 3))[0]:
                c = temporal.points(geo, px, o[gi[j]][None, :2])[0]; r, s = res[j, 1], res[j, 2]
                g = detail(P, c, r, s)
                kk = g['k'] if g['k'] < 6 else 6
                for key, cond in (('all', True), ('sig', res[j, 0] < 0)):
                    if not cond: continue
                    t = T.setdefault((key, kk), [0, 0, 0]); t[0] += 1; t[1] += g['pall_c'] <= 0.01; t[2] += g['pall_x'] <= 0.01
    print('\nAll candidate discs of recent images in registered pairs (NFA_reg <= 1): one per centre point (its best disc of groups.best_discs, '
          'k >= 3, the group test\'s own members); k below = members counted by Pair.group in D(place of the centre point, r) at s (may differ from the test\'s k). '
          '"sig": the centre\'s own log10 NFA < 0.\n')
    print('| k (Pair.group) | discs | reachable (c) | reachable (x) | sig discs | sig reachable (c) | sig reachable (x) |')
    print('|---|---|---|---|---|---|---|')
    for kk in range(0, 7):
        a = T.get(('all', kk)); b = T.get(('sig', kk), [0, 0, 0])
        if a is None: continue
        print(f"| {kk if kk < 6 else '6+'} | {a[0]} | {a[1]} | {a[2]} | {b[0]} | {b[1]} | {b[2]} |")


main()
