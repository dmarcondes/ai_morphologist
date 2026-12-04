# Reviewer M, round 2. tr_B.py : PART B, size change of one object between the two exams of a registered view.
# Input /tmp/M2/run/<w>.pkl (tr_run.py: final operator downstream of work/r2/gr_x1). Output: markdown on stdout.
# Forward: recent objects S >= ln 7 whose place lies in the prior breast (Pair.inR) and that have their own prior trace (S >= S_TRACE = -3),
#   one to one as temporal.matched (extent rule, then maximum matching), matched over all such recent objects of the image at once.
# Reversed: prior objects S >= ln 7 (Pair.inQ) with their own recent trace (S >= -3).
# Design side: the recent object (forward) / the recent partner (reversed) has its seed farther than 29 px (~2 mm, the k9_log TARGET
#   convention) from every target region. Painted: seed within 4 px of mc_mask of its own image (objlib convention); image without paint: -1.
# Sizes: A = filled extent of the main body (temporal.places, mm2; 0 without body): ln ratio only when both are > 0;
#   g = half-contrast area of the object's representative grain (grain column 'barea' * px^2, mm2), > 0 for every object.
import math, pickle
import numpy as np
from tr_lib import *
LN7 = math.log(7); TH = (3, 5, 10, 16)


def pairs_of(w, v):
    P = pair(w, v)
    if P is None: return None, []
    R, Q = P.R, P.Q; pxr = run(w)['px'][v+'_recent']; pxq = run(w)['px'][v+'_prior']
    _, nr, pr = target_masks(w, v+'_recent'); _, _, pq = target_masks(w, v+'_prior')
    gR = R['o'][:, C['barea']]*pxr*pxr; gQ = Q['o'][:, C['barea']]*pxq*pxq
    tinR = at(nr, R['o'][:, :2]) if nr.any() else np.zeros(len(R['S']), bool)
    paR = at(pr, R['o'][:, :2]).astype(int) if pr is not None else -np.ones(len(R['S']), int)
    paQ = at(pq, Q['o'][:, :2]).astype(int) if pq is not None else -np.ones(len(Q['S']), int)
    out = []
    # forward
    idx = np.nonzero((R['S'] >= LN7) & P.inR)[0]; tq = np.nonzero(Q['S'] >= temporal.S_TRACE)[0]
    part, kind = matched_partner(R['P'][idx], R['rad'][idx], P.Pq[tq], Q['rad'][tq])
    for a, j, kd in zip(idx, part, kind):
        if j < 0: continue
        b = tq[j]
        out.append(dict(w=w, v=v, dir='fwd', i=int(a), j=int(b), kind=kd, tgt=bool(tinR[a]), paint=int(paR[a]), Ar=R['A'][a], Aq=Q['A'][b], gr=gR[a], gq=gQ[b],
                        Sr=R['S'][a], Sq=Q['S'][b], cr=R['c'][a], cq=Q['c'][b], d=float(np.hypot(*(R['P'][a]-P.Pq[b])))))
    n_fwd = len(idx)
    # reversed
    idx = np.nonzero((Q['S'] >= LN7) & P.inQ)[0]; tr = np.nonzero(R['S'] >= temporal.S_TRACE)[0]
    part, kind = matched_partner(P.Pq[idx], Q['rad'][idx], R['P'][tr], R['rad'][tr])
    for b, j, kd in zip(idx, part, kind):
        if j < 0: continue
        a = tr[j]
        out.append(dict(w=w, v=v, dir='rev', i=int(a), j=int(b), kind=kd, tgt=bool(tinR[a]), paint=int(paQ[b]), Ar=R['A'][a], Aq=Q['A'][b], gr=gR[a], gq=gQ[b],
                        Sr=R['S'][a], Sq=Q['S'][b], cr=R['c'][a], cq=Q['c'][b], d=float(np.hypot(*(R['P'][a]-P.Pq[b])))))
    return P, out, n_fwd, len(idx)


def stats_row(lab, x):
    q = quant(x)
    if q['n'] == 0: return f'| {lab} | 0 |' + ' |'*16
    g = [int((x >= math.log(t)-1e-12).sum()) for t in TH]; s = [int((x <= -math.log(t)+1e-12).sum()) for t in TH]
    return (f"| {lab} | {q['n']} | {q['p1']:.2f} | {q['p5']:.2f} | {q['q1']:.2f} | {q['med']:.2f} | {q['q3']:.2f} | {q['p95']:.2f} | {q['p99']:.2f} | "
            + ' | '.join(map(str, g)) + ' | ' + ' | '.join(map(str, s)) + ' |')


def main():
    ALL = []; regs = {}; nsel = {}
    for w in WOMEN:
        for v in ('CC', 'MLO'):
            r = pairs_of(w, v)
            if r[0] is None: regs[(w, v)] = None; continue
            P, rows, nf, nr = r; regs[(w, v)] = P.reg['nfa']; nsel[(w, v)] = (nf, nr)
            for x in rows: x['nfa'] = P.reg['nfa']
            ALL += rows
    pickle.dump(ALL, open('/tmp/M2/B_pairs.pkl', 'wb'))
    ok = [k for k, n in regs.items() if n is not None]
    print('## B.0 Material\n')
    for eps in (1.0, 0.01):
        vs = [k for k in ok if regs[k] <= eps]; ws = sorted({k[0] for k in vs})
        F = [x for x in ALL if x['nfa'] <= eps and x['dir'] == 'fwd']; Rv = [x for x in ALL if x['nfa'] <= eps and x['dir'] == 'rev']
        print(f"NFA_reg <= {eps}: {len(vs)} views of {len(ws)} women. Forward: {sum(nsel[k][0] for k in vs)} recent objects S >= ln 7 in the prior breast, "
              f"{len(F)} with their own prior trace ({sum(x['tgt'] for x in F)} near a target region, excluded; {sum(not x['tgt'] for x in F)} design side, "
              f"of which {sum((not x['tgt']) and x['kind'] == 'ext' for x in F)} through the extent rule). Reversed: {sum(nsel[k][1] for k in vs)} prior objects S >= ln 7 in the recent breast, "
              f"{len(Rv)} with their own recent trace ({sum(x['tgt'] for x in Rv)} with the partner near a target region, excluded; {sum(not x['tgt'] for x in Rv)} design side, "
              f"of which {sum((not x['tgt']) and x['kind'] == 'ext' for x in Rv)} through the extent rule).\n")
    print('Views not registered at NFA <= 1: ' + ', '.join(f'{w} {v} ({n:.2g})' if n is not None else f'{w} {v} (none)' for (w, v), n in regs.items() if n is None or n > 1) + '\n')
    for eps in (1.0, 0.01):
        print(f'## B.1 Distributions, NFA_reg <= {eps} (design side; ln ratio = ln(recent / prior) always, so growth is > 0 in both directions)\n')
        hdr = ('| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |\n'
               '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        for meas, lab in (('A', 'ln(A_recent / A_prior), both with a body'), ('g', 'ln(g_recent / g_prior), grain half-contrast area'), ('S', 'S_recent - S_prior (score units; thresholds ln3.. applied to the difference as such)')):
            print(f'**{lab}**\n'); print(hdr)
            for dr in ('fwd', 'rev'):
                for sp, cond in (('all', lambda x: True), ('painted', lambda x: x['paint'] == 1), ('unpainted (image painted)', lambda x: x['paint'] == 0), ('image without paint', lambda x: x['paint'] == -1)):
                    X = [x for x in ALL if x['nfa'] <= eps and x['dir'] == dr and not x['tgt'] and cond(x)]
                    if meas == 'A': v = np.array([math.log(x['Ar']/x['Aq']) for x in X if x['Ar'] > 0 and x['Aq'] > 0])
                    elif meas == 'g': v = np.array([math.log(x['gr']/x['gq']) for x in X if x['gr'] > 0 and x['gq'] > 0])
                    else: v = np.array([x['Sr']-x['Sq'] for x in X])
                    print(stats_row(f'{dr} {sp}', v))
            print()
        print('Body presence among the design-side pairs (recent body / prior body):\n')
        print('| direction | n | both | recent only | prior only | neither | g = 0 on either side |'); print('|---|---|---|---|---|---|---|')
        for dr in ('fwd', 'rev'):
            X = [x for x in ALL if x['nfa'] <= eps and x['dir'] == dr and not x['tgt']]
            print(f"| {dr} | {len(X)} | {sum(x['Ar'] > 0 and x['Aq'] > 0 for x in X)} | {sum(x['Ar'] > 0 and x['Aq'] == 0 for x in X)} | {sum(x['Ar'] == 0 and x['Aq'] > 0 for x in X)} | "
                  f"{sum(x['Ar'] == 0 and x['Aq'] == 0 for x in X)} | {sum(x['gr'] <= 0 or x['gq'] <= 0 for x in X)} |")
        print()
    # ---- w09 CC_recent: the member near (865,176)
    print('## B.2 w09 CC_recent, member near pixel (865,176)\n')
    P = pair('w09', 'CC'); R, Q = P.R, P.Q; pxr = run('w09')['px']['CC_recent']; pxq = run('w09')['px']['CC_prior']
    a = int(np.argmin(np.hypot(R['c'][:, 0]-865, R['c'][:, 1]-176)))
    print(f"recent object {a}: place (px) ({R['c'][a,0]:.0f},{R['c'][a,1]:.0f}), seed ({R['o'][a,0]:.0f},{R['o'][a,1]:.0f}), S {R['S'][a]:.2f}, A {R['A'][a]:.3f} mm2, "
          f"g {R['o'][a, C['barea']]*pxr*pxr:.3f} mm2, registration NFA {P.reg['nfa']:.2g}\n")
    print('prior objects (S >= -3) whose place lies within 40 px of (1056,268) in CC_prior, and their distance to the recent object after registration:\n')
    print('| prior obj | place px | seed px | S | A mm2 | g mm2 | r mm | distance to recent obj (mm) | minus larger radius |'); print('|---|---|---|---|---|---|---|---|---|')
    for j in np.nonzero((np.hypot(Q['c'][:, 0]-1056, Q['c'][:, 1]-268) <= 40) & (Q['S'] >= -3))[0]:
        dd = float(np.hypot(*(R['P'][a]-P.Pq[j])))
        print(f"| {j} | ({Q['c'][j,0]:.0f},{Q['c'][j,1]:.0f}) | ({Q['o'][j,0]:.0f},{Q['o'][j,1]:.0f}) | {Q['S'][j]:.2f} | {Q['A'][j]:.3f} | {Q['o'][j, C['barea']]*pxq*pxq:.3f} | {Q['rad'][j]:.2f} | {dd:.2f} | {dd-max(R['rad'][a], Q['rad'][j]):.2f} |")
    F = [x for x in ALL if x['w'] == 'w09' and x['v'] == 'CC' and x['dir'] == 'fwd' and x['i'] == a]
    for x in F:
        lA = math.log(x['Ar']/x['Aq']) if x['Ar'] > 0 and x['Aq'] > 0 else float('nan'); lg = math.log(x['gr']/x['gq']); dS = x['Sr']-x['Sq']
        print(f"\nforward pair (image-wide matching): prior obj {x['j']} ({x['kind']}), raw distance {x['d']:.2f} mm, near target {x['tgt']}. "
              f"ln(A ratio) = {lA:.3f} (ratio {math.exp(lA):.1f}), ln(g ratio) = {lg:.3f} (ratio {math.exp(lg):.1f}), S difference = {dS:.2f}\n")
        print('| reference set | measure | n | pairs with growth >= this (fwd) | n rev | reversed pairs with shrinkage >= this |'); print('|---|---|---|---|---|---|')
        for eps in (1.0, 0.01):
            for meas, val in (('ln A ratio', lA), ('ln g ratio', lg), ('S diff', dS)):
                vals = {}
                for dr in ('fwd', 'rev'):
                    X = [y for y in ALL if y['nfa'] <= eps and y['dir'] == dr and not y['tgt']]
                    if meas == 'ln A ratio': vals[dr] = np.array([math.log(y['Ar']/y['Aq']) for y in X if y['Ar'] > 0 and y['Aq'] > 0])
                    elif meas == 'ln g ratio': vals[dr] = np.array([math.log(y['gr']/y['gq']) for y in X])
                    else: vals[dr] = np.array([y['Sr']-y['Sq'] for y in X])
                print(f"| NFA <= {eps}, design side | {meas} | {len(vals['fwd'])} | {int((vals['fwd'] >= val-1e-9).sum())} | {len(vals['rev'])} | {int((vals['rev'] <= -val+1e-9).sum())} |")
    # ---- extremes
    print('\n## B.2b Design-side pairs (NFA_reg <= 1) with |ln A ratio| >= ln 5 or |ln g ratio| >= ln 5\n')
    print('| dir | w view | NFA_reg | recent obj (px) | prior obj (px) | kind | raw mm | paint | A_r | A_q | g_r | g_q | S_r | S_q | ln A ratio | ln g ratio |'); print('|' + '---|'*16)
    for x in ALL:
        if x['nfa'] > 1 or x['tgt']: continue
        lA = math.log(x['Ar']/x['Aq']) if x['Ar'] > 0 and x['Aq'] > 0 else float('nan'); lg = math.log(x['gr']/x['gq'])
        if abs(lg) >= math.log(5) or (lA == lA and abs(lA) >= math.log(5)):
            print(f"| {x['dir']} | {x['w']} {x['v']} | {x['nfa']:.1g} | {x['i']} ({x['cr'][0]:.0f},{x['cr'][1]:.0f}) | {x['j']} ({x['cq'][0]:.0f},{x['cq'][1]:.0f}) | {x['kind']} | {x['d']:.2f} | {x['paint']} | "
                  f"{x['Ar']:.3f} | {x['Aq']:.3f} | {x['gr']:.3f} | {x['gq']:.3f} | {x['Sr']:.2f} | {x['Sq']:.2f} | {lA:.2f} | {lg:.2f} |")
    # ---- the three groups
    print('\n## B.3 Members of three groups\n')
    print('Members as Pair.group counts them: recent objects of score >= s, place in the prior breast, within D(c, r), c = group centroid, r = max(r of the test, '
          'reach of the test members from c) (operator.answer); prior traces S >= -3, matched to the members only (temporal.matched, the partner reconstructed). '
          'For a view whose registration has NFA > 1 the operator does not apply the rule; the matching shown there uses the rejected registration and is information only.\n')
    for (w, v, cy, cx) in (('w09', 'CC', 900, 194), ('w08', 'CC', 2806, 1210), ('w34', 'CC', 1767, 1648)):
        im = v+'_recent'; d = run(w)['img'][im]; px = run(w)['px'][im]
        gs = d['regions']; gi = int(np.argmin([math.hypot(g['cy']-cy, g['cx']-cx) for g in gs])); g = gs[gi]
        nfa = regs[(w, v)]; P = pair(w, v); R, Q = P.R, P.Q; pxq = run(w)['px'][v+'_prior']
        c = temporal.points(d['geo'], px, [[g['cy'], g['cx']]])[0]; Pm = R['P'][g['mem']]; r = max(g['r'], float(np.hypot(*(Pm-c).T).max())); s = g['s']
        print(f"**{w} {im} group ({g['cy']:.0f},{g['cx']:.0f})** (asked ({cy},{cx})): test k {g['k']}, test members {list(map(int, g['mem']))}, r {r:.2f} mm, s {s}, score {g['score']:.2f}; "
              f"registration NFA {nfa:.2g} -> {'registers (<= 1): the registered rule applies' if nfa <= 1 else 'does NOT register at NFA <= 1 (the frame rules apply instead); matching below under the rejected registration'}\n")
        dR = np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r; mem = np.nonzero(dR & (R['S'] >= s) & P.inR)[0]
        tq = np.nonzero(Q['S'] >= temporal.S_TRACE)[0]; part, kind = matched_partner(R['P'][mem], R['rad'][mem], P.Pq[tq], Q['rad'][tq])
        print('| member obj | place px | S | A mm2 | g mm2 | prior trace (obj, place px, kind) | prior S | prior A mm2 | prior g mm2 | raw mm | raw - larger radius |'); print('|' + '---|'*11)
        for m, jj, kd in zip(mem, part, kind):
            ga = R['o'][m, C['barea']]*px*px
            if jj >= 0:
                b = tq[jj]; dd = float(np.hypot(*(R['P'][m]-P.Pq[b])))
                tail = f"{b}, ({Q['c'][b,0]:.0f},{Q['c'][b,1]:.0f}), {kd} | {Q['S'][b]:.2f} | {Q['A'][b]:.3f} | {Q['o'][b, C['barea']]*pxq*pxq:.3f} | {dd:.2f} | {dd-max(R['rad'][m], Q['rad'][b]):.2f}"
            else: tail = 'none (new) | | | | |'
            print(f"| {int(m)} | ({R['c'][m,0]:.0f},{R['c'][m,1]:.0f}) | {R['S'][m]:.2f} | {R['A'][m]:.3f} | {ga:.3f} | {tail} |")
        print()

main()
