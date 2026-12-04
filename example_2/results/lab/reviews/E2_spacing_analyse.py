"""E2 spacing: analyse the per-frame outputs of reviews/E2_spacing_run.py (/tmp/revE2/spacing/raw/<set>/<fid>.npz).

Two answer sets per frame: SENSOR = objects with L_sensor >= 0 (scored by L_sensor; what the operator answers
without the spacing law) and FINAL = objects with final log-odds >= 0 (the delivered answer). Each set is matched
to the frame's targets with work/lib/evalmines.match (PROBLEM.md: box + 2 px, one-to-one, by decreasing score).
Targets: dev = all boxes; fewmine = kept boxes; minefree = none.
An answer that finds no target is classified with the session layouts (work/r2/layout/layout_tools.classify_points,
tol 0.5 AT, as in work/r2/layout/account.py and work/r2/pipe/composites_split.py):
  unreg     frame not registered
  nosite    no layout site within tolerance                                     -> "no mine"
  covered   (composites) site has a box in the original frame that was covered  -> "no mine" (remnant/artefact)
  boxsite   (dev; fewmine: site of a KEPT box) off-box or duplicate on a boxed mine
  unboxed   site without a box in this (original) frame: a physical mine still in the image
Admitted = L_sensor < 0 and final >= 0 (classified by the FINAL matching); removed = L_sensor >= 0 and final < 0
(classified by the SENSOR matching).
Writes /tmp/revE2/spacing/frames_<set>.tsv, answers_<set>.tsv and summary.md; prints summary.md.
  python3 reviews/E2_spacing_analyse.py
"""
import os, sys, glob, importlib.util, collections
import numpy as np

LAB = '/lab'
RAW = '/tmp/revE2/spacing/raw'; OUT = '/tmp/revE2/spacing'
sys.path.insert(0, os.path.join(LAB, 'work/r2/layout'))
import layout_tools as lt
_s = importlib.util.spec_from_file_location('E2sp_evalmines', os.path.join(LAB, 'work/lib/evalmines.py'))
ev = importlib.util.module_from_spec(_s); _s.loader.exec_module(ev)
SES = ['morning', 'noon', 'afternoon']
CATS = ['hit', 'unboxed', 'nosite', 'covered', 'boxsite', 'unreg']
def sess(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')


def nn_cv(pts):
    if len(pts) < 2: return np.nan
    d = np.hypot(pts[:, 0][:, None] - pts[:, 0][None], pts[:, 1][:, None] - pts[:, 1][None]); np.fill_diagonal(d, np.inf)
    nn = d.min(1); return float(nn.std() / max(nn.mean(), 1e-9))


def classify(st, fid, yx, assign, kept_sites):
    lab = np.array(['hit'] * len(yx), object)
    na = np.where(assign < 0)[0]
    if len(na) == 0: return lab
    if not lt.registered(fid): lab[na] = 'unreg'; return lab
    q = lt.classify_points(fid, yx[na])
    for i, s, b in zip(na, q['site'], q['boxed']):
        if s < 0: lab[i] = 'nosite'
        elif not b: lab[i] = 'unboxed'
        elif st == 'dev': lab[i] = 'boxsite'
        elif st == 'fewmine' and int(s) in kept_sites: lab[i] = 'boxsite'
        else: lab[i] = 'covered'
    return lab


def analyse(st):
    F, A = [], []
    for p in sorted(glob.glob(os.path.join(RAW, st, 'f*.npz'))):
        fid = os.path.basename(p)[:5]; z = np.load(p, allow_pickle=False)
        if 'skipped' in z.files: continue
        out = z['out']; Ls = z['L_sensor']; Lf = out[:, 2]; d0 = float(z['d0'])
        B = z['boxes']; cl = z['classes']
        bs = lt.box_sites(fid) if lt.registered(fid) else np.zeros(0, int)
        kept_sites = set(int(bs[i]) for i in z['kept']) if (st == 'fewmine' and len(bs)) else set()
        S = np.where(Ls >= 0)[0]; Fi = np.where(Lf >= 0)[0]
        res = {}
        for nm, idx, sc in (('sensor', S, Ls), ('final', Fi, Lf)):
            m = np.column_stack([out[idx, 0], out[idx, 1], sc[idx]])
            a, taken = ev.match(m, B)
            ap = np.array([str(c).startswith('ap') for c in cl], bool)
            lab = classify(st, fid, m[:, :2], a, kept_sites)
            res[nm] = dict(idx=idx, lab=dict(zip(idx.tolist(), lab)), ap_miss=int((~taken & ap).sum()), at_miss=int((~taken & ~ap).sum()))
        adm = [i for i in Fi if Ls[i] < 0]; rem = [i for i in S if Lf[i] < 0]
        anch = np.column_stack([out[S, 0], out[S, 1]])
        row = dict(set=st, fid=fid, session=sess(fid), registered=int(lt.registered(fid)), n_boxes=len(B),
                   applied=int(np.isfinite(d0)), d0=d0, n_anchors=len(S), cv=nn_cv(anch),
                   n_sensor=len(S), n_final=len(Fi), n_admitted=len(adm), n_removed=len(rem),
                   lam=float(z['lam']), Rsum=float(z['Rsum']), mode=int(z['mode']), n_cand=int(z['n_cand']))
        for nm in ('sensor', 'final'):
            c = collections.Counter(res[nm]['lab'].values())
            for k in CATS: row['%s_%s' % (nm, k)] = c.get(k, 0)
            row['%s_ap_miss' % nm] = res[nm]['ap_miss']; row['%s_at_miss' % nm] = res[nm]['at_miss']
        for nm, lst, key in (('adm', adm, 'final'), ('rem', rem, 'sensor')):
            c = collections.Counter(res[key]['lab'][i] for i in lst)
            for k in CATS: row['%s_%s' % (nm, k)] = c.get(k, 0)
        F.append(row)
        for i in sorted(set(S.tolist()) | set(Fi.tolist())):
            A.append(dict(set=st, fid=fid, session=sess(fid), applied=int(np.isfinite(d0)), y=out[i, 0], x=out[i, 1],
                          L_sensor=Ls[i], L_final=Lf[i], in_sensor=int(Ls[i] >= 0), in_final=int(Lf[i] >= 0),
                          cat_sensor=res['sensor']['lab'].get(i, ''), cat_final=res['final']['lab'].get(i, ''),
                          kind='admitted' if (Ls[i] < 0 <= Lf[i]) else ('removed' if (Lf[i] < 0 <= Ls[i]) else 'both')))
    for nm, rows in (('frames', F), ('answers', A)):
        with open(os.path.join(OUT, '%s_%s.tsv' % (nm, st)), 'w') as fh:
            if not rows: continue
            k = list(rows[0]); fh.write('\t'.join(k) + '\n')
            for r in rows: fh.write('\t'.join(('%.4g' % v) if isinstance(v, float) else str(v) for v in r.values()) + '\n')
    return F, A


def tables(st, F):
    L = ['## %s (%d frames)' % (st, len(F)), '']
    grp = [(s, [r for r in F if r['session'] == s]) for s in SES] + [('all', F)]
    L += ['| session | frames | law applies | share | anchors in applied frames (median, range) | frames >=4 anchors but cv>=0.5 | anchors<4 |', '|---|---|---|---|---|---|---|']
    for s, R in grp:
        ap = [r for r in R if r['applied']]; na = [r['n_anchors'] for r in ap]
        L.append('| %s | %d | %d | %.2f | %s | %d | %d |' % (s, len(R), len(ap), len(ap) / max(len(R), 1),
                 ('%g (%d-%d)' % (np.median(na), min(na), max(na))) if na else '-',
                 sum(1 for r in R if r['n_anchors'] >= 4 and not r['applied']), sum(1 for r in R if r['n_anchors'] < 4)))
    L += ['', 'Answers. "no box" = answers that find no target (PROBLEM.md error 3); per frame in brackets. no mine = no site + covered box.', '',
          '| session | sensor answers | final answers | hits sensor / final | no box sensor | no box final | of which unboxed mine (s/f) | no mine (s/f) | off-box on boxed site (s/f) | unregistered (s/f) | AP+AT missed sensor | AP+AT missed final |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for s, R in grp:
        g = lambda k: sum(r[k] for r in R); n = max(len(R), 1)
        fs = g('sensor_n') if False else sum(r['n_sensor'] - r['sensor_hit'] for r in R); ff = sum(r['n_final'] - r['final_hit'] for r in R)
        L.append('| %s | %d | %d | %d / %d | %d (%.2f) | %d (%.2f) | %d / %d | %d / %d | %d / %d | %d / %d | %d+%d | %d+%d |' % (
            s, g('n_sensor'), g('n_final'), g('sensor_hit'), g('final_hit'), fs, fs / n, ff, ff / n,
            g('sensor_unboxed'), g('final_unboxed'), g('sensor_nosite') + g('sensor_covered'), g('final_nosite') + g('final_covered'),
            g('sensor_boxsite'), g('final_boxsite'), g('sensor_unreg'), g('final_unreg'),
            g('sensor_ap_miss'), g('sensor_at_miss'), g('final_ap_miss'), g('final_at_miss')))
    L += ['', 'Answers admitted (L_sensor < 0 <= final) and removed (final < 0 <= L_sensor) by the spacing law.', '',
          '| session | admitted | hit box | unboxed mine | no mine (no site / covered) | off-box boxed site | unreg | removed | hit box | unboxed mine | no mine (no site / covered) | off-box boxed site | unreg | net change in no-box answers |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for s, R in grp:
        g = lambda k: sum(r[k] for r in R)
        net = sum(r['n_final'] - r['final_hit'] for r in R) - sum(r['n_sensor'] - r['sensor_hit'] for r in R)
        L.append('| %s | %d | %d | %d | %d (%d / %d) | %d | %d | %d | %d | %d | %d (%d / %d) | %d | %d | %+d |' % (
            s, g('n_admitted'), g('adm_hit'), g('adm_unboxed'), g('adm_nosite') + g('adm_covered'), g('adm_nosite'), g('adm_covered'), g('adm_boxsite'), g('adm_unreg'),
            g('n_removed'), g('rem_hit'), g('rem_unboxed'), g('rem_nosite') + g('rem_covered'), g('rem_nosite'), g('rem_covered'), g('rem_boxsite'), g('rem_unreg'), net))
    return L


if __name__ == '__main__':
    md = ['# E2 spacing summary (reviews/E2_spacing_analyse.py)', '']
    allF = {}
    for st in ('dev', 'fewmine', 'minefree'):
        if not glob.glob(os.path.join(RAW, st, 'f*.npz')): continue
        F, A = analyse(st); allF[st] = F
        md += tables(st, F) + ['']
    if 'minefree' in allF:
        F = allF['minefree']; ap = [r for r in F if r['applied']]
        ns = np.array([r['n_sensor'] for r in F]); nf = np.array([r['n_final'] for r in F])
        lam = np.array([r['lam'] for r in F]); Rs = np.array([r['Rsum'] for r in F])
        md += ['## minefree specifics', '',
               '- final answers %d in %d frames; sensor answers %d in %d frames; admitted by the law %d, removed %d.' % (
                   nf.sum(), (nf > 0).sum(), ns.sum(), (ns > 0).sum(), sum(r['n_admitted'] for r in F), sum(r['n_removed'] for r in F)),
               '- law applies in %d frames: %s (fid:anchors/cv/final answers/admitted/removed)' % (len(ap), ', '.join(
                   '%s:%d/%.2f/%d/+%d/-%d' % (r['fid'], r['n_anchors'], r['cv'], r['n_final'], r['n_admitted'], r['n_removed']) for r in ap)),
               '- frames with >= 4 sensor anchors: %d (law blocked by cv >= 0.5 in %d).' % (sum(1 for r in F if r['n_anchors'] >= 4), sum(1 for r in F if r['n_anchors'] >= 4 and not r['applied'])),
               '- sensor answers per frame: mean %.3f; histogram %s.' % (ns.mean(), ', '.join('%d:%d' % (i, h) for i, h in enumerate(np.bincount(ns)) if h)),
               '- final answers per frame: mean %.3f; histogram %s.' % (nf.mean(), ', '.join('%d:%d' % (i, h) for i, h in enumerate(np.bincount(nf)) if h)),
               '- mixture MAP lam (Poisson mean of mine candidates): min %.2f, median %.2f, max %.2f; frames with lam < 4.5: %d; sum of candidate posteriors R: median %.2f, min %.2f.' % (
                   lam.min(), np.median(lam), lam.max(), (lam < 4.5).sum(), np.median(Rs), Rs.min()),
               '- sensor answers per frame by lam: ' + '; '.join('lam %s: %d frames, %.2f answers/frame' % (nm, m.sum(), ns[m].mean() if m.any() else np.nan)
                   for nm, m in (('<4.5', lam < 4.5), ('4.5-8', (lam >= 4.5) & (lam < 8)), ('>=8', lam >= 8))), '']
        for st in ('dev', 'fewmine'):
            if allF.get(st):
                l2 = np.array([r['lam'] for r in allF[st]]); r2 = np.array([r['Rsum'] for r in allF[st]])
                md.append('- %s, for comparison: lam median %.2f (min %.2f), R median %.2f; frames with lam < 4.5: %d of %d.' % (st, np.median(l2), l2.min(), np.median(r2), (l2 < 4.5).sum(), len(l2)))
    open(os.path.join(OUT, 'summary.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))
