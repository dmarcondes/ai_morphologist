"""Reviewer M r3, reply (Q6 c): does "P1 and the anchors iterated to a common fixed point" have a fixed point?
The delivered spacing step with P1 (and, second variant, d0 too) recomputed from the current anchors at every pass,
up to 40 passes. Starts from the sensors' log-odds of the delivered run (/tmp/revM3/base_full.pkl).
-> /tmp/revM3/reply_p1fix.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews'); import m3_lib as L
M = L.M; lp = M.PARAMS['spacing']; shape = (512, 640)
preds, infos = pickle.load(open(L.OUT + '/base_full.pkl', 'rb'))
def run(y, x, Ls, r, upd_d0, maxit=40):
    A0 = np.nonzero(Ls >= 0)[0]
    if len(A0) < lp['min_anchors']: return Ls.copy(), None
    pts = np.column_stack([y[A0], x[A0]]); mg = M._main_group(pts, lp)
    if mg is None: return Ls.copy(), None
    A = A0[mg]; sensor = Ls >= 0; seen = []; Ln = Ls.copy(); P1s = []
    nn = M._nn(pts[mg]); d0 = float(np.median(nn))
    for it in range(maxit):
        P = np.column_stack([y[A], x[A]]); nn = M._nn(P)
        if upd_d0: d0 = float(np.median(nn))
        cv = float(nn.std() / max(nn.mean(), 1e-9)); P1 = M.pattern_probability(len(A), cv, 2.0 * float(np.median(r[A])), shape, lp['pattern']); P1s.append(P1)
        ev = M._spacing_evidence(y, x, A, d0, shape, lp, sensor); Ln = Ls + np.log(P1 * np.exp(np.clip(ev, -50, 50)) + 1 - P1); A2 = np.nonzero(Ln >= 0)[0]
        if len(A2) >= 2:
            lab = M._groups(np.column_stack([y[A2], x[A2]]), lp['link'] * d0); A2 = A2[lab == int(np.argmax(np.bincount(lab)))]
        if len(A2) < 2: return Ln, dict(state='lost', it=it + 1, P1=P1s)
        key = tuple(sorted(A2.tolist()))
        if set(A2) == set(A): return Ln, dict(state='fixed', it=it + 1, P1=P1s)
        if key in seen: return Ln, dict(state='cycle', it=it + 1, period=len(seen) - seen.index(key), P1=P1s)
        seen.append(key); A = A2
    return Ln, dict(state='limit', it=maxit, P1=P1s)
out = []
for upd in (False, True):
    pf = {}; st = {}
    for f in L.FIDS:
        p = preds[f]; i = infos[f]; Ln, info = run(p[:, 0], p[:, 1], i['L_sensor'], i['r'], upd); pf[f] = np.column_stack([p[:, 0], p[:, 1], Ln]); st[f] = info
    S = [v for v in st.values() if v is not None]; cyc = sorted(f for f, v in st.items() if v is not None and v['state'] in ('cycle', 'limit'))
    d, sd = L.boot(preds, pf)
    out.append('P1 recomputed every pass%s: frames with a main group %d | fixed %d (passes: median %d, max %d) | cycle %d | limit %d | lost %d' % (' and d0 too' if upd else '', len(S), sum(v['state'] == 'fixed' for v in S), np.median([v['it'] for v in S if v['state'] == 'fixed']), max(v['it'] for v in S if v['state'] == 'fixed'), sum(v['state'] == 'cycle' for v in S), sum(v['state'] == 'limit' for v in S), sum(v['state'] == 'lost' for v in S)))
    out.append('   frames that cycle: %s' % ', '.join('%s (period %d, P1 %s)' % (f, st[f].get('period', 0), '/'.join('%.2f' % q for q in st[f]['P1'][-min(4, len(st[f]['P1'])):])) for f in cyc[:12]))
    out.append('   triple %s | minus delivered %+d +- %.1f | P1 first -> last: crosses 1/2 in %d frames' % (L.fmt(*L.score(pf)), d, sd, sum((v['P1'][0] - 0.5) * (v['P1'][-1] - 0.5) < 0 for v in S)))
open(L.OUT + '/reply_p1fix.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
